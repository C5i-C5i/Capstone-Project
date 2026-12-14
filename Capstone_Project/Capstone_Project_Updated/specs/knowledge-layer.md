# SP-02: Knowledge layer and metric compiler

Status: Step 4 draft; awaiting approval.  
Date: 2026-11-06.  
Authority: [SRS](../docs/planning/SRS.md), SR-03, SR-04, SR-06, SR-09 and SR-12. Measures: SM-01, SM-02, SM-03, SM-04 and SM-05.

## 1. Owner and definition authority

The user is the designated data owner. Their message "Approve defaults; I'm the data owner" authorizes specification of completion rate as completed responses / eligible invitations, satisfaction as the mean of valid 1-5 scores from completed responses, UTC calendar periods, two-decimal presentation, region/survey breakdowns, and no-data for empty denominators. This spec proposes precise cohort, missing-data and derivation rules for Step 4 approval. Executable definitions remain draft until the owner explicitly approves the exact version/digest through the later approve command. Neither writing this document nor approving infrastructure creates runtime approval records.

Use a structured JSON catalog without RAG or external documentation retrieval. Definitions are data describing supported metric primitives, not arbitrary executable SQL or Python. Python standard-library JSON, hashing and decimal/rational arithmetic are sufficient; no added dependency.

## 2. Definition contents and lifecycle

Every definition contains metric_id, version, display name/meaning, population, grain, numerator/denominator or aggregate, allowed filters/dimensions, join relationships, time interpretation, exclusions, units, missing/zero behavior, rounding, supported compiler primitive/version, derivation dependencies, and synthetic-only scope. Unknown fields, incomplete definitions or unsupported primitives cannot be built into an executable catalog. Approval identity binds all these semantic fields, including dependencies.

Version is a positive integer. Canonical JSON uses sorted keys, compact separators, UTF-8 and no floating/nonfinite semantic values. SHA-256 of canonical semantic content is the definition digest. Editing any semantic field or compiler-primitive identity changes the digest and requires a new version and fresh approval. Display meaning and units are semantic content too. Reusing an existing metric_id/version with different content is rejected.

State is draft, approved or revoked. A dedicated local `approve` command takes explicit owner identity, metric_id, version and expected digest, displays the exact definition, and records explicit confirmation, UTC approval time and digest. It also checks that dependencies are approved. The approver alias is `capstone-data-owner`, representing the user; this is local operator identity, not enterprise authentication. Only the operator controlling the project approval files can invoke it. Chat, model output and public API cannot approve.

Approval/revocation events are append-only JSON records outside the serving database; active catalog manifests pin their event identities and content digests. Revocation or digest mismatch denies new execution immediately, including cached results and scheduled reports. Revoked versions cannot be silently reactivated by an old deployment manifest; replacement approval must be explicit and audited. Missing/unreadable approval files fail closed. No claim of cryptographic nonrepudiation or protection against a malicious local administrator is made.

Known draft/revoked/unapproved choices produce refusal/unapproved_definition before execution. Corrupted manifests, changed bytes under an existing version, unreadable approval state or inconsistent snapshot identity are integrity failures and produce operational_error, never a fabricated refusal success. Approval operations publish a new immutable catalog manifest; runtime mounts its containing directory read-only and reads the authoritative current revocation state separately before executing/publishing.

## 3. Shared population and period rules

The following are proposed exact v1 semantics, subject to Step 4 approval and later per-version owner approval:

- Required scope is a concrete survey ID or explicit all-surveys, UTC start inclusive and end exclusive, and optional region. Scope must lie within declared dataset coverage; unsupported survey/region is refused, missing scope is clarified. Full calendar months are used for monthly charts/reports; explicit UTC date ranges are allowed for scalar and comparison questions.
- An eligible invitation has eligible=1 and invited_at in [start,end), matching survey/region filters. Count each invitation once. A completed eligible response has that invitation's unique response marked completed and completed_at < end, within the immutable snapshot. An invitation completed after the period end remains in the denominator but is not counted as completed for that period. This is an invitation-cohort, period-end completion measure, not a count by completion-event date.
- Partial responses and ineligible invitations never contribute to completed-response count or satisfaction. A survey's unique satisfaction question supplies at most one score per response. Missing row or null score is excluded from satisfaction and valid-score count. Invalid scores are rejected by data validation, never silently clipped. Other question answers must not multiply counts.
- Region is the invitation's recorded region. Survey and region may be grouped separately or together; there is no participant-level segmentation or respondent-identification output. Filters apply consistently to all operands. An explicit all-surveys satisfaction summary is an answer-weighted mean across the common 1-5 instrument, not an average of survey means.

## 4. Metric inventory proposed for v1

| Metric ID | Definition / unit | Empty and zero behavior |
| --- | --- | --- |
| eligible_invitations | Count of eligible invitations in scope / invitations | Zero is a valid count. |
| completed_responses | Count of completed eligible invitations under section 3 / responses | Zero is a valid count, including zero eligible invitations. |
| completion_rate | 100 * completed_responses / eligible_invitations / percent | Denominator 0 gives null with reason no_data; numerator 0 with positive denominator gives 0.00%. |
| satisfaction_valid_responses | Count of eligible completed responses with valid satisfaction score / responses | Zero is a valid count. |
| satisfaction_mean | Sum of valid satisfaction scores / satisfaction_valid_responses / points on 1-5 scale | Denominator 0 gives null with reason no_data; never 0.00 points for missing observations. |

Compiler SQL returns integer counts and integer score sums from the same aggregate scope. Ratio/mean rendering uses exact integer operands and Decimal/rational arithmetic with ROUND_HALF_UP to two decimal places, once at presentation. Counts render as exact integers without fractional digits. Transport carries integer counts and canonical decimal strings, with null/status for no-data; Step 5 fixes precise payload syntax. There is no float-tolerance loophole: counts and operand integers match exactly; decimal display must match approved rounding exactly. Charts and reports use these same values and operands.

## 5. Approved descriptive derivations

The catalog must contain separately owner-approved `period_change` and `segment_change` definition versions before those views execute. Each binds approved base metric versions and the following rules: show base values for both explicit scopes and current-minus-baseline difference from unrounded rational operands, rounded only once. Completion-rate differences are percentage points, satisfaction differences are points, count differences are counts. Relative percentage change is outside v1 scope. Any null operand makes the difference null/no_data while retaining available base values and their provenance.

Period comparisons use the same survey/region filters and two explicit nonoverlapping ranges within coverage. A requested monthly segment breakdown uses the same two periods for every segment and shows each segment's own observed change. Direct segment comparisons use one period, the same survey scope, and two explicit region/survey segments. Never sum subgroup rates/means/differences into an aggregate change or call a segment a cause. Missing baselines require clarification; a zero difference is described as unchanged, even if the question assumes a fall.

An approved derivation records formula, units, operand definition versions, SQL/provenance references, filters and snapshot. No renderer invents new deltas, sample sizes, rankings, percentages or explanatory numbers. Sorting may use returned approved values, with stable label tie-breaking and nulls last; causal contribution or decomposition weights are not supported.

## 6. Compiler interface and fail-closed behavior

The compiler consumes a trusted resolved plan: approved metric/version, typed scope, allowed dimension(s), definition digests, approval event identities and snapshot identity. It constructs canonical SQL from fixed code-owned primitives and bind values; catalog/model/user text cannot introduce SQL fragments, identifiers or functions. Output is query text, parameters, approved operand schema and provenance plan. Guard rules are in [SP-03](sql-validation.md). Recheck approval identity immediately before execution; an in-flight request pins immutable definitions but must fail if their approval is revoked before execution/publication.

## 7. Numbered acceptance criteria and proving tests

All tests below are planned, not executed. Groups refer to the [planning matrix](../docs/planning/traceability-matrix.md).

| Criterion | Observable acceptance condition | Planned proving test | Requirement / group / measure |
| --- | --- | --- | --- |
| KNOW-AC-01 | Complete semantic definitions build; incomplete/unknown fields, arbitrary expressions and unsupported primitives fail. | test_knowledge_definition_completeness | SR-03 / T-03 / SM-02 |
| KNOW-AC-02 | Explicit owner approval binds exact version/digest; drafts, mutations, revoked/missing approvals and unapproved dependencies cannot execute. | test_knowledge_exact_version_approval_and_revocation | SR-04 / T-04 / SM-02, SM-03 |
| KNOW-AC-03 | All five base metrics match independent eligible-cohort arithmetic, exclude partial/ineligible/late completions and avoid answer-join multiplication. | test_compiler_independent_cohort_metrics | SR-06 / T-06 / SM-01 |
| KNOW-AC-04 | Count zero, null denominator, missing/null score and all-surveys answer-weighted means follow sections 3-4 exactly. | test_metrics_empty_missing_and_weighted_mean | SR-03 / T-03 / SM-01 |
| KNOW-AC-05 | Integer operands and HALF_UP decimal strings are exact; rounding occurs once; model values never enter result arithmetic. | test_metrics_exact_operands_and_rounding | SR-09 / T-09 / SM-01, SM-04 |
| KNOW-AC-06 | Period/segment derivations require approval, preserve operand lineage and units, and do not add subgroup rates or infer causes. | test_metrics_approved_descriptive_changes | SR-12 / T-12 / SM-01, SM-03 |
| KNOW-AC-07 | Only code-owned parameterized primitives compile; unknown scopes, identifiers, dimensions or approval identities fail before execution. | test_compiler_plan_and_parameter_boundary | SR-06 / T-06 / SM-05 |
| KNOW-AC-08 | CLI confirmation, version immutability, audit records and catalog-manifest identities are enforced without chat/API approval. | test_knowledge_approval_command_and_audit | SR-04 / T-04 / SM-02 |

## 8. Step boundary

These are specifications, not catalog JSON, approval records, API contracts or compiler code. The owner reviews precise semantics now; approve-command records and independently reviewed expected answers belong to their later authorized steps.

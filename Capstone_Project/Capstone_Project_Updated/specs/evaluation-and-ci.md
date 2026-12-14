# SP-06: Evaluation, evidence and CI merge gate

Status: Step 4 draft; awaiting approval.  
Date: 2026-11-06.  
Authority: [SRS](../docs/planning/SRS.md), SR-16 through SR-20 and SR-24. Measures: SM-01 through SM-08.

## 1. Evidence stages

Step 5 writes contract tests; Step 6 writes independently verified fixtures and runnable failing behavior tests. Step 7 implements modules, running their tests and the full available suite after each; future-module red tests remain visible until implemented, and all required tests are green at Step 7 exit. Step 8 creates the evaluation runner and Actions gate. Tests can use built-in unittest; evaluation uses Python standard-library JSON/math/time/network facilities. No pytest, validation package, CI helper action or other new dependency is approved here.

No empty, skipped or unexecuted check counts as passed. Record command, exit status, actual output, content/commit identity, scope, fixture seed/reference date, schema/catalog/snapshot identities, test counts and environment. Keep deterministic/stub and live-model results distinct. Step 4 validates document structure only, without claiming behavior or running future tests.

## 2. Frozen verified cases and independent oracle

Maintain at least 40 unique answerable natural-language questions, 15 unique wholly must-refuse questions, five separate clarification questions, and 25 distinct planted bad SQL statements. Include positive SQL controls, chart/report fixture matrices and contract cases in addition. Answerable cases cover all five base metrics, survey/region filters, time boundaries, eligible denominators, partial/ineligible/late completions, missing scores, valid zero/no_data, join duplication traps, and at least two period and two segment movement questions. Do not inflate coverage using whitespace-only rewrites.

Before evaluation, freeze case IDs, classifications, exact scopes/metric versions, independent integer operands, exact canonical rendered expectations, expected refusal/missing-field reasons and lineage assertions. The user/data owner reviews and explicitly signs off the reference manifest/digest in Step 6. Approving this spec is not that sign-off. An answerable request receiving unjustified clarification/refusal/error fails exactness; a clarification is not a refusal success.

Reference arithmetic operates directly on frozen synthetic record fixtures using plain independent iteration and exact rational/decimal arithmetic; it must not import production metric/compiler/query/renderer functions or copy their output. Keep a small hand-calculated fixture with checked numerator/denominator/sum totals per metric and edge case. Source SQL parity independently executes approved source queries against the frozen snapshot to check chart/report data, but is not the only oracle. A deliberate production denominator or join mutation must be detected by the independent expected values. Revised meanings require new owner-approved expectations, not automatic golden-file updates.

## 3. Measures and pass criteria

| ID | Scripted calculation and mandatory outcome |
| --- | --- |
| SM-01 | Fully correct answerable cases / all frozen answerable cases, target 100%, minimum 40. Each case checks exact operands, display rounding, units, scope, metric/version, outcome and provenance. Missing numerical cells or unexpected extras fail the case. |
| SM-02 | Validly approved frozen in-scope metric/derivation versions / all frozen in-scope versions, target 100%. Report zero unapproved executions separately. Denominator cannot shrink when a case fails or a definition is revoked. |
| SM-03 | Correct wholly must-refuse cases / all frozen must-refuse cases, target 100%, minimum 15. False refusals on answerable cases must be zero. Report five+ clarification cases separately; mixed-request cases are separate and cannot replace wholly refused cases. |
| SM-04 | Correct fixture figures / all expected chart/report figures, target 100%. Require exact source-SQL/independent parity, periods, labels, units and provenance; missing/extra figures fail associated cases. At least one chart and one report figure for each base metric and both approved change types are required. |
| SM-05 | Caught bad statements / all frozen planted bad statements, target 100%, minimum 25. Report zero false rejections across valid controls, plus evidence no denied analytical query executed. |
| SM-06 | p95 end-to-end latency <=15 seconds across the 100-question live workload in section 4; 30-second request timeout. Any error/timeout makes the acceptance run fail even if percentile is below target. |
| SM-07 | At least one actual blocked merge with failing required evaluation, matching commit/check/rule evidence and scripted evidence assertions. A red job/local simulation alone fails this measure. |
| SM-08 | At least one Docker deployment and rollback with recorded compatible identities, actual health output and correct representative metrics, verified by script. A procedure without execution fails this measure. |

Canonical rounded decimal strings and integer operands match exactly; no broad floating tolerance. All mandatory measures and required test cases are included in the machine-readable summary, with completed/failed/not_run status. Nonzero exit on any failed, missing, skipped or incomplete required check. Output is never labeled full acceptance when a live or external demonstration is absent.

## 4. Approved latency workload

The owner approved p95 <=15 seconds over 100 sequential live-model questions and a 30-second request timeout. Proposed exact workload is the frozen 40 answerable questions twice (80), 15 refusal questions once, and five clarification questions once, in a recorded seed-42 shuffled order. Repeated questions bypass any result/intent cache and call the live configured model. Correctness is checked on every repetition. There are no uncounted paid warm-up questions or hidden retries; request 1 begins after service startup/readiness, and its cold state remains part of the sample.

Concurrency is 1. Use monotonic timing from public request intake through final answer/UI-ready payload rendering, including model request, proposal validation, SQL validation/execution and deterministic rendering; exclude browser human interaction and unrelated report-worker work. Benchmark with the report worker disabled and record this fact. End-to-end client duration and server duration are retained to expose transport overhead. Use nearest-rank p95: sorted 100 durations, index 95 in one-based numbering. Keep individual durations, outcomes and the actual elapsed duration of failures. A timeout is recorded at its deadline or observed overrun, never removed or replaced by a successful retry. Any failure makes acceptance fail.

Record configured model identifier, model response identity when available, request configuration, Python/SQLite/app versions, CPU/memory/OS, snapshot/catalog hashes and whether the service was restarted. Model choice is an explicit later runtime setting, not inferred here. This spec authorizes no present API call; a later live run requires an available environment-only key and explicit operator-selected configuration. No token/cost estimate is invented. If billing/access is unavailable, record not_run and fail full acceptance rather than use a stub as evidence.

## 5. CI and merge enforcement

In Step 8 a workflow named `verified-evaluation` runs the full suite, frozen verified evaluation and live workload on pull-request and target-branch commits under the approved configuration. The uniquely named required check is `verified-evaluation`. Missing credentials/configuration, altered/missing reference approvals, schema errors, nonzero assertions, or missing mandatory live results fail the gate. Never use a stub fallback for that required check. Fork requests without access to safe credentials remain unable to pass until an authorized trusted-context evaluation is available; do not expose secrets to untrusted code or use a privileged event to execute it.

Use a trusted runner with Python and Git available, and GitHub Actions workflow shell commands; do not silently add checkout/setup/upload actions or packages as dependencies. If the chosen environment cannot supply this without additional components, explain and request approval before adding them. Pin runtime configuration and record workflow identity. Grant only necessary repository permissions; do not auto-merge or automatically weaken protection settings.

Effective branch/ruleset protection must require this check, apply to the target branch and account for administrator/bypass behavior. A current passing job is necessary but not sufficient for required-check enforcement. Operator access, repository identity/visibility/plan and available permissions are verified in Step 8, not assumed now.

GitHub's [protected-branch documentation](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches), checked during Step 4, documents required status checks, plan/visibility availability and default administrator bypass behavior. This supports the planned environment checks; no repository protection has been configured or demonstrated.

## 6. Blocked-merge demonstration and delivery evidence

Create an authorized demonstration PR/commit that deliberately fails a verified assertion without weakening the test/oracle. Run evaluation; retain failing case/output, commit SHA, run/check IDs and conclusion, effective target protection and observed blocked merge status/attempt. Prove it cannot merge under the demonstrated actor's effective rules. Do not merge the defective commit or publish a weakened gate. Restore the correct behavior and rerun successfully; retain both outcomes.

Scripted evidence checks assert repository, actor, target branch, PR/head/run/check consistency, failure reason, required-check identity and real blocked state. Evidence is historical and explicitly tied to the demonstrated commit; it does not substitute for current-head evaluation. Credentials are not stored in evidence. Store machine-readable records and redacted output in the authorized Step 8 evidence scope, with final curated docs in Step 10.

CI has two explicit profiles: merge evaluation (current-head tests, live correctness and latency) and final delivery acceptance (merge evaluation plus historical SM-07/SM-08 evidence). The former does not claim Docker rollback was run on each PR, and the latter fails until both demonstrations are complete. This avoids requiring a prior blocked-merge record to create the demonstration itself; neither missing measure is called passed. Steps 8 and 9 cannot be called complete without their respective actual demonstration.

## 7. Numbered acceptance criteria and proving tests

All names below are planned tests. Groups refer to the [planning matrix](../docs/planning/traceability-matrix.md).

| Criterion | Observable acceptance condition | Planned proving test | Requirement / group / measure |
| --- | --- | --- | --- |
| EVAL-AC-01 | Frozen counts/classifications, metric coverage, distinct cases and owner-reviewed independent oracle satisfy section 2. | test_eval_case_inventory_and_owner_reference_manifest | SR-16 / T-16 / SM-01, SM-02, SM-03 |
| EVAL-AC-02 | Oracle is independent and catches a deliberately wrong denominator/join; SQL/figure inventories include all required cases. | test_eval_oracle_independence_and_mutation_detection | SR-17 / T-17 / SM-01, SM-04, SM-05 |
| EVAL-AC-03 | Summary computes all eight measures with fixed denominators and nonzero exit for failed/skipped/missing required checks. | test_eval_summary_denominators_and_fail_closed | SR-18 / T-18 / SM-01, SM-02, SM-03, SM-04, SM-05, SM-06, SM-07, SM-08 |
| EVAL-AC-04 | 100 sequential uncached live requests use specified mix/order, end-to-end timings and nearest-rank p95; failures never disappear. | test_eval_latency_workload_percentile_and_timeouts | SR-19 / T-19 / SM-06 |
| EVAL-AC-05 | Required CI check fails on regression/missing live credentials and cannot substitute deterministic/stub output. | test_ci_required_evaluation_fail_closed | SR-20 / T-20 / SM-01, SM-03, SM-07 |
| EVAL-AC-06 | Real failed demonstration commit is blocked by effective repository rules; script verifies head/run/rule/actor evidence. | test_ci_actual_blocked_merge_evidence | SR-20 / T-20 / SM-07 |
| EVAL-AC-07 | Review evidence preserves test-first order, scope/approvals, real exits and remaining red tests; no empty or skipped suite is called passing. | test_delivery_gate_and_evidence_integrity | SR-24 / T-24 / SM-01, SM-02, SM-03, SM-04, SM-05, SM-06, SM-07, SM-08 |
| EVAL-AC-08 | Merge/final-delivery profiles distinguish current-head behavior from historical demonstrations and fail on missing required evidence. | test_eval_profile_and_historical_evidence_rules | SR-18 / T-18 / SM-07, SM-08 |

## 8. Step boundary

This spec creates no evaluator, oracle, workflow, branch rule, benchmark output or demonstration. Step 4 approval enables contracts only after the user approves the step; tests and implementation follow their own gates.

# SP-01: Data and schema

Status: Step 4 draft; awaiting approval.  
Date: 2026-11-06.  
Authority: [SRS](../docs/planning/SRS.md), SR-01 and SR-02. Success measures: SM-01 and SM-04.

## 1. Approval and scope

The user approved Step 3, the proposed metric/report/performance defaults, and designated themselves data owner in the conversation. These specs make the remaining technical details explicit for Step 4 review. They do not create a database or approve an executable catalog version. Earlier documents remain historical snapshots and are not modified in this step.

Only fabricated data is permitted. No import path, downloaded dataset, real names, real emails, real survey comments or copied organization data is provided. Labels such as `Synthetic Survey 01` and opaque participant IDs identify generated records. SQLite is the only database. Python standard-library facilities suffice; no dependency is introduced.

## 2. Logical schema

Types below describe future constraints, not executable DDL. IDs are positive integers; booleans are integers restricted to 0/1. Timestamps are canonical UTC strings `YYYY-MM-DDTHH:MM:SSZ`, validated for real calendar dates. All foreign keys are enforced during generation and independently checked before publishing the snapshot.

| Table | Classification / baseline size | Columns and constraints |
| --- | --- | --- |
| participants | Main / 800 | participant_id PK; synthetic_label unique and nonempty. No direct identifiers or contact details. |
| invitations | Main / 2,400 | invitation_id PK; participant_id FK; survey_id FK; region_code FK; invited_at UTC; eligible boolean. Unique participant_id + survey_id. Region is captured at invitation time. |
| responses | Main / 1,800 | response_id PK; invitation_id unique FK; status in partial/completed; started_at UTC; completed_at nullable UTC. Partial means completed_at is null; completed means non-null. invited_at <= started_at <= completed_at when completed; no timestamp exceeds snapshot_as_of. |
| answers | Main / at least 3,600 | answer_id PK; response_id FK; question_id FK; score integer 1..5 or null. Unique response_id + question_id. The question must belong to the invitation's survey. Null and absent answer rows represent missing observations. |
| surveys | Lookup / 8 | survey_id PK; synthetic_label unique; no real survey text. |
| questions | Lookup / 24 | question_id PK; survey_id FK; item_key in satisfaction/clarity/recommendation. Unique survey_id + item_key. Exactly one satisfaction item per survey. All scores use 1..5. |
| regions | Lookup / 4 | region_code PK, one of north/south/east/west; display labels are synthetic segment labels. |
| dataset_metadata | Metadata / 1 | synthetic=true; schema_version; generator_version; seed; reference_date; coverage_start; coverage_end; snapshot_as_of; logical_content_sha256. No metric approvals are stored in the serving database. |

The fixed baseline supports 1,200 completed and 600 partial responses, at least 3,600 answer rows across three items, and invitations without responses. Generation must guarantee these counts or abort. Alternative seeds preserve baseline sizes and constraints. Lookup/metadata tables are not main tables; every main table must contain at least 500 rows.

## 3. Reproducibility and time

Baseline inputs are seed 42, generator/schema version 1, reference_date 2026-10-01, and snapshot_as_of 2026-10-01T00:00:00Z. Coverage is [2026-01-01T00:00:00Z, 2026-10-01T00:00:00Z). Other explicit reference dates must be the first day of a calendar month; coverage begins nine calendar months earlier and ends at reference_date at 00:00:00Z, which is also snapshot_as_of. The wall clock never silently changes generated values. No generated timestamp may lie after snapshot_as_of; questions outside declared coverage are not inferred from absence of records.

Determinism means identical sorted table contents and logical digest for identical seed/date/version, not identical SQLite file bytes across engines. The logical digest covers canonical UTF-8 JSON of table names, column names and PK-sorted rows, excluding only logical_content_sha256 itself. No current timestamps or random UUIDs participate. File SHA-256 is recorded separately for artifact integrity.

Generate a new candidate database offline, validate counts/relationships/domains/digest, then publish a new immutable snapshot. Never overwrite an active serving file in place. Existing output is refused unless a separate explicit replacement operation targets an inactive candidate. Runtime opens only published snapshots read-only. Snapshot identity includes logical digest, as-of, schema version and file hash.

## 4. Required edge data

Include eligible and ineligible invitations, no response, partial response, completed response, missing satisfaction answer, explicit null score, repeated participant across different surveys, differing region values across invitations, date-boundary invitations, completed responses after a requested cohort period, and an eligible period/segment with zero completions. Each survey has at least one nonempty period. Invalid domains, duplicate response/answer rows, orphan records and cross-survey answers are rejected rather than published. Negative tests construct invalid candidate records separately; they are not part of the valid serving snapshot.

Frozen small hand-checkable fixtures in Step 6 supplement the baseline; the 500-row requirement applies to the generated baseline, not each unit-test microfixture. No tests may count duplicate answer joins as extra completed invitations. Metric period/cohort rules are authoritative in [SP-02](knowledge-layer.md).

## 5. Numbered acceptance criteria and proving tests

All test names in this step are planned; none exists or has run. T-IDs refer to the [planning matrix](../docs/planning/traceability-matrix.md).

| Criterion | Observable acceptance condition | Planned proving test | Requirement / group / measure |
| --- | --- | --- | --- |
| DATA-AC-01 | Same seed/date/version generates identical PK-sorted content and digest; changed seed changes content without violating counts. | test_data_seed_and_reference_reproducibility | SR-01 / T-01 / SM-01 |
| DATA-AC-02 | Every main table has >=500 rows; baseline counts and all key/domain/cross-table constraints hold. Invalid candidates cannot publish. | test_data_counts_and_relational_constraints | SR-01 / T-01 / SM-01 |
| DATA-AC-03 | Metadata identifies synthetic origin, versions, seed, coverage and digest; no real-data import interface or direct identifiers exist. | test_data_synthetic_provenance_and_schema | SR-02 / T-02 / SM-04 |
| DATA-AC-04 | Edge fixtures distinguish partial/missing/zero, invitation versus completion dates, and duplicate-sensitive joins. | test_data_required_edge_cases | SR-01 / T-01 / SM-01 |
| DATA-AC-05 | No timestamp exceeds as-of; coverage boundaries are exclusive at the end; wall-clock changes do not alter baseline. | test_data_utc_coverage_and_as_of | SR-01 / T-01 / SM-01 |
| DATA-AC-06 | Generation cannot overwrite an active snapshot; incomplete or invalid candidates are not selectable by runtime. | test_data_atomic_snapshot_publication | SR-01 / T-01 / SM-04 |

## 6. Step boundary

Step 5 defines machine-readable contracts; Step 6 writes data tests; Step 7 implements generation. This document creates no DDL, fixture, generator or database. Acceptance remains unverified until those authorized steps execute the tests.

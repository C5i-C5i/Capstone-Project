# Traceability matrix

Status: Historical planning matrix; see [current capstone readiness](../capstone-readiness.md).  
Original date: 2026-11-06.

Sources: [BRD](BRD.md), [SRS](SRS.md), [project plan](project-plan.md). This preserves the original planned requirement -> spec -> test -> success metric map. Specifications and executable tests were added later; planned identifiers are not themselves proof that a check passed.

## Planned specification index

| ID | Planned path | Domain |
| --- | --- | --- |
| SP-01 | specs/data-and-schema.md | Synthetic data, tables, constraints and reproducibility |
| SP-02 | specs/knowledge-layer.md | Metric definitions, versions, approval and compiler semantics |
| SP-03 | specs/sql-validation.md | SQL guard, execution authorization and limits |
| SP-04 | specs/qa-agent.md | Intent, compilation orchestration, answers, provenance, refusals and movement |
| SP-05 | specs/charts-and-reports.md | Shared figures, descriptive trends and automated local reports |
| SP-06 | specs/evaluation-and-ci.md | Independent oracles, metrics, latency and merge gate |
| SP-07 | specs/deploy-and-rollback.md | Docker, health and restoration evidence |
| SP-08 | specs/security-and-logging.md | Secrets, model boundary, logging and operational controls |

## Requirement mapping

Each T-ID denotes a planned proving-test group, not a count of cases. Minimum verified question and planted-query counts are enforced by SR-16 through SR-18. SM-01 through SM-08 are defined in BRD and SRS; process/security rows map to the outcomes they protect and do not imply those aggregate metrics alone prove the requirement.

| Business requirement | Software requirement | Planned spec | Planned proving tests | Success metric |
| --- | --- | --- | --- | --- |
| BR-01 | SR-01 | SP-01 | T-01: same seed/date/version gives identical logical data; main tables >=500; constraints and edge cases | SM-01, SM-04 |
| BR-01 | SR-02 | SP-01, SP-05, SP-08 | T-02: synthetic metadata and UI/chart/report labels; no real-data import path | SM-01, SM-04 |
| BR-02 | SR-03 | SP-02 | T-03: complete metric schema and semantic constraints; incomplete definitions rejected | SM-02 |
| BR-02 | SR-04 | SP-02, SP-08 | T-04: approve exact version; deny draft, changed and revoked definitions; preserve audit identity | SM-02, SM-03 |
| BR-04 | SR-05 | SP-04, SP-08 | T-05: malformed/unknown/extra model fields, SQL, answer numbers and injected instructions rejected | SM-01, SM-03 |
| BR-04 | SR-06 | SP-02, SP-03, SP-04 | T-06: approved templates and identifiers only; values bound; independent result expectations | SM-01, SM-05 |
| BR-04 | SR-07 | SP-03 | T-07: validation before execution; denied query cannot reach analytical executor | SM-05 |
| BR-04 | SR-08 | SP-03, SP-08 | T-08: read-only connection, prohibited operations and resource limits; approved positive controls | SM-05 |
| BR-03, BR-04 | SR-09 | SP-02, SP-04, SP-05 | T-09: rendered numbers from results/approved derivations only; tampered model values never displayed | SM-01, SM-04 |
| BR-03 | SR-10 | SP-04, SP-05 | T-10: every figure resolves definition, parameters, SQL, snapshot and operand lineage | SM-01, SM-04 |
| BR-05 | SR-11 | SP-04 | T-11: 15+ must-refuse cases; separate clarification cases; no false refusal of approved questions | SM-03 |
| BR-06 | SR-12 | SP-02, SP-04, SP-05 | T-12: approved period and segment movement; ambiguous baseline clarification; unsupported breakdown and causal refusal | SM-01, SM-03, SM-04 |
| BR-07 | SR-13 | SP-05 | T-13: every chart/report figure matches source SQL and independent answers for pinned inputs; missing versus zero | SM-04 |
| BR-07 | SR-14 | SP-05, SP-08 | T-14: configured cadence and periods, version pinning, duplicate-run policy, failed-run publication prevention | SM-04 |
| BR-03, BR-05, BR-07 | SR-15 | SP-04, SP-05, SP-08 | T-15: JSON Schema/OpenAPI positive and negative contract cases; UI outcomes, labeling, provenance and textual chart values | SM-01, SM-03, SM-04 |
| BR-08 | SR-16 | SP-06 | T-16: 40+ independently verified answerable questions, 15+ required refusals, separate clarification set and owner-reviewed oracle | SM-01, SM-02, SM-03 |
| BR-08 | SR-17 | SP-03, SP-05, SP-06 | T-17: 25+ distinct planted bad statements and positive controls; source-SQL/independent chart and report checks | SM-04, SM-05 |
| BR-08 | SR-18 | SP-06 | T-18: all metric denominators/configuration recorded; missing/skipped/failed required evaluation returns failure | SM-01, SM-02, SM-03, SM-04, SM-05, SM-06, SM-07, SM-08 |
| BR-08 | SR-19 | SP-06 | T-19: scripted end-to-end latency, deterministic percentile checks, approved workload and failure accounting | SM-06 |
| BR-08 | SR-20 | SP-06 | T-20: failing required check blocks demonstrated merge; scripts inspect retained effective-rule/run/commit evidence | SM-07 |
| BR-09 | SR-21 | SP-07, SP-08 | T-21: Docker health, immutable version identity and representative metric smoke; no baked key | SM-08 |
| BR-09 | SR-22 | SP-07 | T-22: restore prior compatible app/catalog/snapshot; health and metric checks with before/after output | SM-08 |
| BR-10 | SR-23 | SP-08 | T-23: environment-only key, redacted artifacts/errors/logs, bounded model context and correlated audit records | SM-02, SM-05, SM-08 |
| BR-10 | SR-24 | SP-06, SP-08 | T-24: dependency/file-scope review, approval and spec/test/evidence order; no required check falsely marked passing | SM-01, SM-02, SM-03, SM-04, SM-05, SM-06, SM-07, SM-08 |

## Coverage and evidence status

Planned coverage is 10 business requirements, 24 software requirements, eight specification domains, 24 proving-test groups, and eight success/evidence measures. Every software requirement maps to at least one business requirement, planned spec, test group and success measure. This is trace coverage only, not implementation or metric-definition approval coverage.

No future spec, contract, executable test, independent oracle, database, model run, benchmark, GitHub workflow, blocked merge, Docker deployment or rollback exists in the Step 2 deliverables. All behavioral checks and success measures remain unverified. Step 2 validation checks the document graph and ID coverage only. Actual per-case outcomes and evidence links will be added only in the authorized steps.

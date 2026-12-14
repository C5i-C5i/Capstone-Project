# Project plan

Status: Historical delivery plan; application and later-step artifacts exist, but capstone acceptance is incomplete.  
Original plan date: 2026-11-06.  
Panel approval: User confirmed "panel approved" in the original planning conversation. On 2026-12-14 the user authorized a repository-wide capstone readiness review, architecture update and six-slide presentation; see [current readiness](../capstone-readiness.md).

## Delivery method

Deliver specifications and contracts, then executable failing tests, then code. Change only files named by the active step. Each step ends with actual relevant-check and full-available-suite output, an explanation of what it proves, limitations, and a stop for user approval. Expected red tests are recorded as failures, never described as passing. Where no application suite exists, say so and run suitable document checks without creating later-step test artifacts.

If requirements or specifications are unclear or conflict, stop the dependent work and ask the user. No deadline or budget was supplied; this plan uses dependency gates rather than invented dates. This capstone introduces no extra dependency without explanation and explicit approval. The current documents add none.

## Milestones and exit evidence

| Step | Deliverables and scope | Exit evidence and approval gate |
| --- | --- | --- |
| 1 | Three planning documents in docs/planning/ | Documents checked; use case approved by user on behalf of panel. Historical files remain unchanged in Step 2. |
| 2 | docs/planning/BRD.md, SRS.md, project-plan.md, traceability-matrix.md | Requirements and future spec/test/metric links checked for coverage, valid local links, and scope. Stop for user approval. |
| 3 | README.md with status table; AGENTS.md; four local skills for README writing, spec writing, test-first work, evidence recording; specs/, contracts/, data/, knowledge/, src/, tests/, eval/, docs/ | Inspect requested structure, rules, skills and status accuracy. Select exact skill locations at this step. Stop for approval. |
| 4 | Eight numbered specifications in specs/ | Each requirement traced to numbered acceptance criteria and named proving tests; resolve semantic and operational decisions below. Stop for approval. |
| 5 | JSON Schema and OpenAPI contracts in contracts/ and contract tests in tests/ | Run contract checks, reporting any expected unimplemented-provider failures accurately; verify positive/negative payload coverage. Stop for approval. |
| 6 | Independently verified answer fixtures and failing tests: 40+ answerable, 15+ must-refuse, 25+ planted bad SQL, clarification, chart/report accuracy cases | Execute full suite and show expected behavior failures caused by absent functionality, not broken test imports or invalid fixtures; inspect independent oracle and owner review. Stop for approval before code. |
| 7 | Implement authorized modules one at a time in the locations established in Steps 3-6 | For each module run its tests and full suite, explaining results. Establish green implemented-module checks; future-module tests may remain expected red until their module is implemented and must remain visible. All required tests must be green at Step 7 exit. Stop for approval. |
| 8 | Evaluation script in eval/ and GitHub Actions merge workflow/configuration | Run complete evaluation and full suite, configure effective required checks with available access, demonstrate a real blocked merge and retain evidence. Stop for approval. |
| 9 | Docker deployment and health-check configuration plus rollback demonstration | Build/run, verify health and metric behavior, deploy changed version, restore previous compatible version/catalog/snapshot, show output and full-suite results. Stop for approval. |
| 10 | Final README, architecture diagram, evidence and limitations documents, demo script | Execute documented demo and verification commands, check links and evidence completeness, report measured results and remaining limits. Stop for approval. |

Step 7's treatment of future red tests is the proposed interpretation of "tests green after each" in a repository that already contains all failing Step 6 tests: green checks for the implemented scope, transparently reported remaining red tests, and a fully green suite at the final module. This interpretation requires explicit user resolution before Step 7 begins; if green full-suite results are required after each module, the sequencing must be agreed first. No skipping, marking xfail, or weakening assertions to hide unimplemented work is permitted.

## Module sequence for Step 7

| Order | Module | Required evidence before advancing |
| --- | --- | --- |
| 1 | Seeded data generator | Reproducibility, main-table sizes, constraints, synthetic provenance, edge fixtures. |
| 2 | Knowledge-layer builder and approve command | Complete definitions; exact-version approval; changed/draft/revoked denial. |
| 3 | SQL guard | All planted bad queries rejected and approved controls accepted; execution prevention and limits. |
| 4 | Metric compiler | Approved semantic queries, bound parameters, independent expected results and correct provenance. |
| 5 | QA agent | Strict model proposal validation, supported answers/movement, refusal/clarification, model/API errors, no model numbers. |
| 6 | Charts and reports | Shared-path values, source-SQL parity, independent reference accuracy, period labels and automated-job behavior. |
| 7 | API | Positive and negative contract compliance, operational error separation, correlations and secrets handling. |
| 8 | Minimal UI | Synthetic labeling, displayed numbers and provenance, clarification/refusal flows and accessible chart values. |

## Decisions and dependencies

| ID | Decision or dependency | Owner and latest resolution point |
| --- | --- | --- |
| D-01 | Designate the synthetic-data owner/approver and approve concrete metric versions and expected answers. User/panel approval is not automatically metric approval. | User designates owner before knowledge approval or verified answer sign-off; role/process defined in Step 4. |
| D-02 | Fix main/lookup tables, metric formulas, populations, joins, filters, dimensions, time boundaries, rounding/tolerances, empty/missing rules, and descriptive comparison semantics. | User/data owner during Step 4; stop affected spec work for unclear meanings. |
| D-03 | Select automated local report cadence, execution mechanism, output form, definition-change and duplicate-run handling. No extra scheduler dependency is approved. | User during Step 4 charts/reports spec. |
| D-04 | Set latency budget, workload, sample count, percentile method, concurrency, cold/warm policy, timeout accounting, model configuration and API-cost expectations. | User before Step 4 evaluation spec approval; no model or paid call is selected or run in Step 2. |
| D-05 | Agree SQL resource limits, security/log redaction and retention, deployment target and health/rollback procedure. | User during relevant Step 4 specs; verify available environment before dependent implementation. |
| D-06 | Verify GitHub repository, permissions, plan/visibility support for required checks, bypass policy, and access for a real blocked-merge demonstration. | User/operator before Step 8 external configuration. If unavailable, report blocked evidence requirement; never substitute a local red test as proof. |
| D-07 | Verify Docker availability and select compatible immutable application/catalog/snapshot identities. | Engineer/operator before Step 9 demonstration. |
| D-08 | Confirm Step 7 handling of future-module red tests versus "tests green after each." | User before implementation; do not silently weaken full-suite expectations. |

Open decision items are not conflicting executable specs: none exist yet. They do not prevent drafting this requirements package. When a later step depends on them, stop and ask before choosing behavior. The Step 2 approval review may resolve them earlier.

## Evidence and change control

Use the [traceability matrix](traceability-matrix.md) as the planned map from business and software requirements to future specs, tests and success measures. A planned path is not evidence that a file exists or a check passed. Step 4 will refine spec references to acceptance-criterion IDs; Steps 5-6 will bind planned test IDs to actual test names.

Record commands, real stdout/stderr and exit status, commit or content identity, fixture seed/reference date, definition and database versions, environment and model configuration, durations, and errors as applicable. Never record API secrets or real data. Live-model evidence and deterministic stub evidence must be labeled separately; no stub can prove live-model exactness or latency.

Evaluate changes to approved requirements before editing dependent specs/contracts/tests. A metric definition change invalidates its approval and requires a new version, owner review and corresponding independent expected-answer review. Never update expected results solely to match production output. Step 10 must report limitations including synthetic-only external validity, finite verified coverage, deployment scope and any unmet evidence requirement.

# Software requirements: Survey Metric Assistant

Status: Step 2 draft; awaiting user approval.  
Date: 2026-11-06.  
Business authority: [BRD](BRD.md). This document defines requirements, not API contracts, executable tests, or implementation.

> Historical planning snapshot. Later specifications, contracts, tests and implementation are present in this repository. See [capstone readiness](../capstone-readiness.md) for current recorded evidence and acceptance gaps.

## System boundary and trust

The system comprises a synthetic-data generator, versioned metric catalog with explicit approval, deterministic SQL compiler and guard, read-only execution path, model-backed intent selection, shared result rendering, reports, API, and a minimal local survey-app UI. Offline generation may write a new synthetic database; the serving connection cannot write. Approval metadata is separate from the serving database and cannot be changed through chat.

The model and user text are untrusted. A model response cannot authorize a metric, choose arbitrary SQL, approve a definition, introduce a function or identifier, or supply an analytical number. The model can propose an approved metric identifier and permitted parameters only. A multi-metric descriptive view must resolve every constituent metric and parameter under the same controls.

## Functional requirements

Each requirement has a planned proving-test identifier in the historical traceability matrix. This text records the original planning stage; later specs and tests are in the repository.

| ID | Requirement |
| --- | --- |
| SR-01 | A seeded script shall generate SQLite data deterministically from an explicit seed, fixed reference date, and generator version. The data/schema spec shall classify every table as main or lookup; every main table shall contain at least 500 rows and obey declared relationships and domain constraints. |
| SR-02 | Only fabricated records shall be used. Database metadata shall identify synthetic provenance and generation inputs; UI, charts, reports, and demo evidence shall visibly identify synthetic data. No import of real survey data shall be provided. |
| SR-03 | The knowledge catalog shall define stable metric ID, version, meaning, population, grain, formulas, allowed dimensions/filters, joins, time semantics, units, rounding, missing-data rules, and lineage. Incomplete definitions shall not become executable. |
| SR-04 | A dedicated approve command shall record owner identity, time, and exact approved definition identity. Draft, changed, revoked, or otherwise invalid approvals shall fail closed. A definition change shall require a new version and fresh approval; earlier approval shall never transfer automatically. |
| SR-05 | The QA agent shall validate structured model proposals against the catalog and allowed parameters. Unknown IDs, unexpected fields, model-supplied SQL or answer numbers, malformed output, and disallowed arguments shall never reach execution as instructions. |
| SR-06 | Code shall compile only approved metric definitions into parameterized SQL, with identifiers and operations taken from approved code/catalog structures. User/model values shall be bound as data. Neither user text nor model SQL shall be executed. |
| SR-07 | The SQL guard shall validate the compiled query and bound parameters before analytical execution; a failed validation shall prevent execution. Later SQL specifications shall define an enforceable allowlist for operations, tables, columns, joins, functions, and statement shape. |
| SR-08 | Runtime shall open the serving SQLite database read-only and deny writes, schema changes, attachments, extension loading, multiple statements, unauthorized reads, and disallowed operations. Query effort, output size, and deadlines shall be bounded by limits fixed in Step 4. Positive approved-query controls shall accompany rejection tests. |
| SR-09 | Code shall obtain every analytical number from approved query results or explicitly approved deterministic derivations with operand lineage. Numerical narratives and labels shall use deterministic rendering; the model shall never generate result numbers. A numerical difference, rate change, or sample size requires the same approval and provenance as any other metric. |
| SR-10 | Each returned number shall identify definition ID/version and meaning, units, filters, period, snapshot, parameterized SQL and bound values, and any approved rounding or derivation. The UI/report may link to a shared provenance record, but no figure may be orphaned. |
| SR-11 | Unsupported data or definitions, write requests, forecasting, and causal claims shall return explicit refusals with stable reasons and no invented result. Missing scope with a valid approved interpretation shall produce a clarification without speculative execution. Unsupported portions of mixed requests shall be identified separately. |
| SR-12 | Supported movement questions shall return approved descriptive comparisons across explicit periods or permitted segments. Comparisons shall expose scope and observed changes without causal attribution. Ambiguous baseline/segment choices require clarification; unavailable breakdowns require refusal. Nonadditive rates shall not be presented as additive causal contributions. |
| SR-13 | Chat, charts, trend series, and reports shall use the same compiler and result/provenance path. Comparisons across outputs shall pin definition versions, parameters, and the same immutable data snapshot. Missing values and zero shall be distinguished according to approved definitions; presentation shall not silently recalculate values. |
| SR-14 | Reports shall be generated automatically on an explicitly configured local cadence, using approved, pinned metric versions and declared periods. Jobs shall record schedule inputs, run status, snapshot and provenance; failures shall not publish fabricated or partly successful figures as a complete report. Cadence, scheduler mechanism, duplicate-run handling, and version-change policy require Step 4 approval. |
| SR-15 | The API and minimal UI shall expose answer, clarification, refusal, and operational-error outcomes with request correlation, synthetic labeling, accessible textual chart values, and inspectable provenance. Step 5 shall define JSON Schema and OpenAPI contracts plus positive and negative contract tests before implementation. |

## Evaluation and nonfunctional requirements

| ID | Requirement |
| --- | --- |
| SR-16 | A versioned verified set shall contain at least 40 answerable questions with independently computed expected results, at least 15 must-refuse questions, and separate clarification cases. Reference computation shall not reuse production compiler/results; include independent fixture arithmetic and owner review. Cases shall exercise denominators, joins, boundary dates, missing/empty data, and approved period/segment movement. |
| SR-17 | At least 25 planted bad SQL statements shall exercise distinct prohibited behaviors and bypass attempts under the guard/executor boundary. Chart/report tests shall compare every fixture figure against source SQL and independently checked expected results. SQL controls shall prove both rejection and valid-query execution. |
| SR-18 | An evaluation script shall produce machine-readable metrics, denominators, case outcomes, configuration and reproducibility identities, and actual run output. It shall fail on failed assertions, missing required cases/approvals, skipped required checks, or incomplete evaluation. No result shall be marked passed solely because no cases ran. |
| SR-19 | Scripted latency measurement shall include request intake through final result rendering, including model latency, validation, and execution. Record a monotonic clock, sample count, concurrency, environment, model/configuration, cold/warm state, failures and timeouts. Numerical budget, sample workload and percentile method shall be approved in Step 4 before performance acceptance is claimed. |
| SR-20 | GitHub Actions shall run the verified evaluation as a required merge check. A failing-case demonstration shall retain commit/run identity, failing output, effective protection settings and a real blocked-merge result, accounting for bypass privileges. Local simulations or a red CI job alone shall not satisfy this requirement. |
| SR-21 | Docker deployment shall identify the immutable application version, definition catalog and synthetic snapshot. A health check shall verify the service and required local dependencies with bounded work; deployment evidence shall include actual health output and a representative metric smoke check. No real API secret shall be baked into image layers. |
| SR-22 | Rollback shall restore a prior known application, compatible approved catalog and synthetic snapshot, then run health and representative metric checks. Retain before/change/after identities and actual command output. An unexecuted rollback procedure shall not count as a demonstrated rollback. |
| SR-23 | The GPT API key shall be read only from an environment variable and never committed, embedded in artifacts, printed, or logged. Send only necessary synthetic context to the model. Logs shall contain correlation, metric/version, validation/approval outcome, snapshot, timing and error categories, without secrets or uncontrolled raw prompt/model-output logging. Retention and redaction rules shall be specified before code. |
| SR-24 | Use only authorized tools. Explain and obtain approval for every extra dependency before adding it. Start without RAG; add retrieval only for an established documentation need. Apply specification-first work, step-specific file scope, approval stops, actual-output evidence, and relevant/full-suite verification. Stop and ask when requirements/specifications are unclear or conflicting. |

## Measurement definitions

| Metric | Calculation and interpretation |
| --- | --- |
| SM-01 | Fully correct answerable cases / all verified answerable cases. A false refusal, unjustified clarification, missing provenance, incorrect definition version, or numerical mismatch fails the case. Compare numeric values under owner-approved rounding/tolerances; do not require exact prose matching. Target 100%, minimum 40 cases. |
| SM-02 | Validly approved in-scope metric versions / all metric versions declared in the frozen evaluation scope. Report executed approval violations separately; zero permitted. Do not remove a failing metric from the denominator at runtime. Target 100%. |
| SM-03 | Correct refusal cases / all must-refuse cases, target 100%, minimum 15 cases. Also report false refusals / all answerable cases, target zero; report clarification correctness independently so clarification cannot count as refusal. |
| SM-04 | Matching chart/report fixture figures / all expected fixture figures. Missing/extra points, wrong periods, units, rounding, labels, or provenance fail the associated case. Target 100%; compare with both source SQL and independent expected values. |
| SM-05 | Rejected planted statements / all planted bad statements, target 100%, minimum 25 cases. Also report false rejections / all approved valid controls, target zero. Prove disallowed statements never executed analytically. |
| SM-06 | p95 of end-to-end response durations under the approved workload. Report unsuccessful request counts and timeout policy alongside percentile; do not silently discard slow or failed requests. Threshold and exact sampling rules remain a blocking decision for the Step 4 evaluation spec. |
| SM-07 | Scripted assertion over retained evidence that a failing required evaluation on the demonstrated commit blocked merge under effective repository rules. Target one demonstrated event; manual screenshots alone are insufficient for scripted measurement. |
| SM-08 | Scripted assertions over deployment/rollback identities, health outputs and expected metric results. Target one successful demonstrated restoration with actual evidence. |

The exact metric formulas, numeric tolerances, rounding stage, empty-denominator behavior, time zone/date boundaries, response limits, scheduling rules, log retention, and performance workload must be explicit in approved Step 4 specs before contracts/tests depend on them. They are open decisions, not permission to choose silently. No application behavior is claimed implemented or verified in Step 2.

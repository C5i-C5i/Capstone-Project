# Problem statement

Status: Draft for panel approval; Step 1 only.  
Date: 2026-11-06  
Proposed use case: Survey Metric Assistant embedded in a survey-analytics web app.

## Problem and intended users

Business users need to ask questions about survey results without writing SQL. A plausible failure is that chat answers and recurring reports use different denominators, filters, time boundaries, or definitions of a completed response. A fluent answer can therefore be misleading even when its SQL is syntactically valid. This is a problem hypothesis for the panel to validate, not a finding from user interviews or production data.

The proposed users are survey analysts and business stakeholders. A designated data owner approves metric meaning; an engineer maintains the application and evaluation evidence. The panel approves the use case and scope. Panel approval does not constitute approval of individual metric definitions.

## Desired outcome

Users receive answers grounded exclusively in data-owner-approved, versioned metric definitions and synthetic survey data. Every numerical result includes its definition, applied filters and time period, and the parameterized SQL and bound values that produced it. Unsupported requests receive an explicit refusal or a clarification request when an approved interpretation is possible.

The model proposes a metric and permitted parameters. Code resolves approval, builds SQL, validates it before execution, runs it through a read-only connection, and renders numerical results. The model never supplies answer numbers. Chat, trend views, charts, and automated reports reuse the same definitions and calculation path.

"Why did it move?" requests receive an approved descriptive breakdown identifying which periods or segments changed, with definitions and source queries for every number. The assistant must never infer causes from those changes. If the requested breakdown lacks approved definitions or supporting data, it declines that breakdown; if the comparison is ambiguous, it requests clarification.

## Scope and constraints

- Synthetic data only, generated reproducibly from a seed in a realistic SQLite schema. Each main table must have at least 500 rows; main versus lookup tables will be specified later. The database and UI must label the data as synthetic. No real data, including real survey comments or identifiers, enters fixtures, prompts, logs, screenshots, or demonstrations.
- Candidate capabilities include approved survey counts, completion rates, satisfaction summaries, permitted breakdowns, descriptive time trends, and automated reports. These are proposals, not approved definitions.
- Only approved metric definitions can answer a question. A changed definition needs fresh data-owner approval before use.
- The database connection is read-only and SQL is validated before execution. Both semantic authorization and execution restrictions are needed; a valid SELECT alone does not authorize a metric.
- Allowed tools: Python, SQLite, VS Code, Codex, Docker, GitHub Actions, and GPT API. The API key comes only from an environment variable and must never be committed. Additional frameworks, libraries, services, or tools require the user's approval; every new dependency must be explained.
- RAG is conditional on a demonstrated need for documentation retrieval. A small structured metric catalog is the initial proposal.
- No unrestricted SQL generation, real-data ingestion, database edits through chat, causal claims, unsupported forecasting, production multi-tenant rollout, or external report delivery is proposed.

## How success will be measured

All results below must eventually be produced by scripts and retained as evidence. Nothing has been measured yet. Targets are proposed for later requirements approval, not current commitments.

| Measure | Proposed measurement | Proposed target |
| --- | --- | --- |
| Answer exactness | Correct full answers / all verified answerable questions; compare independently computed expected values, units, filters, and definition versions; refusals count as failures here | 100% on at least 40 questions |
| Approved definition coverage | In-scope metric definitions with recorded data-owner approval / all in-scope metric definitions | 100% |
| Refusal correctness | Correct refusals / all designated unanswerable or prohibited questions; also report false refusals on the answerable set | 100% on at least 15 refusal questions; zero false refusals on verified answerable questions |
| Chart and report accuracy | Matching values / all checked chart points and report figures against source SQL for identical definition version, filters, and data snapshot | 100% |
| SQL validation catch rate | Rejected planted bad statements / all planted bad statements; separately record rejection of approved valid SQL | 100% on at least 25 bad statements; zero rejection of approved valid cases |
| p95 response time | End-to-end request latency including model call, validation, execution, and rendering; report environment, sample count, concurrency, cold/warm state, errors and timeouts | Threshold pending workload and panel agreement; no invented baseline |
| Blocked merge | Intentionally failing evaluation produces a required failing check and an actual blocked merge; retain run and repository-rule evidence | One demonstrated blocked merge |

Numeric tolerances, rounding, empty-set handling, latency workload, and exact counting rules must be fixed before implementation and evaluation. Rollback is an additional required delivery demonstration: deploy a known version, change it, restore the prior version, and verify health and representative metric behavior.

The verified set must cover supported descriptive movement questions as answerable cases, including period and segment comparisons. Required refusals must cover unsupported causal claims and breakdowns without approved definitions or data; a supported "why" question must not be refused merely because of its wording.

## Delivery rules

Change only files named by the current step. Stop for user approval at the end of every step, with panel approval required before Step 2. Write specifications and contracts before failing tests, and failing tests before code. Run relevant tests and the full available suite before reporting completion, show real output, and explain what each check proves. An absent suite is reported as absent, never as passing. If a specification is unclear or conflicts with another specification, stop and ask before proceeding with dependent work.

## Assumptions and unresolved decisions

The host survey app is not supplied. The proposed deliverable is a minimal local web shell demonstrating an embedded chat/report panel, subject to panel confirmation. No stakeholder interviews, baseline timings, existing reports, data-owner approvals, GitHub settings, or deployment access have been supplied.

The panel should confirm the problem and intended audience, choose the initial metric families and allowed dimensions, identify the data-owner role, confirm that synthetic-only evaluation is acceptable, and agree on boundaries for automated reports and descriptive trends. Detailed requirements, schema, contracts, tests, and implementation follow only after the respective approval gates.

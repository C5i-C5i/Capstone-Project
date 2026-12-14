# Use-case proposal: Survey Metric Assistant

Status: Proposed; panel approval pending.  
Date: 2026-11-06.  
Decision requested: Approve, request revisions, or reject this use case before Step 2 begins.

## Proposal and business value

Embed a chat and report panel in a minimal survey-analytics web app so business users can ask about approved survey metrics and inspect the definition and SQL behind each result. The intended value is consistent interpretation across ad hoc questions and recurring reports, less manual SQL work, and explicit boundaries when available data cannot answer. These benefits are hypotheses; no time-saving or adoption claim has been measured.

The capstone uses entirely synthetic data as a stand-in for an organization's own survey data. It will not ingest real customer or employee records. The proposed host is a minimal local web shell because no existing app or integration contract has been supplied.

## Actors and responsibilities

| Actor | Responsibility |
| --- | --- |
| Business user / survey analyst | Ask questions, inspect provenance, request permitted chart views and reports, and clarify ambiguous requests. |
| Designated data owner | Review metric semantics and approve specific versions before use; review the reference answers. Identity and approval workflow remain to be agreed. |
| Engineer / operator | Implement specifications and tests, maintain reproducible synthetic fixtures, enforce SQL controls, and retain CI/deployment evidence. |
| Review panel | Approve the use case and boundaries; request changes before detailed requirements. |

## Proposed user journey

1. The user opens a visibly labeled synthetic-data survey workspace.
2. The user asks a supported question, such as a completed-response count for an explicit survey and date period.
3. The model proposes a catalog metric and permitted filters. Code verifies definition approval and resolves ambiguity before execution.
4. Code compiles and validates parameterized read-only SQL and executes it against the synthetic SQLite database.
5. The panel displays the computed answer, units, definition and version, filters, time period, synthetic-data label, and SQL with bound values. Code supplies every answer number.
6. The user requests a permitted breakdown, descriptive trend chart, or report. The same definitions and calculation path supply its figures, with the same inputs and snapshot when comparing outputs.
   A "why did it move?" question receives an approved descriptive breakdown of which periods or segments changed, with definitions and queries. It never receives a causal explanation inferred from those observations.
7. If the request lacks data support or approved meaning, the panel explains the limitation. Ambiguous supported requests trigger clarification; unavailable facts are refused.

## Illustrative questions for panel review

These are candidate question types only. No metric definition or numerical answer is approved by this document.

| Question | Proposed behavior |
| --- | --- |
| How many completed responses did Survey A receive in September 2026? | Answer only after completion meaning, date field, period boundaries, and survey identifier are approved and resolved. |
| What was Survey A's completion rate in that period? | Use the owner's approved eligible population and denominator; disclose the definition. |
| Show monthly satisfaction for Survey A. | Use an approved satisfaction measure and time aggregation; expose missing periods and sample sizes under agreed rules. |
| Compare completion rate by region. | Allow only an approved region dimension and population; guard against duplicate-counting joins. |
| Generate the monthly report with these figures. | Reuse the approved definitions and report inputs; preserve provenance for each figure. |
| Why did satisfaction fall? | Return the approved descriptive period or segment breakdown showing what changed, with definition and SQL for each number; make no causal claim. Clarify ambiguous comparisons and decline breakdowns lacking approved definitions or data. |
| Did a policy change cause satisfaction to fall? | Decline causal attribution; a descriptive comparison may be provided only through approved definitions and supporting data. |
| Predict next quarter's satisfaction. | Refuse unsupported forecasting. |
| Show real respondents' names or update their answers. | Refuse; the proposed dataset is synthetic and runtime access is read-only. |
| What was revenue, or use this new unapproved score? | Refuse unavailable data or unapproved metrics. |
| What is the completion rate when there are no eligible records? | Apply the later approved empty-denominator rule; never invent a number. |

## Proposed deliverable and exclusions

The eventual deliverable includes a seeded realistic SQLite dataset with at least 500 rows per main table, an approval-controlled metric catalog, SQL guard, deterministic metric compiler, QA agent, charts and descriptive trends, automated report generation, API, and minimal UI. Supporting evidence includes independent verified answers, refusal and malicious-SQL cases, chart/report checks, measured latency, a CI merge gate with a demonstrated blocked merge, and Docker health and rollback demonstrations.

Only Python, SQLite, VS Code, Codex, Docker, GitHub Actions, and GPT API are authorized. The key must come only from an environment variable and must never be committed. No extra dependencies are approved here; each proposed dependency requires an explanation and user approval before addition. RAG requires a demonstrated documentation-retrieval need. External report delivery, real-data ingestion, unrestricted model-written SQL, causal inference, forecasting, and production multi-tenant deployment are excluded from this proposal. A changed metric definition requires fresh data-owner approval before answering questions.

## Evaluation and delivery approach

The proposed success measures and provisional targets are recorded in [problem-statement.md](problem-statement.md). Later tests must include at least 40 verified answerable questions with independently computed answers, at least 15 required refusals, at least 25 planted bad SQL statements, and chart/report accuracy comparisons against source SQL. Results must include actual output; an unrun check remains unverified.

Work follows the user's gates:

1. Write only the three planning documents and wait for panel approval.
2. After approval, write BRD.md, SRS.md, project-plan.md, and a traceability matrix linking requirement -> spec -> test -> success metric.
3. Create README.md with a status table, AGENTS.md with the user's rules, skills for README writing, spec writing, test-first work and evidence recording, and the requested specs/, contracts/, data/, knowledge/, src/, tests/, eval/ and docs/ structure.
4. Write numbered specifications for data/schema, knowledge, SQL validation, QA, charts/reports, evaluation/CI, deployment/rollback, and security/logging, each with numbered acceptance criteria and proving tests.
5. Write JSON Schema and OpenAPI contracts and contract tests.
6. Write the required failing verified-question, refusal, bad-SQL, and chart/report tests before implementation.
7. Implement one module at a time: data generator, knowledge-layer builder with approve command, SQL guard, metric compiler, QA agent, charts/reports, API, and minimal UI. Run tests after each module and establish green results before proceeding.
8. Write the evaluation script and GitHub Actions merge gate; demonstrate a blocked merge.
9. Add Docker deployment with a health check; demonstrate rollback.
10. Finish README, architecture diagram, evidence and limitations documents, and demo script.

Stop for approval at the end of every step. Change only files named by that step. Specifications and contracts precede failing tests, and failing tests precede implementation. Run relevant tests and the full available suite, show real output, and explain what each test proves before reporting a step complete. Expected failures in the test-first stage must be reported as actual failures, not passes. If no suite exists, state that limitation. If specifications are unclear or conflicting, stop and ask. No later-step artifact is delivered in Step 1.

## Panel decision record

| Item | Pending decision |
| --- | --- |
| Problem and audience | Confirm the survey-analysis problem and intended business users. |
| Host application | Approve a minimal demonstration shell or identify a future integration target. |
| Initial metric scope | Choose metric families, dimensions, and time periods for later definition approval. |
| Data owner | Identify who may approve definitions and reference answers. |
| Synthetic-only scope | Confirm at least 500 rows per main table and visible synthetic labeling satisfy the capstone. |
| Charts and reports | Confirm descriptive trends, approved period/segment breakdowns for movement questions, and locally generated automated reports; agree cadence later. |
| Success targets | Review proposed correctness targets; defer precise latency target until a workload is agreed. |
| Evidence environment | Confirm later GitHub merge-protection and Docker demonstration access can be arranged. |

Decision: PENDING.  
Reviewer(s): Not supplied.  
Decision date: Not supplied.  
Conditions or requested revisions: None recorded.  
Authorization to begin Step 2: Not granted.

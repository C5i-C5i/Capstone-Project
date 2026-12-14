# Business requirements: Survey Metric Assistant

Status: Step 2 draft; awaiting user approval.  
Date: 2026-11-06.  
Authority: The user stated "panel approved" in this conversation, authorizing Step 2 for the Survey Metric Assistant. No panel member identities, signed minutes, metric approvals, or numerical performance target were supplied.

> Historical planning snapshot. The implementation and dated evidence evolved after this draft; do not treat its original “no measurements have run” text as current status. See [capstone readiness and gap review](../capstone-readiness.md) for the latest evidence present in the supplied project snapshot and its open acceptance gaps.

## Context and approval boundary

The approved use case is a chat and report panel in a survey-analytics web app. Business users ask about their data through owner-approved metric definitions; this capstone demonstrates that workflow exclusively with synthetic data. The business problem is inconsistent interpretation between chat, charts, and reports, and insufficient visibility into how numbers were calculated. Benefits remain hypotheses until demonstrated; no user study or productivity baseline exists.

The Step 1 documents are historical proposal snapshots and retain their original pending wording because Step 2 permits changes only to its four deliverables. This approval record supersedes their pending use-case status, but does not approve individual metrics or implementation. The minimal local survey-app shell remains the proposed integration boundary; no existing application was supplied.

## Stakeholders

| Role | Responsibility |
| --- | --- |
| Business user / analyst | Ask questions, clarify scope, and inspect definitions, queries, and report figures. |
| Data owner | Approve exact metric versions and independently reviewed reference answers; identity remains to be designated. |
| Engineer / operator | Build only after approved specifications and failing tests; record actual test, CI, deployment, and rollback evidence. |
| User / panel | Approve each delivery step and resolve scope or specification ambiguities. Panel approval of the use case is recorded above. |

## Business requirements

| ID | Required business outcome |
| --- | --- |
| BR-01 | Demonstrate realistic survey analysis using reproducible synthetic SQLite data only, at least 500 rows per main table, with synthetic labels in database, UI, and generated artifacts. |
| BR-02 | Answer exclusively through data-owner-approved metric versions. Definition changes require fresh approval; approval history must be inspectable. |
| BR-03 | Return every analytical number with its definition and reproducible query evidence, including parameters and applicable data snapshot. |
| BR-04 | Keep the model limited to proposing metric choices and parameters. Code alone constructs, validates, executes, and renders numerical results using a read-only database connection. |
| BR-05 | Decline unsupported facts, unapproved meanings, writes, forecasting, and causal attribution; ask for clarification when an approved interpretation needs missing scope. |
| BR-06 | Answer supported "why did it move?" questions with approved descriptive period or segment comparisons; never turn observed changes into causal claims. |
| BR-07 | Use the same definitions and computation path for chat, charts, trends, and automated reports so identical inputs and snapshots yield identical figures. |
| BR-08 | Establish an independent verified question set and scripts measuring correctness, approval coverage, refusals, SQL defenses, and latency; enforce evaluation as a merge gate and demonstrate a blocked merge. |
| BR-09 | Deliver reproducible Docker deployment with a useful health check and demonstrate restoring a prior version with healthy, correct metric behavior. |
| BR-10 | Protect secrets and execution boundaries, use only authorized tools, and preserve reviewable evidence while following specification-first delivery and approval gates. |

## Scope

Candidate metric families are completed-response counts, completion rates, and satisfaction summaries, with permitted period and segment breakdowns. They are not approved formulas. The owner must approve definitions, populations, exclusions, grain, denominator, dimensions, date interpretation, and empty-data rules before they can answer questions.

Deliver a minimal local web shell, chat/report panel, API, seeded generator, approval-controlled catalog, SQL guard, compiler, QA agent, charts/trends, automated local reports, evaluation, CI controls, Docker deployment, rollback evidence, and final demo documentation. Local report cadence and execution mechanism must be settled in Step 4 before report contracts or tests are finalized. External email or messaging delivery is excluded.

Real-data ingestion, real respondent identities or comments, unrestricted model-written SQL, edits through the assistant, causal inference, unsupported forecasting, and production multi-tenant rollout are excluded. RAG is excluded unless documentation retrieval is demonstrated to be necessary and its implementation stays within approved tools or receives approval for additions.

## Success measures

These targets are submitted for Step 2 approval. No measurements have run. SRS defines the measurement rules; detailed workloads and metric semantics must be approved before tests or code depend on them.

| ID | Measure and target |
| --- | --- |
| SM-01 | Answer exactness: 100% on at least 40 independently verified answerable questions, including period and segment movement questions. |
| SM-02 | Definition approval coverage: 100% of declared in-scope metric versions have valid owner approval; no unapproved version executes. |
| SM-03 | Refusal correctness: 100% on at least 15 must-refuse questions; zero false refusals on the verified answerable set. Clarifications reported separately. |
| SM-04 | Chart and report accuracy: 100% of checked figures match source SQL for the same definition versions, filters, and snapshot. |
| SM-05 | SQL validation catch rate: 100% on at least 25 planted bad statements; zero rejection of approved valid control queries. |
| SM-06 | p95 response time: measured end to end by script; numerical acceptance budget and workload are pending explicit agreement before Step 4 evaluation specification approval. |
| SM-07 | Blocked merge: at least one failing evaluation demonstrably prevents a merge under effective repository rules. |
| SM-08 | Delivery evidence: one Docker deployment and demonstrated rollback restoring health and representative metric correctness. This supplements the seven requested metrics. |

## Dependencies and acceptance

Only Python, SQLite, VS Code, Codex, Docker, GitHub Actions, and GPT API are authorized. No third-party package, framework, hosting service, vector store, scheduler, or UI/chart library is approved by these documents. Every proposed new dependency needs explanation and user approval before addition. The GPT API key comes only from an environment variable and is never committed or printed.

Data-owner identity and metric semantics, report schedule, latency budget/workload, GitHub repository permissions and required-check availability, and Docker availability are open dependencies tracked in the project plan. No external access has been verified. An unresolved decision must stop the dependent specification or implementation and be put to the user; it must not be silently defaulted.

Step 2 acceptance is review of this BRD, [SRS](SRS.md), [project plan](project-plan.md), and [traceability matrix](traceability-matrix.md), with real document-check output and an explicit account of test availability. It authorizes no Step 3 work until the user approves that next gate.

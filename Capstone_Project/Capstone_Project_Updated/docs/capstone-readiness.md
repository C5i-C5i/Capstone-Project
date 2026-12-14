# Capstone delivery readiness and gap review

**Reviewed:** 14 December 2026  
**Scope:** Static inspection of the supplied `Capstone Project(3)` snapshot and its retained records. This review did not run the application, tests, live API calls, scans, CI, Docker, or deployment. The recorded evidence below keeps its original dates and scope.

## Project fit

| Brief field | Project mapping |
|---|---|
| Catalogue brief | Project 34 — AI-Powered Data Agent |
| Industry / practice | Technology / Generative AI & Agentic AI (as identified in the project materials) |
| Business problem | Survey analysts need consistent, explainable answers across metrics, charts and reports, with the approved definition and source query visible. |
| Demonstration data | Seeded synthetic survey data and fictional policy documents only. No customer, C5i, client, PII or PHI data belongs in the demo. |
| Implemented OpenAI capability | OpenAI Responses API. The project does not claim the Agents SDK, MCP, Apps SDK or Realtime API. |
| Main system boundary | Python local web application, finite approved metric catalog, guarded read-only SQLite, shared result bundle for answers/charts/reports. A document-Q&A prototype is a separate optional mode. |

## Rubric readiness

| Criterion | Weight | Evidence in this snapshot | Remaining work before claiming complete |
|---|---:|---|---|
| Functionality | 25% | Local app, synthetic snapshot, analytics, charts/reports, health and demo scripts exist. The dated deterministic evaluation recorded 40/40 exact answers, 140/140 chart/report figures, 35/35 SQL attacks denied and 5/5 positive controls. | The later recorded full regression run is **342 tests, 8 failures, 1 error** (`docs/evidence/current-full-suite.txt`). Fix and rerun the full suite. Demonstrate a clean clone from setup to live demo; this folder has no Git metadata or remote. |
| Engineering and delivery discipline | 20% | `AGENTS.md`, four reusable project skills, BRD/SRS, architecture, decision log, task plan, numbered specs, contracts, tests, GitHub Actions workflow and Docker configuration are present. | Add a dated Codex change/review record and Codex Security findings/triage. Run the documented clean-clone procedure. Confirm the CI workflow is effective and required by repository rules. |
| Evaluation and evidence | 20% | Frozen deterministic checks and one five-case live smoke run are recorded; evaluation runner has deterministic, merge and delivery profiles. | No baseline measurement is recorded. Define the baseline and evaluation set in the brief's terms, measure it, and publish the report. Run the full live workload only with an approved project-scoped key. Record cost and latency. The latest recorded full suite is red. |
| Relevance to C5i | 10% | The use case is mapped to Technology and Generative AI & Agentic AI; it is an analyst workflow with a clear data-governance and explainability problem. | Quantify the status-quo pain using a defensible baseline and tie it to a specific C5i service workflow. Do not claim productivity gains without a measured comparison. |
| Subject matter understanding | 15% | The code separates model proposal from metric authority, calculation, SQL execution and presentation. The architecture and limitations explain that boundary. | Rehearse why Responses API is sufficient for this finite workflow; explain alternatives and explicitly state that Agents SDK, MCP, Apps SDK and Realtime are not used. Prepare each member to defend one system area and the whole design. |
| Presentation quality | 10% | A six-slide, 15-minute deck is being prepared with speaker timing and an architecture view. | Populate actual names and ownership, rehearse the demo, prepare the five-minute Q&A, and keep a recorded demo fallback. |

## Readiness evidence and boundaries

### Evaluation

- `docs/evidence/judge-evaluation/summary.json` records a deterministic run dated by its companion evidence as November 11, 2026: 325 tests passed; 40/40 exact answers; 18/18 scripted refusals; 5/5 clarifications; 35/35 planted SQL attacks rejected; 5/5 positive controls; and 140/140 checked chart/report figures. The evaluator explicitly did not run the live p95 workload or demonstrate a blocked merge.
- `docs/evidence/judge-readiness.md` records five live GPT smoke cases: three supported answers, one causal refusal and one clarification. Five requests do not establish the required 100-request accuracy or p95 benchmark.
- `docs/evidence/current-full-suite.txt` records a later full suite with 342 tests, 8 failures and 1 error. This is the latest full-suite result retained in the supplied snapshot and must be shown as a current open defect until a newer run supersedes it.
- `eval/artifacts/delivery/summary.json` records `accepted: false`: the live workload and actual blocked-merge evidence were unavailable. The deterministic profile must not be presented as delivery acceptance.
- **Baseline gap:** No quantified manual/analyst baseline, time-to-answer baseline, or comparable non-AI process result is present. The team must choose and define a baseline, measure the same held-out tasks with the same scoring rules, then compare against the system. Do not invent time savings or business value.

### Security and privacy

- The original uploaded ZIP included `src/survey_agent/.env`, which contains an API credential. That file has been excluded from this clean working copy. Treat the included credential as exposed: revoke it at its issuer and issue a new project-scoped key before any live run. The previous README statement about an earlier rotation does not clear this newly observed exposure.
- No current automated secret/dependency/security scan report or Codex Security triage is present in the supplied evidence. Run the approved scanners, retain sanitized output and disposition each finding before submission.
- SQL-defense checks are recorded, and the RAG spec/test suite includes document-injection cases. The supplied current full suite is red, and no current end-to-end security scan or full prompt/document injection assessment is evidenced. Report exact test status; do not claim immunity to injection.
- CI workflow uses an environment secret and model variable, but no evidence proves effective repository environment protection, required branch rules, bypass controls, or a real blocked merge. A local red run is not a blocked-merge demonstration.
- Local `.env` is described as a development fallback in existing documentation; the capstone brief expects secrets in a manager. Use GitHub/environment secret storage for CI and an approved OS or managed secret store for live demonstration. Keep keys out of Codex prompts, transcripts, traces, output, logs and context.
- Codex sandbox and approval settings are not captured in a reviewable evidence record. Record the actual settings used by the team; do not infer them from defaults.

### Deployment and operation

- `docs/evidence/rollback.json` is a real A → B → A rollback record from November 6, 2026. It is historical and does not prove this source snapshot was deployed.
- `docs/evidence/judge-readiness.md` says Docker Desktop could not start during the November 11 revision. No newer current-source non-production deployment or health-check evidence was found in this review.
- The repository has deployment and health-check scripts, but no complete operator runbook, current deployment target evidence, rollback rehearsal for this snapshot, or cost/usage telemetry report was identified.
- Before presenting this criterion as done, deploy the exact reviewed commit to a non-production target, exercise health checks, demonstrate rollback, record cost/usage, and provide a runbook. If these cannot be completed, label the criterion as outstanding.

## Completion plan

| Order | Action | Suggested owner | Exit evidence |
|---:|---|---|---|
| 1 | Revoke the exposed source-archive credential; issue a scoped replacement through the approved secret manager; confirm it is absent from the clean package. | Security / release owner | Redacted revocation and secret-handling record; no credential values. |
| 2 | Fix the nine failures in the latest recorded full suite without changing independent expected answers to match implementation. | Application owner | New full-suite output with command, commit identity, count and exit status. |
| 3 | Run source, dependency and secret scans; test model/user and document injection boundaries; triage findings. | Security owner | Dated scan outputs, injection cases/results and accepted-risk rationale. |
| 4 | Define the evaluation set, baseline, success measures and p95 workload; run deterministic and live tracks separately. | Evaluation owner | Evaluation report, frozen set, baseline protocol/results, accuracy, latency and cost. |
| 5 | Configure repository/environment protections and demonstrate the required CI gate blocking a failing merge. | Repository owner | Workflow run, effective rules and blocked-merge record. |
| 6 | Deploy the reviewed revision to non-production; check health; rehearse rollback; record cost/usage and operating steps. | Release owner | Deployment, health, rollback, telemetry and runbook evidence. |
| 7 | Rehearse a clean-clone demo and a recorded fallback; assign slide sections so every member presents and can defend the architecture. | Demo lead / all members | Rehearsal checklist, recording and speaker assignments. |

## Approved claims for the presentation

Use these precise statements unless newer evidence is added:

- “A dated deterministic run passed its fixed synthetic checks; a later recorded full regression run had 8 failures and 1 error.”
- “Five live model smoke cases passed; the 100-request live benchmark and p95 result remain outstanding.”
- “Historical rollback was demonstrated in November; a deployment of the exact current snapshot has not been evidenced.”
- “The project uses the OpenAI Responses API for the model proposal step. Other listed OpenAI platform components are not implemented.”
- “The project uses synthetic data. Its measured business impact against a defined baseline has not yet been established.”

Do not use “100% tested”, “production ready”, “fully secure”, “zero issues”, “all injections prevented”, or measured productivity claims for this snapshot.

# Decision record

Trace: project-plan.md inline decision table; subsequent specifications and this user's three-phase request. Acceptance: preserve unresolved historical fields, identify authority and date, never replace immutable metric approval. Proof: project-plan.md, ../../specs/security-and-logging.md, ../../specs/dashboard-ui.md.

Original D-01–D-08 are dependencies/questions rather than a completed approval log. Source date is 2026-11-06; it is not an inferred resolution date.

| ID | Question | Resolution / source | Resolver | Resolution date |
| --- | --- | --- | --- | --- |
| D-01 | Who owns data/metric approval? | Catalog records and reference approval are authoritative; panel approval alone is insufficient | Exact owner in knowledge approval events | See events; not inferred |
| D-02 | Which schema and metric semantics? | Defined in data-and-schema.md and knowledge-layer.md; immutable approved versions remain authoritative | Historical approval not reconstructed | Not recorded here |
| D-03 | Which report cadence and execution? | See charts-and-reports.md; no new scheduler selected | Historical approval not reconstructed | Not recorded here |
| D-04 | Which latency workload and budget? | evaluation-and-ci.md records owner-approved p95 <=15s over 100 sequential live questions, 30s deadline | Owner as recorded by spec | Not recorded here |
| D-05 | Which SQL, logging and deployment limits? | sql-validation.md, security-and-logging.md and deploy-and-rollback.md retain the exact rules | Historical approval not reconstructed | Not recorded here |
| D-06 | Can repository access demonstrate blocked merge? | Remains undemonstrated in local-model.md | Operator must resolve | Open |
| D-07 | Is Docker available and which immutable releases? | Historical rollback.json exists; new changes require fresh evidence | Operator for next demonstration | Open for current changes |
| D-08 | How are future-module red tests handled? | AGENTS.md records Step 2 acceptance: module tests green, all future failures visible, all green at Step 7 exit | User, per AGENTS.md | Not recorded here |
| D-09 | Is INITIAL_SDD.md needed? | Skip duplicate document; intent lives in BRD.md, SRS.md, project-plan.md and use-case-proposal.md | User's three-phase request | 2026-11-20 |
| D-10 | What is the new credential for? | User clarified local agent. Protect HTTP chat routes /ask and /v1/chat with LOCAL_AGENT_API_KEY; fixed Basic username agent, key as password. Internal computation functions remain callable by trusted code. Browser-native challenge avoids embedding keys in HTML | User selected local agent; engineer selected transport | 2026-11-20 |
| D-11 | Which visual system and modes? | Consistent light mode, navy/blue/teal palette, fixed type/spacing, accessible text pairs; dark mode is future scope | Engineer under authorized UI pass; user review pending | 2026-11-20 |
| D-12 | Does retrieval need evaluation? | No retrieval component identified; catalog selection is structured approval lookup | Engineer, source inspection | 2026-11-20 |
| D-13 | Can existing development cases be called held-out? | No. Preserve existing expectations; mark held-out evaluation unavailable until a separately frozen set and runner exist | Engineer, evidence integrity | 2026-11-20 |
| D-14 | May a cache benchmark be invented? | No. Cache design and measurement deferred | User's three-phase request | 2026-11-20 |
| D-15 | Should existing regression oracles be changed to obtain green output? | No. Preserve baseline failures and exact numerical expectations; retain actual failing evidence for separate resolution | Engineer under test-first repository rules | 2026-11-20 |


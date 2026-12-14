# AI-Powered Data Agent — synthetic survey analytics prototype

**Ask a business question. See the answer, its approved meaning, and the exact query behind it.** This capstone helps a fictional survey team understand completion and satisfaction using synthetic data. The model interprets a question; code decides approval, constructs/validates read-only SQL, executes SQLite, and renders every result. Charts, printable answers and reports use the same result data.

The existing Python/SQLite application and seeded database were improved rather than rebuilt. The survey mode uses the standard library. The separate document RAG mode adds Streamlit, Chroma and pypdf.

This is Project 34 — **AI-Powered Data Agent** (Technology / Generative AI & Agentic AI). The survey assistant uses the OpenAI **Responses API**; Agents SDK, MCP, Apps SDK and Realtime API are not implemented. The separate document-Q&A prototype is optional and is not part of the survey metric execution path. See [solution architecture](docs/architecture.md) and the [capstone readiness and gap review](docs/capstone-readiness.md) before presenting. That review records what is implemented, what evidence is historical, and what remains open against the capstone rubric.


## Naive RAG v1: synthetic policy documents

Separate local mode: **documents -> approximately 800 lexical tokens / 150 overlap -> OpenAI embeddings -> persisted Chroma -> raw-question vector top four -> configurable GPT Responses with citations**. Both modes use black text on light surfaces.

Use Python 3.13 for the tested RAG environment. From the repository root:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-naive.txt
.\.venv\Scripts\python.exe naive.py seed
.\.venv\Scripts\python.exe naive.py ingest
.\.venv\Scripts\python.exe naive.py ask "What does the fictional admission checklist require?"
python start.py --rag
```

Configure a private `.env` using `.env.example`: `OPENAI_API_KEY`, explicit `OPENAI_MODEL` (or `NAIVE_RAG_MODEL`), `NAIVE_EMBEDDING_MODEL`, and a random `LOCAL_AGENT_API_KEY` of 32-128 letters, digits, underscores or hyphens. Never commit secrets. Streamlit binds to http://127.0.0.1:8501 and requires that local agent key. `start.py` keeps survey mode as default; `--rag` selects the workspace virtual environment. Direct UI command: `.\.venv\Scripts\python.exe -m streamlit run streamlit_app.py`.

Only synthetic Markdown, TXT, Word **.docx**, and text PDFs belong in `data/knowledge_base/`. Empty-corpus seeding creates nine labelled policies including two superseded versions. Legacy `.doc`, scanned PDFs and OCR are unsupported. Exact file hashes must match the synthetic review manifest before extraction/embedding. For additional operator-authored synthetic files, inspect every file, then explicitly attest:

```powershell
.\.venv\Scripts\python.exe naive.py review --reviewer demo-author --confirm-synthetic
.\.venv\Scripts\python.exe naive.py ingest
```

Attestation is a human responsibility, not automated patient-data detection. Never ingest real patient information or put it into chat. Changed or unreviewed files fail closed. Identical ingestion reuses the complete index without embedding again. Provider failures never substitute fake embeddings or answers.

Chat retains twenty session-local turns for display, with citations, retrieved text, cosine scores, latency and Clear history. Each question is embedded exactly once without conversational rewriting. There is no BM25, metadata filter, reranker, decomposition, retrieval quality gate, correction loop or web retrieval. Similarity is not a relevance probability; citation identity is not factual entailment. The finite emergency and patient-specific safety boundary is not clinical triage.

```powershell
.\.venv\Scripts\python.exe -B -m unittest discover -s tests -p "test_naive_rag*.py"
.\.venv\Scripts\python.exe -B -m unittest discover -s tests
.\.venv\Scripts\python.exe eval/naive_rag.py
```

Tests use explicit synthetic adapters plus real local Chroma/Streamlit. Live evaluation uses frozen cases and a separate injected-document index, makes provider calls and exits nonzero if any case fails. Adapter passes are not live model evidence. See [architecture](docs/architecture-naive.md), [limitations](docs/limitations-naive.md), and [verification](docs/evidence/naive-rag/verification.md). Installed versions are recorded in `requirements-naive.lock.txt`. The original survey test failures are reported separately.

## Run and try the demo

Python 3.14 is the tested runtime. From this folder:

```powershell
python -B start.py --port 8000
```

Open **http://127.0.0.1:8000/**. Select survey, month and region, then click the floating **Ask your data** agent icon at the bottom right. The assistant opens in a popup; answers, charts and expandable SQL stay inside it. Close with the X button or Escape. The latest complete month is September 2026, because this snapshot is frozen at October 1. The page labels it as a **synthetic prototype**.

Click **Voice** to dictate on browsers that support speech recognition. A disclosure appears before microphone access; the browser may process audio through its speech service. Allow microphone permission, speak, then review/edit the transcript and click **Ask assistant**. Dictation never sends a question automatically. Unsupported browsers explain the limitation and retain typing. The app stores no audio; use fictional demo questions only. Live transcription depends on browser/OS permissions and speech-service availability.

For a rehearsal with no model credentials or calls:

```powershell
python -B start.py --offline --port 8000
```

Stop an existing server with Ctrl+C before launching another on the same port. Guided examples run approved calculations against SQLite and are explicitly labeled **No model call**. They are not evidence of AI interpretation. The app also shows a clear configuration error if live chat is unavailable.

Select **Survey 1 → September 2026 → All regions**, then try:

1. “What was the completion rate for Survey 1 in September 2026?”
2. “Show satisfaction mean by region for Survey 1 in September 2026.”
3. “Compare completion rate for Survey 1 in September 2026 against August 2026.”
4. “What caused the satisfaction score to change?” — causal attribution must be refused.

Answers lead with result/unit, plain-language approved meaning, UTC date range and filters. Grouped results include a visible chart and exact table. **SQL and calculation details** expands the definitions, approval, parameters, snapshot and executed SQL. **Print / save answer** prints the selected rendered result without running another calculation. Each question is independently scoped; the popup keeps up to ten turns in page memory, not persistent conversational model memory. Without JavaScript the original inline native form remains usable. A nonce-authorized script adds the popup, same-origin submissions, optional dictation and print controls.

See [historical floating agent verification](docs/evidence/floating-bot.md) for earlier regression/browser evidence and the limits of simulated speech tests. The November 20 attempt at the broader browser script timed out; current results are in the UI review below.

See the [five-minute demo script](docs/demo-script.md) and [data/metric guide](docs/data-guide.md).

## Local configuration and secrets

Use only a newly issued, project-scoped key: a key shown in chat/screenshots or found in the supplied source archive is exposed and must be revoked. The uploaded source archive contained `src/survey_agent/.env`; that file was removed from this clean working copy. Revoke its provider credential before any live run, even though an earlier README note records a prior rotation. Never paste a replacement into chat, source, commands or evidence.

[.env.example](.env.example) contains placeholders and `OPENAI_MODEL=gpt-6-luna`. Create an ignored local `.env` from that example and replace placeholders privately. The launcher reads repository-root `.env`, then `src/survey_agent/.env`, copying only `OPENAI_API_KEY`, `OPENAI_MODEL` and `LOCAL_AGENT_API_KEY` into process environment. Existing process values take precedence. The model adapter reads environment variables only. `--offline` does not load local credentials.

`LOCAL_AGENT_API_KEY` is an independent credential for the local agent's HTTP chat routes `/ask` and `/v1/chat`. Choose a random 32–128-character value using letters, digits, underscore or hyphen; the example placeholder is rejected. Authenticate using HTTP Basic username `agent` and this value as the password. Browsers can use the native authentication prompt; API clients send the Authorization header. Never put credentials in URLs, question text or saved commands. Missing/invalid configuration returns 503 before model/database access; missing/invalid client credentials return 401. Dashboard, health and explicit guided examples remain available separately. Internal Python functions are trusted local code, outside this HTTP admission boundary.

Rotate the local credential by replacing its environment/ignored-file value and restarting; previous credentials are rejected. Close browser sessions holding an old Basic credential. Rotate the OpenAI key at its issuer, replace it privately and restart. Both credentials are excluded from logs, response/error bodies, generated HTML, charts, reports and model context. Keep this HTTP demonstration on loopback. See the [credential spec](specs/agent-credentials.md) and [complete secret inventory](specs/security-and-logging.md).

Secret files are excluded by `.gitignore`, the Docker context policy, and the allowlisted archive builder. The archive builder also rejects symlinks/outside-root inputs and key-shaped source content. Actual Git history cannot be audited here because this folder has no Git repository or remote.

## Recorded verification (November 11–20, 2026)

Historical November 20 credential/UI review: local agent authentication was implemented; that review covered a light dashboard palette. This UI was subsequently redesigned so the welcome page uses the purple theme and the analytics workspace keeps its existing background. The redesign has not yet received a new browser review; the November 20 screenshots and UI test results do not validate its appearance. That historical run recorded 13 credential checks and 5 visual-system checks passing, 15/15 dashboard KPI values matching across three scopes, and a full suite with 342 tests, 8 failures and 1 error (exit 1). This revision is not full acceptance or a fresh deployment. See [UI review and prior evidence](docs/evidence/ui-review.md), [backlog](docs/planning/BACKLOG.md), [decisions](docs/planning/DECISIONS.md), [dataset index](docs/datasets.md) and [agent workflow](specs/agent-workflow.md).

The table below remains historical evidence from November 11.

| Check | Actual evidence |
| --- | --- |
| Frozen deterministic answers | 40/40 exact, independent expected values and source SQL |
| Current metric approval | 7/7 approved versions resolve against the owner journal |
| Refusal/clarification orchestration | 18/18 scripted refusals and 5/5 clarifications; distinct from live AI |
| SQL guard | 35/35 planted bad statements rejected before execution; 5/5 positive controls |
| Chart/report parity | 140/140 frozen figures; additional actual-baseline chart/report checks |
| Live GPT-6 Luna smoke | Five cases passed: three supported answers, one refusal, one clarification |
| Demo HTTP flow | Overview, filters, guided answers/comparison/refusal, errors and foreign-origin rejection checked |
| Dataset preservation | SHA-256 unchanged; no foreign-key violations |
| Packaging policy | Synthetic secret sentinels excluded; Git-ignore rules checked in a disposable repository |

This is not full capstone acceptance. The five live cases are not the approved 100-request p95 workload, and the later full suite recorded 8 failures and 1 error. See the [capstone readiness and gap review](docs/capstone-readiness.md) for exact evidence boundaries and required next actions, and [current evidence](docs/evidence/judge-readiness.md) for the original commands, counts, exits and limitations.

Commands used for verification:

```powershell
python -B -m unittest discover -s tests
python -B eval/run.py --profile deterministic --output docs/evidence/judge-evaluation
python -B scripts/verify_judge_demo.py --output docs/evidence/judge-offline
python -B scripts/verify_judge_demo.py --live --output docs/evidence/judge-live
python -B scripts/verify_delivery.py
python -B scripts/package_demo.py
```

The `--live` check makes five paid model requests and requires a rotated key/model configuration. It is an explicit smoke check, not a benchmark. Evaluation profiles remain strict: `merge` requires the full live workload, and `delivery` also requires actual blocked-merge and rollback evidence. Missing mandatory evidence never counts as passing.

## Docker, CI and delivery status

The existing Docker configuration pins an official Python image digest, uses a non-root user/read-only root and serving mounts, and passes model settings only at runtime. A real A → B → A rollback was demonstrated on November 6; [the historical record](docs/evidence/rollback.json) is still verifiable. **The retained November 11 evidence says Docker Desktop could not start, so it does not demonstrate deployment of the later source snapshot.** Use the local launcher for a rehearsal; the current-source non-production deployment remains an acceptance gap.

[The CI workflow](.github/workflows/verified-evaluation.yml) requires the verified evaluation, rejects fork execution before model credentials, and uses no third-party Actions. No Git remote, effective branch protection or real blocked-merge demonstration is available. A local red evaluation is not merge-enforcement evidence.

| Original step | Current status |
| --- | --- |
| 1–4: planning, requirements, structure, numbered specs | Written; historical approvals recorded in conversation |
| 5–6: contracts and frozen independent tests | Implemented; reference approval recorded |
| 7: modules, API, UI | Implemented; current test results linked above |
| 8: evaluator, CI and blocked merge | Evaluator/workflow implemented; full live workload and real merge enforcement outstanding |
| 9: Docker and rollback | November 6 demonstration retained; current engine unavailable |
| 10: documentation/demo/evidence | Updated to match current execution and limitations |

## Repository map

| Location | Purpose |
| --- | --- |
| [start.py](start.py) | Direct VS Code/terminal entry point |
| [src/survey_agent/](src/survey_agent/) | Existing compiler, guard, QA, dashboard, answer UI and reports |
| [data/synthetic.sqlite](data/synthetic.sqlite) | Preserved seed-42 synthetic snapshot |
| [knowledge/](knowledge/) | Immutable definitions, approval journal and reference approval |
| [tests/](tests/) | Independent oracle, frozen cases, contract/security/UI tests |
| [specs/](specs/) / [contracts/](contracts/) | Numbered behavior criteria and API schemas |
| [eval/](eval/) | Evaluation and historical evidence verifiers |
| [scripts/](scripts/) | Demo verification, packaging, generation and deployment tools |
| [docs/data-guide.md](docs/data-guide.md) | Tables, relationships, approved formulas and sample questions |
| [docs/architecture.md](docs/architecture.md) | Trust boundaries and data flow |
| [docs/capstone-readiness.md](docs/capstone-readiness.md) | Rubric mapping, dated evidence, open gaps and completion actions |
| [docs/presentation-run-of-show.md](docs/presentation-run-of-show.md) | Six-slide, 15-minute speaker plan and demo/Q&A checklist |
| [docs/review-log.md](docs/review-log.md) | Dated Codex review scope, findings and verification boundaries |
| [assets/brand/](assets/brand/) | Supplied C5i logo artwork and generated capstone cover image |
| [docs/limitations.md](docs/limitations.md) | Honest acceptance and operational gaps |
| [docs/planning/](docs/planning/) | Preserved approved planning snapshots |

No real data ingestion, unrestricted SQL, forecasting, causal inference, enterprise identity or production multi-tenant claim is made.

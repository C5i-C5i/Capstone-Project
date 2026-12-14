# Naive RAG v1 verification - 2026-12-14

Implemented and checked in the relocated workspace `Desktop/Desktop Files/Capstone Project/Capstone Project`. The original workspace location no longer exists. This folder has no `.git` metadata, so no commit or git diff is claimed.

| Check | Observed result | Evidence |
| --- | --- | --- |
| RAG tests, including closed contracts | 39 passed | [transcript](final-rag-tests.txt) |
| Full suite | 381 tests; 8 failures, 1 error | [transcript](final-full-tests.txt) |
| Real Chroma | Persistence, exact known-vector top-four order, idempotent reuse and client cleanup passed | RAG integration tests in transcript |
| Streamlit AppTest | Authentication boundary, chat, citations/context and clear history passed | RAG integration tests in transcript |
| Actual local Streamlit health | HTTP 200, body `ok`; test process stopped | [health](streamlit-health.json) |
| Edge computed text | Welcome: 23 visible text elements; dashboard shell: 15; all black | [browser proof](black-text-browser.json) |
| Dependencies | No broken requirements | [pip check](final-dependencies.txt) |
| Synthetic seed CLI | Nine labelled policies plus hash manifest created | [CLI](seed-cli.txt) |
| Emergency CLI | Fixed referral, zero context/citations, exit 0 | [CLI](emergency-cli.txt) |
| Live OpenAI ingestion | FAILED: HTTP 401; no substitute embeddings, no complete index published | [safe diagnostic](live-ingestion-diagnostic.json) |
| Live GPT and frozen evaluation | NOT RUN after embedding authentication failure | [status](live-evaluation-status.json) |

The full-suite failures match the recorded pre-change survey baseline: dashboard numbers, dashboard filters, responsive landmarks, HTTP invalid-request handling, answer ordering, comparison selected month, script nonce, question prominence, and grouped-chart ordering (error). No new failures appeared. The approved palette test now expects black text. This does not claim those pre-existing survey issues are fixed.

The 39 RAG tests use explicit test adapters for provider responses/embeddings. Chroma persistence and vector ordering and Streamlit interactions are real local components. These checks do not establish live generation quality or clinical safety. The frozen 16-case live runner includes separate malicious synthetic documents for its injection cases; live recall/pass-rate remain unmeasured. Citation validation checks identity, not entailment.

Private-setting readiness was checked using booleans only: provider settings present, local agent key absent. Configure a valid OpenAI credential and `LOCAL_AGENT_API_KEY` privately, then run ingestion and the documented ask/evaluation commands. No credentials were printed, changed or included in traces.

Use Python 3.13 with installed Streamlit 1.50.0, Chroma 1.5.9 and pypdf 7.1.1. Streamlit 1.67 initially exceeded Windows path limits in bundled templates; the successful bounded dependency selection and frozen installed versions are separate from that historical failed attempt. Earlier staged red/full-suite transcripts intentionally include not-yet-implemented behavior and are not final results.

The final focused visual recheck follows the last contrast adjustment. The full suite was not repeated because that adjustment only removes remaining dark backgrounds; the affected visual tests and browser checks cover it.

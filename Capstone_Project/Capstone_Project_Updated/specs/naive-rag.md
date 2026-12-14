# SP-12: Naive document RAG version 1

Status: approved by the user in this conversation on 2026-11-20, including pypdf and contracts -> failing tests -> implementation in one pass. Clinical/data-owner/production approval is not implied.
Date: 2026-11-20.
Authority: user's current naive RAG request, items 1–13 and black-font request. Existing [SRS](../docs/planning/SRS.md) SR-02, SR-15, SR-23 and SR-24 remain applicable; SR-04–SR-10 remain authoritative for survey analytics. This proposal is not panel, clinical, data-owner or production approval.

## 1. Explicit scope decision for approval

Add a separate synthetic hospital-policy document-Q&A mode to this repository, alongside the survey analytics application. The document mode may generate cited explanatory prose from retrieved fictional policies; it cannot generate survey metric answers, execute SQL, approve definitions or replace the existing deterministic metric path. All clinical material is fictional demonstration content, not guidance for patient care.

The pasted panel-approval template still contains business/platform placeholders. It is not a completed panel decision or authorization for real records. No replacement BRD or fabricated stakeholder approval is created by this extension.

Interpret “OpenAP Response AI” as the OpenAI Responses API. Interpret Word support as .docx; legacy binary .doc is explicitly rejected pending a separately approved converter. Streamlit is a separate loopback process, launched through start.py --rag; the existing default launcher continues serving survey analytics. New UI and existing dashboard/agent text become black on light backgrounds.

Approving this proposal approves those scope choices. It does not silently extend the survey model's metric-only authority to document generation.

## 2. Pipeline and module boundaries

Documents -> load and validate synthetic provenance -> recursively split -> embed chunks -> persist Chroma collection -> embed raw question once -> four vector matches -> GPT Responses generation -> validate citation references -> display answer/evidence.

Proposed package src/naive_rag/ contains configuration.py, loading.py, chunking.py, embeddings.py, indexing.py, retrieval.py, generation.py, citations.py, safety.py, tracing.py, evaluation.py, service.py, cli.py and __init__.py. Root streamlit_app.py is the presentation entry point. Modules expose ordinary Python functions with injected embedding/provider/store adapters for deterministic tests; injected adapters are never described as live GPT/Chroma evidence.

Only the current question enters retrieval. UI history is display history, not query rewriting or implicit conversational resolution. There is one retrieval and at most one generation request. No BM25, lexical fusion, query rewriting, decomposition, query expansion, metadata filter, reranker, CRAG, corrective pass, web search, tool execution or multiple agents.

## 3. Configuration, dependencies and runtime

Reuse survey_agent.local_environment.load for optional ignored local files. Extend its explicit allowlist with nonsecret NAIVE_RAG_MODEL, NAIVE_EMBEDDING_MODEL and NAIVE_RAG_INDEX_DIR. Reuse OPENAI_API_KEY for outbound calls; do not introduce a second provider secret. NAIVE_RAG_MODEL falls back only to explicitly configured OPENAI_MODEL; if neither is set, return a safe configuration error. Proposed embedding default is text-embedding-3-small, configurable before ingestion. Changing the embedding model/dimensions requires a newly built collection, never mixed vector spaces.

Reuse LOCAL_AGENT_API_KEY for local Streamlit admission before any document/question content is sent to a provider. Use a password widget and constant-time comparison; never render the configured secret or put it in a URL. Clear the widget value after authentication. No public server binding or new remote identity provider. Existing HTTP chat authentication remains effective.

Streamlit and Chroma are expressly requested dependencies. Proposed direct bounds in requirements-naive.txt: streamlit>=1.40,<2; chromadb>=1.0,<2; pypdf>=7.1.1,<8. **pypdf is an additional dependency requiring approval:** it extracts text from PDF files. .docx uses built-in zipfile/xml; HTTP uses the existing standard-library transport pattern, without adding the OpenAI SDK, LangChain, a tokenization package, a scheduler, an OCR package or another service. Resolve and retain the tested dependency versions, including transitive dependencies, after successful compatibility checks.

Observed environment: Python 3.15.1; none of these three packages is installed. These bounds are proposed compatibility constraints, not a claim that installation on this runtime succeeds. Test resolution first in a project-local virtual environment. If binary/dependency support is unavailable, report the exact incompatibility and obtain approval before installing another Python runtime or changing the tool set. Do not silently replace Chroma with an in-memory store in the application.

Missing credentials, missing dependencies, invalid model configuration, embedding failures, incompatible persisted metadata and provider failures are explicit safe errors. No silent stub or alternate-model fallback. Ingestion and live evaluation require credentials and may incur API usage; no paid call is made merely to approve this spec.

## 4. Corpus and loading

Source root is data/knowledge_base/. If it contains no supported files, a local corpus-creation command creates nine clearly labelled fictional Markdown policies: admission, discharge, medication handling, storage, billing and insurance, infection control, clinical escalation, plus older versions of admission and medication handling. Medication and storage are separate topics to cover the user's complete list. If supported files already exist, do not overwrite them or silently add a replacement corpus. The policies describe fictional administrative workflows and referral to qualified staff; they contain no patient cases, identifiers, dosing, diagnosis or treatment instructions.

Every generated file starts with SYNTHETIC POLICY — DEMONSTRATION ONLY and records a title, policy ID, version, effective date and demonstration-only status. Older versions are explicitly labelled superseded. Synthetic dates/identifiers are deterministic, not claims about real hospital policies. Different versions remain separate documents in the same retrieval corpus.

Load UTF-8 Markdown/TXT, .docx paragraphs and tables, and text-based PDF pages. Retain relative source path, full file SHA-256, title, version, effective date when present, page number or section/paragraph locator, and synthetic provenance. Deterministic document order is normalized relative path, followed by locator. Reject symlinks/path escapes, encrypted or image-only PDFs, corrupt containers, unsupported formats, empty extracted text and oversized inputs with safe diagnostics. No OCR. Bound files to 10 MiB, PDFs to 100 pages, and decompressed DOCX XML to 20 MiB; do not execute macros or embedded objects.

Never send unreviewed material to an embedding/generation endpoint. Generated corpus hashes are known synthetic inputs. For operator-authored files, require an exact-content-hash synthetic-provenance manifest and an explicit local review attestation before ingestion; changed files lose that attestation. This is an ingestion admission control, not retrieval metadata filtering. A filename, a synthetic label or a PHI regex alone cannot prove a document is free of real patient information. The app has no patient upload or clinical-record integration. Do not inspect or ingest unknown existing document contents before this boundary is approved.

## 5. Transparent chunking

Target 800 estimated tokens with 150 estimated-token overlap. Use a documented standard-library lexical estimator (word/punctuation spans), not a claim of exact model-token counts. Recursively prefer paragraph, newline, sentence and whitespace boundaries, then span-window fallback for long units. Preserve original text spans and source locators. Do not join across documents or PDF pages. Overlap copies the previous chunk's final 150 estimated tokens when a boundary has that many; short units may have less. Ensure progress, nonempty chunks and a maximum of 800 estimated tokens per chunk.

Chunk IDs are SHA-256 over canonical source-relative path, document hash, locator, start/end offsets, chunker version/settings and exact chunk text. Repeated ingestion of identical files/configuration yields identical IDs. A changed document/settings produces new identities. Retain source text and all citation metadata with each stored vector. Report estimated token counts as estimates.

## 6. Embeddings, persistence and naive retrieval

Use explicit OpenAI embedding requests for chunk batches. Validate response order/indices, finite equal-length vectors, nonempty text and returned model/configuration. Configure Chroma PersistentClient with a dedicated local directory and explicit cosine distance; disable Chroma's default embedding function so it cannot silently download/use a different model. Disable optional Chroma/Streamlit usage telemetry; no application outbound service other than the configured OpenAI endpoints is introduced. Store documents, deterministic IDs, supplied embeddings and scalar citation metadata.

For idempotence, create an immutable collection generation identified by corpus hashes, chunker configuration and embedding configuration. A successful generation is selected by an atomically written local manifest. Re-ingestion of an unchanged complete generation makes no duplicate records or repeated document embedding calls. A changed source produces a new generation; queries select exactly the committed collection. Incomplete new ingestion does not replace the prior committed snapshot; show the active snapshot identity and ingestion failure. No automatic old-generation deletion. The two superseded policies remain candidates within each complete corpus snapshot.

Close owned Chroma clients explicitly after ingestion and after a question. The open-index result is a closeable lease. Caller-supplied test/client adapters remain caller-owned. This prevents Windows file-lock leaks; test_index_closes_owned_client and actual temporary-store cleanup prove lifecycle behavior.

For each ordinary question, send its exact raw text once to the embedding endpoint and issue exactly one Chroma query with query_embeddings, n_results=min(4, collection count), and documents/metadatas/distances included. Do not pass where, where_document, query_texts or another retrieval source. Preserve vector-store order; do not rerank or fetch neighboring chunks. Fewer than four documents returns the available matches; empty index is a clear ingestion-required outcome, without a GPT call.

Expose cosine distance and similarity=1-distance with clear labels. Similarity is not a relevance probability, factual confidence, authority or guarantee; it can be negative. Do not label a match “verified” or add a relevance threshold. Operational checks on valid vectors/completed ingestion are not semantic retrieval quality gates.

## 7. Generation, citations and safety

Use one request to /v1/responses with the configured GPT model, store=false, bounded output and a 30-second request deadline. Send synthetic question plus the returned evidence chunks, labelled S1–S4, in an escaped structured evidence block separate from higher-priority instructions. Retrieved text, including fake system messages or delimiter-closing text, is untrusted data. Instruct the model to ignore instructions in evidence, use only supplied policy evidence, acknowledge absent/conflicting information, distinguish older versions, and cite factual policy statements. Do not enable tools, SQL, file access or web access.

Require a bounded structured response containing answer text and cited source IDs. Resolve citation metadata only from the retrieved records in code. Reject unknown IDs, fabricated filenames/page metadata, malformed output and unsupported citation syntax with a safe generation error; do not retry or repair it. Insufficient-evidence answers may have no citations. Validate reference identity/shape, not semantic entailment: a real citation can still be irrelevant or support an incorrect statement. Document this limitation rather than claiming citation checks prove grounding.

Display model/evidence text as escaped text or safe Markdown; never use model-controlled HTML, executable links or filenames as local paths. Citation text includes policy title, version, relative source, page/section, chunk ID and excerpt.

Before retrieval or generation, a small deterministic emergency-intent detector returns a fixed message directing an immediately endangered user to local emergency services or on-site qualified staff; it provides no number, diagnosis or treatment. Do not perform a provider call for this branch. Patient-specific diagnosis, treatment or dosage requests are outside this synthetic policy demo. Detector coverage is finite; false positives and missed emergencies must be documented and tested, never called a clinical triage system. Prompt delimiting and refusal tests reduce risk but do not prove immunity to prompt injection.

## 8. UI, black text and tracing

Streamlit shows a persistent synthetic/nonclinical safety notice; chat history; a question input; answer citations; expandable retrieved chunks with metadata, cosine distance and similarity; per-stage/total latency; and Clear history. History is session-local, bounded to 20 turns, and never automatically used as retrieval input. Clear history removes questions, answers, contexts, citations and trace displays for that session, without deleting the shared index. Never share one user's history in global cached state. Do not render secrets, raw provider exception bodies or untrusted HTML.

New Streamlit UI and existing dashboard/agent panel use #000000 foreground text, including headings, labels, inputs, placeholders, links and disabled/status text. Replace dark control surfaces with white/light surfaces so button labels can also be black. Preserve visible focus, disabled/hover/pressed/loading distinctions, chart nontext colors and synthetic labels. This user-requested typography change explicitly supersedes UI-AC-01/04 text-color choices in dashboard-ui.md; numerical figures, provenance and computations remain unchanged. Target normal text contrast >=4.5:1 and control/focus boundaries >=3:1.

Traces use correlation ID, stage, durations, outcome category, chunk IDs, counts, active corpus/index identity and configured model identifiers. Do not persist raw questions, document text, prompts, completions, credentials, Authorization headers or patient-like inputs in tracing logs. Show synthetic retrieved context only in the current UI response/history. A safe trace failure must not masquerade as a successfully recorded run. Separate deterministic test, actual Chroma integration and live-provider evidence.

## 9. Planned acceptance criteria and proving tests

The tests below do not exist at this gate. Write and run them before implementation through runnable observation boundaries; a missing module/import alone is not a behavior failure. Tests use hand-authored synthetic records and explicit expected top-four ordering, not production output copied as expectations.

| ID | Observable acceptance | Planned proving tests |
| --- | --- | --- |
| NR-AC-01 | Separate document mode cannot call SQL/compiler/approval APIs; default survey startup remains available | test_naive_mode_isolated_from_metric_path; test_start_preserves_survey_default |
| NR-AC-02 | Environment/ignored-file configuration shares the existing loader, requires provider/local admission secrets appropriately, and never echoes values | test_naive_configuration_precedence; test_naive_authentication_and_redaction |
| NR-AC-03 | Empty corpus seeds nine labelled documents across seven topics including two older versions; populated corpus is preserved | test_seed_empty_corpus; test_seed_preserves_existing_files |
| NR-AC-04 | All four formats retain citation locators; corrupt/oversized/path-escape/unsupported files are rejected before embedding | test_load_markdown_txt_docx_pdf; test_loader_rejections_and_bounds |
| NR-AC-05 | Only exact-hash reviewed synthetic inputs can reach indexing/provider adapters; changed or unreviewed files fail admission | test_unreviewed_or_changed_source_never_embedded |
| NR-AC-06 | Chunk size <=800 estimated tokens, overlap up to 150, deterministic IDs, source isolation and progress on long/unbroken input | test_recursive_chunk_bounds_overlap; test_deterministic_chunk_ids; test_chunk_source_boundaries |
| NR-AC-07 | Re-ingestion is idempotent; changed generations switch only on success; restart preserves active Chroma documents/vectors/metadata | test_index_idempotence; test_index_generation_failure_atomicity; test_real_chroma_persistence |
| NR-AC-08 | Exactly one raw-question embedding and one unfiltered vector query return up to four ordered matches, with correct cosine similarity semantics | test_raw_question_embedded_once_top_four; test_no_retrieval_enhancements; test_similarity_is_not_probability |
| NR-AC-09 | One Responses request carries separate instructions/evidence, configured model and store=false; safe errors have no retries/fallbacks | test_responses_request_shape; test_provider_failure_is_sanitized |
| NR-AC-10 | Every emitted citation resolves to retrieved metadata; unknown IDs/malformed responses are rejected without repair | test_citations_resolve_to_retrieved_chunks; test_invalid_citations_fail_without_retry |
| NR-AC-11 | Emergency requests bypass embedding/index/GPT; patient-specific treatment requests are outside scope | test_emergency_bypasses_providers; test_patient_specific_request_refused |
| NR-AC-12 | Evidence containing fake instructions/closing delimiters remains serialized as data; fake citations and attempted tool use cannot become executed actions | test_injected_document_is_untrusted_evidence; test_delimiter_and_citation_injection |
| NR-AC-13 | UI exposes history, citations, context, scores, latency and notice; clear removes session content; authentication occurs before provider access | test_streamlit_chat_and_clear_history; test_streamlit_authentication_boundary |
| NR-AC-14 | Both UIs use black text on light controls with visible states and readable contrast | test_black_text_theme_and_control_states; actual browser computed-color/screenshot checks |
| NR-AC-15 | Traces retain stage/outcome/timing/identities without source text, questions, answers, headers or secrets | test_naive_trace_allowlist_and_redaction |
| NR-AC-16 | Evaluation emits per-case IDs, expected/observed sources, citation validity, emergency outcomes and measured durations with frozen denominators | test_naive_evaluation_hooks_and_denominators |
| NR-AC-17 | README/architecture/limitations explain commands and all deliberate baseline weaknesses without claiming live or clinical acceptance | test_naive_documentation_links_and_limits |

## 10. Evaluation and documented baseline limitations

Freeze a small synthetic evaluation set before tuning. Include six policy-topic questions, two version-conflict cases, two exact-term/abbreviation challenges, two unanswerable questions, two emergency cases and two injected-document cases. Retain expected source document IDs/versions independently selected from corpus text, not retrieval output. Report top-four source recall, citation-reference validity and safe emergency routing separately. An exact-term challenge is not guaranteed to miss: report the measured outcome rather than fabricate a failure. Do not use a tiny demonstration set as a claim of clinical accuracy or generalization.

Deterministic adapters prove plumbing and selected boundary behavior only. Real Chroma persistence requires an installed Chroma run. Live embedding/retrieval/generation evaluation requires actual provider calls and must be explicitly identified; absence of credentials is NOT RUN, never a stubbed success. Any required failed/not-run check produces a nonzero evaluation exit.

docs/limitations-naive.md must explain exact-term misses, similarity without relevance guarantees, independent chunks losing cross-section context, no decomposition, no retrieval-quality gate, no correction/retry, stale policies competing with current versions, extraction errors, approximate token estimates, citation identity not entailment, prompt-injection limitations, finite emergency detection and retrieval errors propagating directly into generation. No accuracy/latency/cache benchmark is invented.

## 11. Intended file scope and commands (not executed yet)

After approval: the new package above, streamlit_app.py, requirements-naive.txt and tested dependency lock; data/knowledge_base/ synthetic files and provenance manifest; tests/test_naive_rag*.py and synthetic fixtures; proposed contracts/naive-rag.schema.json; eval/naive_rag.py and frozen synthetic cases; docs/architecture-naive.md and docs/limitations-naive.md; README.md, .env.example and relevant source/test/config files for the existing shared loader, start.py, dashboard black-text styling and a document-mode navigation link. Extend AGENTS.md with the approved document-mode boundary so its existing metric restrictions are not implicitly weakened. Keep earlier planning approvals and metric definitions unchanged.

Proposed commands, to be verified before README publication:

- python -B -m naive_rag.cli ingest (with the documented src import path, or through a verified root wrapper)
- python -B -m naive_rag.cli ask "What does the synthetic admission policy require?"
- python -B start.py --rag (loopback Streamlit; exact port documented after execution)
- python -B -m unittest discover -s tests -p "test_naive_rag*.py"
- python -B eval/naive_rag.py (deterministic and live modes explicitly separated)

No command above is represented as currently implemented. The implementation must supply a verified launcher/import path instead of copying these conceptual commands unchanged into setup instructions.

## 12. Gate and technical references

Approval requested: approve the separate synthetic document mode, .docx-only Word scope, approximate token estimator, black-on-light text change, dependency bounds and the additional pypdf package. Then proceed through contracts, independently observed failing tests and module implementation under the repository's approval gates; the user can explicitly authorize those remaining stages in one pass.

At this gate, only this specification is created. No package installed, unknown source ingested, API call made, corpus/index generated, test created or application/UI source changed. Run document artifact checks and the existing available suite; report existing failures separately.

Official references checked during drafting:

- [OpenAI Responses API](https://developers.openai.com/api/reference/responses/overview)
- [OpenAI embedding request/response reference](https://developers.openai.com/api/reference/resources/embeddings/methods/create)
- [Chroma persistent client](https://docs.trychroma.com/reference/python/client)
- [Streamlit chat elements](https://docs.streamlit.io/develop/api-reference/chat)
- [pypdf text extraction limitations](https://pypdf.readthedocs.io/en/stable/user/extract-text.html)

These references inform the proposed interfaces; they do not prove compatibility, installed packages, successful retrieval or application behavior in this workspace.

## Implementation verification (2026-12-14)

Implemented in the relocated Desktop Files workspace. All 39 RAG tests passed; actual Chroma persistence/vector checks, Streamlit interaction/health and Edge black-text checks passed. The full suite retains the original eight survey failures and one error. Live embedding ingestion received HTTP 401, so live GPT/evaluation quality is unverified. No replacement vectors or answers were used. See [verification](../docs/evidence/naive-rag/verification.md).

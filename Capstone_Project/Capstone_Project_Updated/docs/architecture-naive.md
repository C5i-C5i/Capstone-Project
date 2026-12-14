# Naive RAG v1 architecture

Scope: the approved [SP-12](../specs/naive-rag.md) synthetic document-Q&A mode. Implementation/verification status is reported in README and the actual run evidence; this diagram alone proves no executed retrieval.

```mermaid
flowchart LR
  D[Reviewed synthetic MD / TXT / DOCX / PDF] --> L[Load text and source metadata]
  L --> C[Recursive lexical chunks: about 800 / overlap 150]
  C --> E[Explicit OpenAI embeddings]
  E --> I[Persistent local Chroma: cosine]
  Q[Raw current question] --> S[Emergency and scope checks]
  S --> QE[One question embedding]
  QE --> R[One unfiltered top-four vector query]
  I --> R
  R --> G[One GPT Responses request: evidence is untrusted data]
  G --> V[Citation identity validation]
  V --> U[Streamlit answer, citations, context, scores and timings]
```

The existing survey analytics path keeps its approved metric compiler, SQL guard and read-only connection. The document mode has no SQL or metric-approval access. Its generated prose is not a survey metric answer or clinical guidance. The panel template supplied with the request is not a completed business approval record.

`configuration` reuses the existing local environment loader. `loading` enforces exact-hash synthetic review, creates the labelled corpus only when empty and extracts supported text. `chunking` preserves text spans, source locators and deterministic identities. `embeddings` calls the configured provider; `indexing` commits a complete immutable corpus generation; `retrieval` embeds only the current raw question and returns at most four matches. `generation` makes a single Responses request; `citations` resolves IDs only to retrieved records. `safety`, `tracing` and `evaluation` supply the finite safety boundary, content-free operational evidence and reproducible evaluation hooks. `service` composes them without retrieval enhancements.

Embedding configuration is bound to the active index manifest. Repeated ingestion of the same reviewed corpus/settings reuses its completed generation. A changed document/configuration builds a new generation; failed ingestion does not publish a partial active index. Older policy versions remain retrieval candidates; there is no metadata filter or current-version preference.

Streamlit history is session-local display history. It is not included in retrieval or used to rewrite follow-up questions. Authentication precedes provider use. Clear history removes the session's messages and evidence; the index remains. New UI and existing dashboard text use black on light surfaces. Secrets remain in ignored files/process environment, never in prompts, traces or rendered output.

Direct dependencies are bounded in [requirements-naive.txt](../requirements-naive.txt). OpenAI transport and DOCX XML parsing use the standard library; pypdf handles text PDF extraction. Dependencies and runtime compatibility require actual installation evidence. No default Chroma embedding model, model download or usage telemetry is enabled by the application.

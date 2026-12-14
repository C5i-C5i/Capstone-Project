# Deliberate limitations of naive RAG v1

This is a labelled synthetic hospital-policy demonstration. It is not a clinical decision system, emergency service or source of real hospital instructions. Never ingest patient information. Exact-hash operator review is an input-authority boundary, not automated proof that an arbitrary document is patient-free.

- **Exact-term misses:** dense embeddings can miss codes, abbreviations, spelling variants or a particular policy identifier. There is no lexical fallback. Evaluation must report observed misses rather than assume every challenge fails.
- **Similarity without relevance guarantees:** cosine similarity is not a relevance probability, confidence or approval. Negative similarity is possible. Top four can include irrelevant or superseded policies even for an unanswerable question.
- **Independent chunks:** a retrieved fragment can omit exceptions, table headings or another section needed to interpret it. Neighbors and related sections are not automatically fetched.
- **No decomposition:** a multi-part question is embedded once. The system does not split it into subquestions or independently retrieve each part.
- **No quality gate:** there is no relevance threshold, reviewer model, reranker or groundedness scorer between retrieval and generation. Input admission, citation-shape validation and complete-index checks are operational/safety boundaries, not proof of semantic relevance.
- **No correction:** no CRAG, regeneration, repair, retrieval retry, query rewrite, BM25, hybrid search, web search or multiple agents. A malformed/citation-invalid response returns an error.
- **Retrieval errors propagate:** missed facts, stale versions, irrelevant chunks and conflicting policies are passed directly to generation. The model may produce a fluent but unsupported answer. A valid source identifier does not prove entailment.
- **Prompt injection remains a risk:** explicit higher-priority instructions and serialized evidence delimiters reduce instruction confusion. Deterministic prompt-shape tests cannot prove a live model always ignores injected instructions.
- **Finite emergency detection:** a small rule set can miss emergencies or flag non-emergencies. It gives no diagnosis, dosage or treatment recommendation and cannot replace qualified staff or local emergency services.
- **Approximate chunk tokens:** the transparent lexical estimator is not the provider tokenizer. Chunks target 800 estimated tokens with up to 150 overlap; short documents/pages yield shorter chunks.
- **Extraction limits:** DOCX is supported; legacy .doc, macros, OCR, encrypted PDFs and scanned/image-only PDFs are not. Layout, tables and PDF reading order can lose meaning. File/page/XML bounds are not a general sandbox for hostile documents.
- **Session/history limits:** history is display-only, bounded to 20 turns. Pronoun-only follow-ups may fail because retrieval receives only the current raw question. Clearing history does not erase persisted corpus vectors or retained operational traces.
- **Local security:** loopback and the local agent credential are demonstration boundaries, not remote multi-user identity, TLS or production deployment. Provider processing still occurs for approved synthetic text.

Report deterministic adapter checks, actual Chroma persistence and live OpenAI runs separately. An unavailable dependency/key/provider makes the applicable run fail or NOT RUN; it does not authorize a silent synthetic answer or replacement vector store. No clinical accuracy, broad relevance guarantee, benchmark latency or production readiness is established by this document.

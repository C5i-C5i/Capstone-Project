> Historical scope: the no-retrieval statements below describe survey analytics only. The separate document RAG mode has its own [architecture](../architecture-naive.md) and [verification](naive-rag/verification.md). Retrieved prose does not authorize survey metrics.

# Retrieval applicability

Trace: AGENTS.md retrieval restriction, ../architecture.md and ../../src/survey_agent/qa.py. Acceptance RET-AC-01: identify an actual retrieval component before claiming retrieval metrics. Proof: qa.answer builds structured catalog fields and GPTModel proposes identifiers; knowledge.py resolves approved immutable definitions.

**not applicable, no retrieval component in this build**

Structured catalog filtering and exact approval lookup are not document retrieval/RAG. No embedding store, retrieval corpus or ranking stage is introduced. Retrieval recall/precision and cache speedups are not measured. Approval records, not retrieved prose, authorize metrics.


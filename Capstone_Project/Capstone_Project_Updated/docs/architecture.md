# Solution architecture

## Product boundary

The capstone's primary product is a local survey analytics assistant. It answers a finite set of questions about a seeded, synthetic survey dataset. The model selects an approved metric and typed parameters; application code owns metric approval, SQL construction and validation, database execution, calculations, and presentation of every result.

The repository also contains a separate, optional document-question-answering prototype (`naive.py` / Streamlit). It is not on the survey analytics request path, does not approve or calculate survey metrics, and should be treated as a separately evaluated extension in the live demonstration. The core survey path uses the Python standard library, SQLite, and the OpenAI Responses API. The repository does not use the Agents SDK, MCP, Apps SDK, or Realtime API; those are stack options in the capstone brief, not claimed implementation components.

## End-to-end architecture

```mermaid
flowchart LR
    User["Analyst"] --> UI["Local SurveyIQ UI"]
    UI --> API["Python HTTP API"]
    API --> QA["Question orchestration"]
    QA --> Model["OpenAI Responses API<br/>metric ID + typed parameters"]
    Model --> Check["Closed proposal validation"]
    Check --> Catalog["Approved metric catalog<br/>+ owner journal"]
    Catalog --> Compiler["Code-owned metric compiler"]
    Compiler --> Guard["SQL template, binds,<br/>authorizer and limits"]
    Guard --> DB[("Synthetic SQLite<br/>read-only at serve time")]
    DB --> Bundle["Result bundle<br/>values + provenance"]
    Bundle --> UI
    Bundle --> Render["Shared charts, answers<br/>and report renderer"]
    Render --> UI
    Owner["Data owner CLI"] --> Catalog
    Generator["Seeded offline generator"] --> DB
    Worker["Pinned local report worker"] --> Compiler
```

### Request and trust boundaries

1. The local interface submits a question and selected survey scope to the Python API.
2. The model receives the question plus the approved catalog and returns a closed proposal. It cannot return executable SQL, answer values, approval decisions, or free-form analytical prose.
3. Application validation rejects unknown metrics, unsupported fields, and malformed parameters. The compiler resolves the exact owner-approved definition and builds a finite SQL template with bound values.
4. The SQL guard checks the exact query shape, parameters, schema and allowed operations before execution. The serving connection opens SQLite read-only; the database authorizer and query-only mode provide additional controls.
5. Code computes the result from integer operands and exact fractions, then applies final `HALF_UP` display rounding. A result bundle carries the definition/version, approval, filters, period, snapshot and SQL evidence.
6. Answers, charts and reports render from that same bundle. Presentation code does not recalculate a metric.

The data owner CLI records exact-version approvals and revocations in the local authority journal. The offline generator alone creates the synthetic snapshot. The report worker uses pinned definitions and scope, publishes only complete report artifacts, and refuses periods outside snapshot coverage.

### Separate document-Q&A extension

The optional RAG mode follows a different pipeline: exact-hash reviewed synthetic policy documents → chunking → embeddings and a local Chroma index → top-four retrieval → Responses API answer with source citations. It has its own tests and limitations. Retrieval citations establish source identity, not factual entailment; the extension is not a clinical system and is excluded from the core analytics trust path.

## Security and operation

- Use only synthetic or public data. The included database and policy corpus are labelled synthetic.
- Keep `OPENAI_API_KEY` and `LOCAL_AGENT_API_KEY` outside source control, images, prompts, logs and evidence. For shared CI, supply keys through repository/environment secret storage; for local operation, use an approved OS secret manager or a private ignored file only as a temporary development fallback. Revoke any credential included in the source archive.
- The model is untrusted input. Prompt and document instructions cannot grant authority; application validation and the SQL guard remain in force.
- HTML output escapes user-controlled and result text. Logs use an allowlist and safe error categories rather than raw prompts, model responses, SQL or headers.
- Docker is configured for a non-root user, read-only runtime paths and runtime secret injection. Historical rollback evidence exists; it does not establish a deployment of this exact snapshot.
- The core path calls the OpenAI Responses API. No Agents SDK, MCP server/client, Apps SDK integration, Realtime API, cloud deployment, production identity system, or multi-tenant service is claimed.

## Evidence and limitations

The architecture is implemented in the repository, but implementation is not equivalent to acceptance. Consult [capstone readiness and gap review](capstone-readiness.md) for dated test, live-model, security, merge, deployment and baseline evidence. Historical Docker rollback output must not be described as a current-source deployment. The latest recorded full suite in the supplied snapshot has failures; the clean-clone demonstration and full live workload remain outstanding.

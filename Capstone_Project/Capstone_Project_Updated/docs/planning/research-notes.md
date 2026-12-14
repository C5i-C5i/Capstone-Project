# Research notes

Status: Preliminary desk research for panel review; no implementation or experiments.  
Date reviewed: 2026-11-06.

## Evidence boundaries

The user brief is the source of product requirements. The official documentation below supports technical feasibility only; it does not establish business demand, prove safety, or demonstrate this project's correctness. No real datasets were accessed. No API call, benchmark, SQL guard test, CI run, deployment, or rollback was performed.

## Findings and implications

| Topic | Documented fact and source | Proposed project implication; still requires later specifications and tests |
| --- | --- | --- |
| Read-only SQLite | SQLite URI filenames support opening a database with `mode=ro`. [SQLite URI filenames](https://www.sqlite.org/uri.html) | Open the application database read-only; keep seeded generation outside the query-serving path. Read-only access alone does not establish metric approval or bound query cost. |
| SQL authorization | SQLite provides an authorizer callback during statement compilation that can deny operations. [SQLite authorization callbacks](https://www.sqlite.org/c3ref/set_authorizer.html) | Investigate deny-by-default execution authorization alongside compiler restrictions, bound parameters, and approved schema access. Verify Python integration in the later technical specification. |
| Enforced merge checks | Protected branches can require passing status checks. Availability depends on repository visibility and plan; administrator bypass needs explicit consideration. [GitHub protected branches](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches) | A failing Actions job alone is insufficient evidence of a blocked merge. Later verify repository eligibility, required checks, permissions, and actual blocked behavior. |
| Container health | Docker supports a Dockerfile HEALTHCHECK instruction for checking container health. [Dockerfile reference](https://docs.docker.com/reference/dockerfile/#healthcheck) | Specify a useful health check and retain deployment evidence. Health status alone does not demonstrate rollback; restoration must also verify metric behavior. |

## Proposed engineering approach

These are design hypotheses derived from the brief, not implemented findings.

1. Use a structured, versioned knowledge catalog containing metric meaning, population, numerator and denominator where relevant, grain, exclusions, permitted dimensions and filters, time interpretation, units, rounding, and approval evidence. Approval must identify the owner and the exact definition version. A changed definition needs fresh approval.
2. Limit model output to candidate metric identifiers and permitted arguments. Deterministic code must reject unknown or unapproved choices and construct queries from approved definitions. SQL validation must address allowed operations, tables, columns, functions, parameters, and resource limits rather than relying on a keyword blacklist.
3. Generate synthetic edge cases deliberately: missing answers, partial completions, duplicate-sensitive joins, empty periods, invalid filter choices, and boundary dates. Reproducibility needs a seed and a fixed generation reference date, not the current clock alone.
4. Compute expected answers independently from the production metric compiler and SQL execution path. Otherwise a shared denominator or join error could make both implementation and tests agree incorrectly. Keep expected definitions and fixtures reviewable by the designated data owner.
5. Render numbers directly from execution results. Reuse definition version, data snapshot, filters, and result provenance across chat, charts, trends, and reports. Treat no observations and a valid zero as distinct cases according to later approved rules.
6. Start without RAG. Reconsider only if approved documentation exceeds what a structured catalog can resolve. Retrieval cannot confer metric approval or replace deterministic calculation.
7. Route "why did it move?" questions to approved descriptive period or segment comparisons. Report observed changes with provenance and explicitly avoid causal attribution. Test supported comparisons as answerable questions, unsupported causal requests as refusals, and ambiguous comparisons as clarification cases. The exact breakdown definitions and comparison rules require later approval.

## Risks and research still needed

| Risk or uncertainty | Proposed next investigation |
| --- | --- |
| Ambiguous survey terms and denominators | Panel validates representative questions; data owner later approves definitions and exclusions. |
| Descriptive changes mistaken for causes | Panel confirms descriptive movement analysis; later specifications define approved breakdowns and tests that reject causal language without refusing supported comparisons. |
| Synthetic results mistaken for business findings | Require persistent UI labeling and database metadata; label demo evidence and reports too. |
| Prompt injection or malformed model output | Later specify strict input/output validation and refusal behavior; instructions cannot grant database or metric authority. |
| Model instability or unavailable GPT API | Later separate deterministic checks from live-model evaluation; record model/configuration and never represent simulated runs as live evidence. |
| No existing survey app | Panel confirms minimal host shell versus an integration target supplied later. |
| Unapproved dependencies | Assess Python standard-library options first; request approval before adding any dependency. No package or service has been selected or installed. |
| Secret leakage | GPT API credentials must come only from an environment variable and never be committed; later security specifications define validation and logging controls. |
| CI and deployment access unknown | Later confirm GitHub repository permissions and Docker availability before promising remote evidence. |
| Automated report scope undefined | Agree cadence, local generation, definition pinning, and evidence; external delivery is outside the proposed scope. |
| Latency target undefined | Define workload, measurement boundaries, and target before performance acceptance. |

## Research limitations

This is a bounded review of official documentation, not a literature review, security audit, user study, or comparative product benchmark. API model selection, pricing, integration details, schema design, and deployment topology remain undecided. The proposed controls require adversarial tests and measured evidence in later approved steps.

The sources above were consulted during the initial Step 1 draft in this session. This revision aligns planning with the revised brief; it introduces no new external research claims or dependencies. Step 1 checks can verify document presence, internal links, and alignment with the brief; they cannot prove application behavior. No application test suite exists yet. Later work must run both relevant tests and the full available suite, show actual output, and explain the evidence before claiming completion.

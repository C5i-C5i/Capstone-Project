# SP-08: Security, secrets, logging and delivery controls

## Credential inventory extension (2026-11-20)

Trace: SR-23, SEC-AC-03 and agent-credentials.md. SEC-AC-10: a reviewer can locate every credential, source, redaction boundary and rotation procedure here. Proving tests: tests/test_runtime_security.py AdapterTests, AuditTests and LocalAgentCredentialTests (the last is introduced before implementation in Phase B).

OPENAI_API_KEY authenticates outbound GPT requests. LOCAL_AGENT_API_KEY authenticates inbound local HTTP agent chat; it is independent of the provider key. OPENAI_MODEL is configuration, not a credential. No other service credential is introduced. Existing local_environment.load reads allowlisted names from ignored root .env then src/survey_agent/.env; a nonempty process environment value takes precedence. Secret-store injection means supplying these same process variables, not adding a secret-store client.

Neither key may appear in logs, API response bodies, exception text, model prompts, generated HTML, charts or reports. Only authentication headers may carry their respective key to its intended boundary. Raw headers/provider exceptions are never logged. Tests use artificial sentinels. .env.example contains placeholders only.

Rotate the provider key by revoking it at its issuer, replacing the ignored local/environment value and restarting the process. Rotate the local key by replacing LOCAL_AGENT_API_KEY and restarting; clients must supply the replacement. Remove stale values from both optional local files and any process/secret injection source so precedence cannot restore an old value. Browser-cached Basic authentication may require closing the browser session. No grace-period fallback accepts a previous key.

Missing or malformed local configuration blocks HTTP agent chat before model/database access. Missing or invalid client authentication returns a generic challenge without echoing supplied values. Dashboard and guided deterministic views retain their existing availability; they are outside the chat credential's scope. This loopback demonstration does not provide remote TLS or multi-user identity management.

Status: Step 4 draft; awaiting approval.  
Date: 2026-11-06.  
Authority: [SRS](../docs/planning/SRS.md), SR-02, SR-04, SR-05, SR-08, SR-14, SR-15, SR-21, SR-23 and SR-24. Measures: SM-01 through SM-08 as protected outcomes; aggregate metric success alone does not prove security.

## 1. Threat boundary and intended environment

This is a local, single-operator, synthetic-data demonstration, not a production multi-tenant security model. User questions, model output, catalog text and HTML labels are untrusted inputs. A trusted operator controls local project files and explicit data-owner approval records. Panel/step approval is not executable metric approval. A malicious local administrator modifying the code and approvals is outside the security claim; local file ownership is not enterprise identity verification.

The model has no filesystem, approval, database-write, SQL-execution or external-tool authority. It receives only necessary synthetic question/catalog context and selects permitted identifiers/parameters. Guarding and read-only connections remain effective even when the model proposes unsafe instructions. Technical controls are specified in [SP-02](knowledge-layer.md), [SP-03](sql-validation.md) and [SP-04](qa-agent.md); do not weaken them to handle an injection case.

## 2. Secrets and model network access

Read the GPT API key only from the process environment variable OPENAI_API_KEY. Never accept it in a URL/body, committed file, image layer, build argument, fixture, prompt or model context. Do not print values, authorization headers, raw environment dumps or provider exception payloads. Missing key returns a safe operational error, not a fabricated answer. Model identifier is explicit nonsecret runtime configuration and must be recorded for live evaluation.

Outbound requests are limited to the configured authorized GPT API over HTTPS with certificate verification and the request deadline; requests cannot choose arbitrary endpoints or disable verification. No external messaging, report delivery, analytics service, retrieval store or other service is added. API integration detail is contracted later; this spec requires no SDK/dependency installation. Tests use clearly artificial sentinel secrets to verify redaction, never actual credentials. Negative secret-handling fixtures must not look like usable real keys.

No real data enters the repository, database, fixtures, prompts, logs, reports, screenshots or demo. Use synthetic-only labels and metadata checks as an execution prerequisite. The app provides no real-data import endpoint. A synthetic label alone is not proof of fabrication; generator/test fixtures must originate entirely from the approved seeded generation path or hand-authored fictional records.

## 3. Local API and browser safety

Serve on loopback by default, with no public listener or cross-origin access enabled by default. Read-only metric APIs cannot mutate definitions, approvals or serving data. Approval/revocation commands are local-only operator operations, not HTTP routes. Model input cannot select filenames or artifact destinations.

Accept only contract-defined JSON requests within 16 KiB and 2,000 question characters; reject unknown fields, invalid types and nonfinite values. Enforce scope/SQL/deadline/result limits from other specs. HTML/SVG/text content must be escaped for its rendering context; never insert user/model/catalog strings as raw HTML or executable SVG. Serve a restrictive content policy using same-origin resources and no untrusted scripts; no third-party UI assets. Report/provenance lookups resolve opaque IDs through a local manifest, not arbitrary path input. Deny traversal, drive paths, URL redirection and symlink escapes from approved output roots.

Bind validation results to actual immutable snapshot/catalog content, exact query/binds and current approvals. Recheck active approval before execution and publication. Cache keys must include scope, versions, approval state and snapshot, and revoked entries must not be served. Live latency/correctness benchmarks disable such caches. Never treat a persisted report using an old approval as authorization for a new query.

## 4. Structured operational logs and retention

Use standard-library structured JSON lines with UTC timestamp, request/job/attempt ID, release identity, metric/version/digest when applicable, snapshot/catalog identity, approval/validation outcome, safe error category, total/model/query durations, row count and completed/failed status. A row count here is operational telemetry, not an unsupported business metric. Include query/parameter digests rather than raw user text or raw SQL. Approved numerical query provenance is stored in the response/report sidecar, not copied wholesale into operational logs.

Do not log raw questions, model responses, headers, tokens, environment, direct identifiers or provider exception bodies. Use allowlisted log fields and controlled error enums so arbitrary input cannot become a log field. Safe logs must remain useful for denial and timing audits without exposing data or secrets. Test error paths, not only successful requests.

Proposed retention is seven UTC days for transient local operational logs; rotate at 5 MiB, retain at most ten rotated files in addition to the active file, and prune only files created by this application's log manifest within its resolved log root. Never recursively delete a computed or unverified path. Approval/revocation events, frozen reference approvals and selected redacted evaluation/merge/deploy/rollback evidence are durable project evidence and exempt from automatic log expiry. Report artifacts are retained until an explicit operator cleanup, not silently deleted with logs.

If an audit write fails, do not release a numerical answer/report as successfully audited; return operational_error/audit_unavailable and keep the service degraded until writable logging recovers. Health exposes only safe readiness categories. Validate and escape error text before UI rendering. Expected guard/refusal events log safe categories; rejected raw SQL never appears in logs.

## 5. Delivery and dependency controls

Only Python, SQLite, VS Code, Codex, Docker, GitHub Actions and GPT API are authorized. HTML/CSS/inline SVG are app output assets, not added frameworks. Python standard-library modules add no installation dependency. RAG is unnecessary for this structured catalog. Any future package, SDK, action, service or executable requires an explanation and user approval before addition.

Keep every change within the current step's named files. In Step 4, only the eight specs are added; README, AGENTS, planning, skill files and scaffold markers remain unchanged. Numbered acceptance criteria and their planned proving tests do not constitute existing executable tests. Run actual artifact checks and the full available suite, report absent suites, and stop for approval. Step 5 contracts and Step 6 red tests precede Step 7 code. User-approved handling of future-module red tests remains visible; no skip/xfail or weakened oracle hides missing functionality.

CI secrets cannot be exposed to untrusted PR code; missing safe live-model evaluation fails the required gate. Effective merge enforcement and Docker rollback require actual demonstrations, not descriptions. No present live call, external configuration or deployment is authorized merely by this specification.

## 6. Numbered acceptance criteria and proving tests

All tests below are planned; groups refer to the [planning matrix](../docs/planning/traceability-matrix.md).

| Criterion | Observable acceptance condition | Planned proving test | Requirement / group / measure |
| --- | --- | --- | --- |
| SEC-AC-01 | Only synthetic generation/fixtures are accepted; missing synthetic metadata or a real-data import attempt cannot enter runtime. | test_security_synthetic_only_boundary | SR-02 / T-02 / SM-01, SM-04 |
| SEC-AC-02 | Model/user injection cannot approve definitions, widen schema/functions, bypass the guard or introduce number/SQL result fields. | test_security_model_and_approval_injection | SR-04, SR-05, SR-08 / T-04, T-05, T-08 / SM-02, SM-03, SM-05 |
| SEC-AC-03 | Artificial sentinel credentials remain absent from code/artifacts/logs/error responses/model payloads; key is read only from environment. | test_security_environment_key_and_redaction | SR-23 / T-23 / SM-02, SM-08 |
| SEC-AC-04 | Logs contain required correlations/identities/timing/denial categories but no raw user/model/SQL/secret fields, including errors. | test_logging_allowlist_and_error_redaction | SR-23 / T-23 / SM-05, SM-08 |
| SEC-AC-05 | Retention/rotation respects age/size/count and resolved manifest-owned paths; durable approvals/evidence and reports are not pruned. | test_logging_retention_and_path_containment | SR-23 / T-23 / SM-08 |
| SEC-AC-06 | HTML/SVG output escapes untrusted labels, local API rejects unsafe inputs/origins and artifact lookups cannot traverse output roots. | test_security_local_api_html_and_artifact_paths | SR-15 / T-15 / SM-01, SM-03, SM-04 |
| SEC-AC-07 | Audit failures block successful answer/report publication; model/network/runtime errors reveal only safe categories. | test_security_audit_failure_and_safe_errors | SR-14, SR-23 / T-14, T-23 / SM-04, SM-08 |
| SEC-AC-08 | Cache/report/rollback paths respect snapshot/version/current revocation; an old artifact cannot restore execution authority. | test_security_revocation_across_cached_and_restored_state | SR-04, SR-21 / T-04, T-21 / SM-02, SM-08 |
| SEC-AC-09 | Dependency inventory remains authorized, file scope and test-first gates hold, actual evidence is distinguished from plans/stubs. | test_security_delivery_and_dependency_rules | SR-24 / T-24 / SM-01, SM-02, SM-03, SM-04, SM-05, SM-06, SM-07, SM-08 |

## 7. Step boundary

This document contains no credentials, security implementation, log files, tests or claimed audit results. It specifies observable behavior for later approved contracts/tests/code and acknowledges the local demonstration's security limits.

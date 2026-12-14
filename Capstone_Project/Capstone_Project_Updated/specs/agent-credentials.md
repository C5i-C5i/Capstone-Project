# SP-11: Local agent HTTP credential

Trace: SR-23, SEC-AC-03/10 and user clarification “local agent”, 2026-11-20. This is the specification preceding Phase B tests and implementation.

| ID | Acceptance criterion | Proving test in tests/test_runtime_security.py |
| --- | --- | --- |
| CRED-AC-01 | LOCAL_AGENT_API_KEY is the sole new secret. Existing local_environment.load allowlists it, preserves process precedence, and accepts ignored .env files without executing them. Example is a nonfunctional placeholder. | LocalAgentCredentialTests.test_existing_loader_accepts_local_key_without_echo |
| CRED-AC-02 | At the actual HTTP dispatch boundary, POST /ask and POST /v1/chat require Basic authentication with username agent and configured key as password. Credential is 32–128 ASCII letters/digits/underscore/hyphen, not an example placeholder. Constant-time comparison is used. Internal handle/qa functions are trusted code, not public network entry points. | test_http_chat_requires_valid_credential_before_dependencies |
| CRED-AC-03 | Missing/malformed configuration yields HTTP 503 with safe agent_configuration_missing category; absent, malformed or incorrect client authentication yields HTTP 401, WWW-Authenticate challenge, agent_authentication_required category. Neither path opens the serving database, loads catalog, invokes a model or releases partial answers. | test_http_chat_missing_configuration_fails_closed; test_http_chat_requires_valid_credential_before_dependencies |
| CRED-AC-04 | Artificial key and Authorization contents are absent from response bodies, HTML, exceptions and request logs. No credential is passed to model/presentation/report code. API tests verify error and authenticated paths. | test_http_chat_requires_valid_credential_before_dependencies; test_http_chat_missing_configuration_fails_closed |
| CRED-AC-05 | Rotation replaces the environment/.env key and restarts; the old client credential no longer works. No hidden default or generated fallback. | test_http_chat_rotation_rejects_old_key |

Scope is local chat admission, not dashboard/report access control. Health, dashboard and explicit guided examples remain independently usable. Browser uses its native Basic authentication challenge; no login form embeds or returns the configured secret. Do not expose this loopback HTTP demonstration remotely. No new dependencies or services.

CRED-AC-06: admission error bodies validate against OperationalError; OpenAPI declares localAgent Basic security on POST /v1/chat, HTTP 401 and both new categories. Every admission response includes X-Request-ID matching its envelope. The widget displays fixed, actionable authentication/configuration messages for JSON 401/503 responses without reflecting secrets. Tests: test_credential_contract, test_credential_widget_messages.

Source/redaction/rotation inventory: security-and-logging.md credential extension. README Local configuration and secrets and .env.example explain operator setup. Existing internal tests remain authentication-independent because they do not cross the network admission boundary.

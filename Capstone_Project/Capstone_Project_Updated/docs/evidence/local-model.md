# Local GPT-6 Luna configuration

The user authorized using the key already stored in `src/survey_agent/.env`, then explicitly selected `gpt-6-luna`. The launcher loads only the two allowed model settings into process environment. Existing process settings take precedence. It never executes configuration syntax or returns secret values. No dotenv package was installed. The model identifier was appended to the existing ignored local file without rewriting or displaying the key.

Three new configuration tests first failed on missing behavior, then passed (`Ran 3 tests in 0.326s`, `OK`, exit 0). They cover allowed variable names, quoted values, process precedence, optional files, invalid model names and no partial loading or secret output. The live adapter continues reading only environment variables.

An authenticated model metadata probe confirmed access to the exact `gpt-6-luna` model (exit 0). The first real chat smoke failed with HTTP 503/model_unavailable; a sanitized in-container diagnostic identified provider HTTP 400 and JSON-format/input categories without exposing the provider message or key. JSON-mode input needed an explicit JSON instruction in addition to system instructions. A new regression test reproduced the missing instruction through a sanitized adapter failure, then passed after the input field was added. All seven adapter/audit tests passed (`Ran 7 tests in 0.334s`, exit 0).

Final full suite:

```text
python -B -m unittest discover -s tests
Ran 313 tests in 43.356s
OK
Exit status: 0
```

The configured app was rebuilt and deployed through the real A/B/A Docker sequence; [current rollback evidence](rollback.json) records its health and independent metric smoke results. Runtime secrets are passed by environment-variable name to Docker, never as build arguments or literal command values. The local `.env` is excluded from the image context. No raw environment inspection is recorded.

Final actual public chat check:

```text
python -B scripts/live_chat_smoke.py
model: gpt-6-luna
HTTP status: 200
outcome: answer
exact: true
client_seconds: 3.4620801999699324
Exit status: 0
```

[Machine-readable live smoke](live-chat-smoke.json) retains the actual correlated request ID. The question asked for Survey 1's September 2026 completion rate; expected values came from independent record iteration prepared separately from the compiler. Contract validation and executed source SQL were also checked. The model proposed a metric and parameters; code produced the answer number.

This is one successful live chat smoke, not the 100-question benchmark, verified-set live exactness, refusal evaluation or p95 acceptance. GitHub branch enforcement remains undemonstrated.

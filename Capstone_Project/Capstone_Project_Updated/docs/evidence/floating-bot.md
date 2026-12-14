# Floating assistant and voice verification

Date: 2026-11-11. Authorized scope: open the assistant from an icon and enable
voice input in the existing app. No new dependencies or model/metric definitions.
Criteria: DEMO-10 through DEMO-13 in [the demo contract](../../specs/judge-demo.md).

## Changes

- Floating agent launcher opens a native modal dialog. Close/Escape returns focus
  and stops dictation. The original form remains inline if app scripts cannot run.
- Popup sends selected scope through the existing same-origin `/ask` endpoint and
  imports its server-rendered answer area. It retains SQL, definitions, charts and
  refusal/error states; presentation performs no analytical recalculation.
- At most ten turns stay in page memory. No persisted chat history or inferred
  conversational context. Local IDs isolate each answer's evidence links.
- Optional browser dictation starts only after a click, speech-service disclosure
  confirmation and browser microphone permission. Final transcript is editable,
  capped at 2,000 characters and never auto-submitted. No app audio storage/API key.
- HTML CSP allows same-origin connections only. API contracts and SQL restrictions
  are unchanged. Attachments remain disabled. Global Segoe UI styling is retained.

## Actual tests

New contract tests first exercised missing behavior:

```text
python -B -m unittest discover -s tests -p test_floating_bot.py
Ran 4 tests in 0.005s
FAILED (failures=4)
Exit status: 1
```

After implementation:

```text
python -B -m unittest discover -s tests -p test_floating_bot.py
Ran 4 tests in 0.003s
OK
Exit status: 0

python -B -m unittest discover -s tests
Ran 331 tests in 52.333s
OK
Exit status: 0
```

The full deterministic suite preserves existing metric/reference, SQL rejection,
approval, contract, chart/report and UI checks. Existing independent oracles were
not changed. No live-model result or latency is inferred from this run.

```text
python -B scripts/verify_bot_browser.py
supported: OK
unsupported: OK
no-javascript: OK
Exit status: 0
```

[Browser JSON](floating-bot-browser.json) records 22 supported-speech interaction
checks, four unsupported-speech checks and one application-script-blocked fallback
check. Installed Edge executed the actual widget JavaScript, with controlled
SpeechRecognition and fetch test doubles. Answer HTML came from an actual approved
SQLite guided calculation. Tests cover modal/focus/draft behavior, opt-in/stop/denied
voice, no automatic sending, limits, selected filters, duplicate prevention, exact
server-rendered answer/SQL retention, isolated IDs, print selection, examples and
connection failure. Database SHA-256 remained unchanged.

An initial engine-wide JavaScript-disabled Edge run returned empty DOM output and
failed verification. The final fallback run blocks application scripts with CSP;
it is explicitly not evidence of a browser settings configuration test.

```text
python -B scripts/verify_judge_demo.py --output docs/evidence/widget-offline
"foreign_origin_denied": true
"offline_chat_error_explained": true
"chart_report_independent_parity": {"figures_each": 4, "passed": true}
"database_unchanged": true
"passed": true
"model": "not called"
Exit status: 0
```

[Offline HTTP evidence](widget-offline/verification.json) includes synthetic snapshot
and all seven approved version identities. Database file SHA-256 is
`16d286a41c661e45c33a68495dad01f7ced81b51ae4347b2d436c5dc1ca9dc25`.

The restarted local app on port 8001 returned:

```text
HTTP 200
Launcher and dialog: True
Same-origin connection policy: True
Exit status: 0
```

## Manual check and limits

Open the app, hard-refresh, click the agent icon, click Voice, accept the disclosure
and allow browser microphone access. Dictate a fictional survey question, inspect
the text, then click Ask assistant. Close or Escape must stop the microphone.

Real microphone hardware, speech-provider availability/transcription quality and
screen-reader behavior have not been verified. Browser support is limited, and
some implementations send audio to their recognition service; see the primary
[SpeechRecognition documentation](https://developer.mozilla.org/en-US/docs/Web/API/SpeechRecognition).
Native modal behavior uses [showModal](https://developer.mozilla.org/en-US/docs/Web/API/HTMLDialogElement/showModal).
These tests do not demonstrate live GPT accuracy, p95, new Docker deployment,
GitHub merge enforcement or a rebuilt distributable ZIP.

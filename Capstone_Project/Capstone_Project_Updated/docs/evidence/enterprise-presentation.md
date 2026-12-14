# Enterprise presentation update — 2026-11-11

Changed the existing Python-rendered interface, without installing dependencies.
Global Segoe UI overrides cover dashboard and answer descendants, including code,
SVG text and form controls. Light surfaces, indigo accents, larger composer,
responsive cards, hover/focus styles and reduced-motion overrides are implemented.
Attachments and voice controls are disabled with an explicit explanation.

Specification: DEMO-08 and DEMO-09 in specs/judge-demo.md.
Initial new-test collection failed because the test omitted the src path; this
was corrected before observing two genuine missing-behavior failures. After
implementation a test composer fixture was corrected to include its textarea.
Independent numerical fixtures and existing assertions were not changed.

Actual full regression command:

```text
python -B -m unittest discover -s tests
Ran 327 tests in 54.850s
OK
Exit status: 0
```

This covers existing deterministic safety, metric, report, contract and UI tests,
plus two presentation checks. It does not establish live GPT accuracy or latency.

Actual HTTP check against restarted local server on port 8001:

```text
HTTP 200
Enterprise theme: True
Segoe UI global: True
Capability explanation: True
Exit status: 0
```

Limitations: no browser screenshot, screen-reader or JavaScript execution audit.
No new streaming endpoint, React migration, upload ingestion, microphone capture,
image generation, pie/scatter chart semantics or chart library was implemented.
Existing SVG charts and SQL provenance remain. Pending feedback means request
submitted, not simulated internal execution stages. Existing ZIP and Docker
images have not been rebuilt with this update. Existing immutable report artifacts
retain their original presentation. No live model call was needed for this change.

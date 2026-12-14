# Historical OpenAI live call

Trace: [local-model.md](local-model.md), ../../scripts/live_chat_smoke.py and [live-chat-smoke.json](live-chat-smoke.json). Acceptance LIVE-AC-01: distinguish an observed provider request from offline doubles and identify configuration source and measurement limits.

Existing evidence records one non-offline request through the local API, configured model gpt-6-luna, HTTP 200, outcome answer, exact true, client latency 3.4620801999699324 seconds. Request ID: request-13a26b65cd3340d3b35838c39f0a6f23. This is historical evidence, not a call performed during this pass. The recorded configured identifier is available; a provider-returned model revision is not retained and is unknown.

Credential source: ignored local src/survey_agent/.env, loaded into environment by the launcher, as recorded in local-model.md; not a CI secret. No credential value is reproduced.

Shape: client sends question and optional typed scope; provider /v1/responses receives explicit JSON proposal instruction plus synthetic question/catalog context and model configuration, with the key only in its authorization header. Provider text is parsed as a proposal, never analytical SQL or rendered answer numbers. Code returns a synthetic ChatOutcome with request_id, outcome and ResultBundle containing figures and query provenance. See script and contracts for exact fields.

This single smoke proves one historical successful path. It proves neither current availability nor held-out accuracy, latency percentiles, provider-version reproducibility or branch enforcement.


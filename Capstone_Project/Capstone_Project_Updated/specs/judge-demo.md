# Judge-facing demo improvement contract

Authorized by the November 11, 2026 request to improve the existing capstone. Extends SP-04/SP-05/SR-09, SR-10, SR-13, SR-15 and SR-23. Existing schemas, metric definitions, seeded data, approvals and frozen reference answers remain authoritative.

| Criterion | Observable outcome | Proving test |
| --- | --- | --- |
| DEMO-01 | A question panel appears before analytical charts, explains the business purpose, and visibly identifies a synthetic prototype. Existing dashboard values/filters stay accurate. | test_question_is_prominent_and_prototype_is_visible; existing DashboardTests |
| DEMO-02 | Answers lead with exact result/unit, plain-language approved definition, UTC dates and filters; charts and printable answer use the same ResultBundle; SQL/parameters remain expandable. No presentation arithmetic. | test_answer_leads_with_result_definition_and_scope; existing source/independent chart/report tests |
| DEMO-03 | Clarification, refusal, valid no-data, validation and operational errors are distinct and escaped; no-data is never rendered as numeric zero. Question/filter context survives result navigation. | test_states_are_distinct_and_no_data_is_not_zero; existing UIBehaviorTests |
| DEMO-04 | A small nonce-authorized script provides native-form pending feedback, prevents duplicate submissions, resets on back navigation, and prints the same rendered answer. No framework, fetch-based data path or inline event handler. Reduced-motion and keyboard focus styles exist. | test_loading_script_is_nonce_authorized; real HTTP checks |
| DEMO-05 | Clearly labeled guided examples select fixed approved plans and execute the real compiler/guard/read-only database without any model call. A predetermined refusal rehearsal is labeled as such. They are never reported as live AI accuracy. Approval/audit failures suppress figures. | test_guided_answer_matches_independent_reference; test_guided_requires_approval; test_guided_refusal_has_no_query |
| DEMO-06 | A distributable ZIP uses an explicit file policy, rejects symlinks/key-shaped secrets, excludes local .env files, logs, Git metadata, runtime output and nested archives, and includes only a placeholder .env.example. Git-ignore behavior is checked separately; absent actual Git history is reported. | test_archive_excludes_secrets_and_includes_placeholder; test_archive_rejects_key_in_source |
| DEMO-07 | Offline launch never loads local credentials. Existing live behavior remains available only when explicitly configured. No live request is made with the previously exposed key. | offline launcher smoke; existing adapter/security tests |

The guided example scope is explicit in controls and labels; it does not infer intent from arbitrary language or bypass approval. No causal/forecasting metrics, new denominator rules or proposed definitions are introduced. Current Docker/CI execution and historical evidence must be labeled separately.
## Enterprise presentation extension

DEMO-08: Global Segoe UI applies to all controls, SVG text and code. Cohesive light surfaces, indigo accents, keyboard focus and reduced-motion support apply to dashboard and answers. Proved by EnterprisePresentationTests and existing judge-flow tests.

DEMO-09: Attachments remain disabled. Voice starts disabled in server HTML and is enabled only after browser capability checks. No microphone access occurs automatically. Pending status describes only a submitted request. Extended by DEMO-11 below at the user's explicit request.

## Floating assistant and voice extension

Authorized by the request to open the agent from an icon and enable voice. These criteria supersede the inline placement in DEMO-01 and the native-only submission enhancement in DEMO-04. Numerical contracts and authority boundaries remain unchanged.

| Criterion | Observable outcome | Proving tests |
| --- | --- | --- |
| DEMO-10 | With JavaScript, dashboard composer moves into a closed native dialog opened by a floating, accessible agent icon. Close/Escape stop dictation, retain the draft/conversation and restore launcher focus. Keyboard navigation stays in the modal. Without JavaScript the original inline native form remains usable. | FloatingAgentTests; browser harness open/close/focus/fallback checks |
| DEMO-11 | Browser SpeechRecognition or webkitSpeechRecognition is enabled only in a supported secure context. A user click and explicit disclosure consent precede microphone access. Audio may go to the browser speech service; the app does not store audio. Final transcript appends to the editable draft, respects the existing 2,000-character limit and never auto-submits. Stop, close, navigation, permission denial, missing audio, network failure and unsupported browsers have clear states. | FloatingAgentTests; browser harness mock recognition success/error/stop/no-auto-send |
| DEMO-12 | Popup submission uses only same-origin /ask with current hidden scope parameters. Returned server-rendered answer/clarification/refusal/error is shown within the popup; definitions, charts and SQL are retained without recalculation. Requests cannot duplicate while pending; network failure preserves the draft, reports uncertainty and offers manual retry. Per-turn IDs keep SQL links local. HTML CSP permits connect-src self only. No key is exposed. | FloatingAgentTests; existing QA/UI/SQL suites; browser harness request/form/result/isolation/failure checks |
| DEMO-13 | Transcript is memory-only, capped to ten visible turns with an explicit notice when older turns are removed. Each question is independently scoped; no implied conversational model memory. Guided and example links work; synthetic/prototype labels remain visible. Printing from the popup isolates the selected existing answer. Responsive sizing, reduced motion and accessible live status are supplied. | FloatingAgentTests; browser harness transcript/print/links checks; existing judge-flow tests |

Speech support and real microphone permissions depend on the user's browser and OS. A mocked recognition test proves UI behavior, not hardware or provider transcription accuracy. No dependency, speech API key or audio upload endpoint is introduced.

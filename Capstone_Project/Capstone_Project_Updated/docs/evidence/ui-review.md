# UI review

## Subsequent visual redesign

The current source has a pale, neutral welcome page and a dark C5i purple analytics workspace. The dashboard theme is applied only to the `/main` application shell; the welcome page is rendered independently. The styling change removes the previous global black-text override from the analytics shell so it cannot flatten the cinematic colors. The November 20 screenshots and visual checks below are historical and do not verify this redesign. No browser review or visual regression run is claimed for this subsequent change.

Trace: ../../specs/dashboard-ui.md and [dashboard-redesign.md](dashboard-redesign.md). Acceptance: functional and visual criteria have explicit evidence and limits; DOM snapshots are not browser screenshots.

Reviewed 2026-11-20. Evidence is synthetic only. No live GPT/audio calls were used for this UI review.

Before: [actual HTTP HTML](ui-before.html), [browser screenshot](ui-before.png). After: [actual HTTP HTML](ui-after.html), [dashboard screenshot](ui-after.png), [open agent panel](ui-panel.png), [exact 320px iframe screenshot](ui-mobile-320.png). The iframe method is necessary because installed Edge clamps a top-level narrow window to approximately 492 CSS px. ui-mobile.png is that wider diagnostic, not proof of 320px support.

| Criterion / function | Result | Evidence and limits |
| --- | --- | --- |
| UI-AC-01 defined palette and light surfaces | PASS for reviewed surfaces | ui-visual-tests.txt; ui-browser-review.json; desktop/panel screenshots. Browser checks target chart panels and emphasized KPI, including CSS specificity regressions |
| UI-AC-02 fixed typography and spacing | PASS for declared contract and measured body | ui-visual-tests.txt verifies fixed CSS values; browser verifies body 16px; screenshots show dashboard and panel. Not an exhaustive computed-style audit of every node |
| UI-AC-03 contrast | PASS for tested palette pairs and reviewed label/placeholder colors | WCAG luminance arithmetic in VisualSystemTests; ui-browser-review.json checks computed colors after a real screenshot exposed inherited low contrast. No independent accessibility certification |
| UI-AC-04 control states | PASS for CSS contract; manual interaction review remains limited | ui-visual-tests.txt, agent-widget-tests.txt. Existing native hover/focus/disabled/busy/pressed styles remain shared. Screenshots show keyboard focus; actual speech permission/error and print-dialog execution were not repeated |
| UI-AC-05 responsive minimum | PASS for exercised layouts | ui-browser-review.json includes exact 320 CSS px iframe, viewport/page widths, plus desktop and opened panel. Reduced motion is defined and statically checked. Not a cross-browser/device matrix |
| UI-AC-06 agent terminology | PASS for current source and rendered identifiers | agent-widget-tests.txt and VisualSystemTests. Historical evidence filenames and pre-change snapshots retain their historical identities |
| UI-AC-07 actual dashboard HTTP values | PASS | dashboard-check-current.txt: three scopes, fifteen independent KPI matches, exit 0. Checker route corrected from welcome page to /main only after dashboard-check-red.txt captured failure |
| UI-AC-08 synthetic notice before figures | PASS | test_synthetic_notice_precedes_content first failed (ui-synthetic-label-red.txt), then passed; actual after screenshot and browser probe confirm visible notice |
| Agent HTTP credential | PASS, deterministic/local transport | agent-credentials-green.txt: 13 tests. Includes missing/invalid configuration, rejected auth before dependencies, rotation, redaction and contract; no provider call |
| Existing dashboard regression suite | FAIL | dashboard-tests-current.txt: 12 tests, 2 failures, exit 1. Both occurred in baseline: regional figure inventory expectation and root-route dashboard expectation. Assertions/expected operands were not weakened |
| Complete application regression suite | FAIL | current-full-suite.txt: 342 tests, 8 failures and 1 error, exit 1. Same failing test identities as unrestricted baseline (331 tests). Not full acceptance |
| Native dialog emission and popup source behavior | PASS within exercised scope | agent-widget-tests.txt: 4 tests, exit 0; ui-browser-review.json confirms actual opened dialog. This is not full automated question/voice/print browser coverage |
| Charts, source query and approval semantics | PARTIAL | Actual KPI checker passes. Existing numerical dashboard inventory test fails; no complete chart/independent parity claim is made for this revision |
| Broader existing browser interaction script | FAIL / incomplete | agent-browser-tests.txt: python -B scripts/verify_bot_browser.py, exit 1 after installed Edge timed out at 55 seconds. No successful speech/print/fetch interaction result is claimed from this attempt; controlled snapshot probes are separate |

Commands and raw output: agent-credentials-red.txt (B2), agent-contract-red.txt (contract/message extension), ui-visual-red.txt and ui-legacy-color-red.txt (UI red evidence), agent-credentials-green.txt (B4), dashboard-tests-current.txt, dashboard-check-current.txt, agent-contract-tests.txt, agent-widget-tests.txt and current-full-suite.txt. An initial isolated UI test attempt had an import setup error; it was corrected before the retained behavioral red run. The initial sandbox full suite had temporary-directory permission errors; the unrestricted baseline is the comparison source.

The current source is not newly deployed or rolled back. Historical live-model and Docker evidence does not validate this authentication/UI revision. Held-out evaluation and final design sign-off remain in BACKLOG.md.

The final screenshot harness initially read the mobile iframe before its probe was populated and exited with JSONDecodeError. It was corrected to wait for child evidence; the retained ui-browser-review.json records all three completed runs. This was evidence-harness timing, not a passing application check.

Document artifact check: 28 named files exist, 49 local Markdown links resolve, both JSON contracts parse; exit 0. Content identities and serving-snapshot hash are in three-phase-artifacts.json. Python runtime for this pass: 3.15.1 on Windows. No Git identity is available because this workspace is not a Git repository. These checks prove file/link/JSON integrity, not correctness of analytical behavior.

Changed-file inventory by phase (shared files are listed where used):

- Phase A: docs/planning/BACKLOG.md, docs/planning/DECISIONS.md, specs/agent-workflow.md, docs/datasets.md, docs/evidence/openai-live.md, specs/security-and-logging.md (extended), eval/heldout-evaluation.md, docs/evidence/retrieval-evaluation.md and this ui-review.md. Eight new documents plus one extension.
- Phase B: specs/agent-credentials.md; tests/test_runtime_security.py; tests/test_http_integration.py (explicit client authentication setup); src/survey_agent/local_environment.py; src/survey_agent/api.py; src/survey_agent/chat_widget.py (safe admission messages); contracts/schema.json; contracts/openapi.json; .env.example; README.md. Added red/green credential and contract transcripts, and retained the intermediate full-suite failure rather than hiding it.
- Phase C: specs/dashboard-ui.md (extended); tests/test_dashboard.py; src/survey_agent/dashboard_view.py; src/survey_agent/chat_widget.py; src/survey_agent/cinema.py; tests/test_floating_bot.py and scripts/verify_bot_browser.py (matching agent identifiers; browser harness uses /main); scripts/check_dashboard.py; README.md; docs/demo-script.md and docs/evidence/floating-bot.md (prose terminology only). Added HTML/PNG before/after and panel/mobile evidence, browser JSON, red/green UI checks, current HTTP/dashboard/widget/contract/full-suite transcripts; dashboard-preview.html and dashboard-http.json refreshed by the existing checker.

No new package, frontend framework, external asset/service, metric definition, metric approval, source database edit or paid model call was introduced. Browser profile directories created for screenshots were removed. Filenames referring to historical evidence were preserved so existing links remain valid.


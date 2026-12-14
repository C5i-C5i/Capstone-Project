# Five-minute judge demo

## Before the panel

Run `python -B start.py --port 8000` and open http://127.0.0.1:8000/. Use the rotated local key for live chat. For a credential-free rehearsal, use `python -B start.py --offline --port 8000`; the guided examples work and are labeled as explicit plans, not AI interpretation. Never show a key or open the local `.env` on screen.

Select **Survey 1, September 2026, all regions**. The existing snapshot is intentionally frozen through September. Do not call it current November data. Current Docker Desktop cannot start; the local launcher is the verified route for this revision.

## 0:00 — Explain the value

“This synthetic prototype lets a survey team ask business questions without agreeing on a new formula every time. Each answer uses a data-owner-approved definition, and we can inspect exactly how it was calculated.”

Point to the prototype/synthetic labels, completion/satisfaction KPIs and the monthly trend. Click the floating **Ask your data** agent icon to open the assistant. Explain that the dashboard uses actual SQLite results even when chat is offline. The [data guide](data-guide.md) explains the four main tables and supporting lookups.

## 0:45 — One question, one traceable answer

Ask: **What was the completion rate for Survey 1 in September 2026?** Or select the clearly labeled **Completion example** during offline rehearsal.

Show the answer value and percent unit, approved meaning, date range and filters. Expand **SQL and calculation details** and show parameterized SQL, bound values and the snapshot. Explain: “The model proposes the metric and parameters. Code validates and runs the query; the model does not write this result number.”

Pending feedback appears while the popup waits for the server; answers stay in the popup. The selected dashboard filters accompany each independent question. Optional voice demo: click **Voice**, read/accept the browser-speech disclosure, grant microphone permission, dictate the synthetic question, review the transcript and click **Ask assistant**. If speech is unavailable, type instead. Close and reopen the bot to show that the current draft and page-memory transcript remain.

## 1:45 — Region and time comparisons

Ask: **Show satisfaction mean by region for Survey 1 in September 2026.** The grouped answer shows a visible chart and exact result table before advanced SQL. Its figures come from the same bundle as the query evidence. **Print / save answer** prints that same result without recalculating it.

Then ask: **Compare completion rate for Survey 1 in September 2026 against August 2026.** Inspect the observed difference, baseline/current operands and approval lineage. Rate differences are percentage points, not causal contribution or relative percent growth. Guided regional and comparison controls provide deterministic rehearsals of the same calculation path.

## 3:00 — Trustworthy limits

Ask: **What caused the satisfaction score to change?** Expect a refusal of causal attribution, with a suggestion to ask for descriptive comparisons. The guided refusal is a predetermined rehearsal and is labeled **No model call**; only an actual live question demonstrates GPT interpretation.

For clarification, clear the scope context and ask an incomplete question, such as one lacking a period. For data outside coverage, select an invalid URL month and show the validation state; the app does not silently choose another month. Automated tests separately exercise valid empty cohorts: counts can be zero, rates/means become **No data**.

## 4:00 — Evidence, without overstating it

Open [current verification](evidence/judge-readiness.md). Show the deterministic frozen evaluation, five separate live smoke cases and the archive exclusions. A historical real Docker rollback exists, but Docker is unavailable for this current revision. No GitHub required-check enforcement or blocked merge has been demonstrated, and no current p95 is claimed from five requests.

Close with: “The demo shows consistent calculations and inspectable limits. Full production readiness, the 100-request live acceptance workload and GitHub merge enforcement remain separate acceptance work.”

## Reproduce the checks

Use the tested commands in [README](../README.md). The `--live` verifier makes five model requests after key rotation. The safe archive command writes `dist/capstone-demo.zip` from an explicit file policy and excludes local secrets and operational output. Do not manually ZIP the entire workspace.

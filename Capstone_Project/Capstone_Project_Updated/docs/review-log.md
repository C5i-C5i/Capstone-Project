# Codex review log

## 2026-12-14 — Capstone readiness and presentation update

**Scope:** Static review of the supplied project snapshot; update repository instructions and documentation; add the architecture, capstone gap review, presentation run-of-show and brand assets. Create a six-slide native presentation. No application code, metric definitions, approval records, tests or evaluation results were changed.

### Files updated or added

- Updated `AGENTS.md`, `README.md`, `docs/architecture.md`, `docs/planning/BRD.md`, `docs/planning/SRS.md`, `docs/planning/project-plan.md`, and `docs/planning/traceability-matrix.md`.
- Added `docs/capstone-readiness.md`, `docs/presentation-run-of-show.md`, and this review log.
- Added supplied C5i logo assets and generated cover art under `assets/brand/`.
- Created the native six-slide “AI-Powered Data Agent — Capstone Review” presentation in ChatGPT Spaces. Speaker cues and source lists are in slide notes.

### Review findings

1. The uploaded source archive contained `src/survey_agent/.env` with a provider credential. Its value was not printed or copied. The file is excluded from the clean working copy; revoke the credential before a live run.
2. The latest retained full regression result is 342 tests with 8 failures and 1 error. The earlier deterministic pass is historical and does not supersede that result.
3. The project has a deterministic evaluation and a five-case live smoke record, but no complete live benchmark, p95 result, quantified baseline or cost/usage report.
4. GitHub Actions configuration exists, but effective required-branch rules and a real blocked-merge demonstration are absent.
5. Rollback evidence is dated November 6, 2026; no current-source non-production deployment or rollback run is established by the supplied snapshot.
6. The supplied files do not include a current automated security-scan report, Codex Security triage, or complete team runbook. These remain open evidence tasks.
7. Historical planning documents still describe Step 2 and planned tests; they now identify themselves as historical and link to the current readiness review.

### Checks performed for this review

- Inspected the source tree, architecture, README, `AGENTS.md`, planning package, CI workflow, security spec, current full-suite output, deterministic evaluation summary, delivery summary, live smoke record, rollback record and secret-handling examples.
- Inspected the six rendered slides individually and as a montage; adjusted a misleading red marker on the read-only control and re-rendered it.
- Confirmed the clean working copy excludes local `.env`, virtual environments, compiled cache, runtime state and the stale generated ZIP.
- No tests, live model calls, security scanners, CI jobs, GitHub configuration or deployment commands were run as part of this review. The cited test/evaluation results retain their original dates and were not rerun.
- This folder has no Git repository metadata or remote, so no commit diff or clean-clone build can be reported. No separate Codex Security scanner run is claimed.

### Disposition

Documentation and presentation work is complete. The source credential exposure, later regression failures and all acceptance evidence gaps remain open; see [capstone readiness](capstone-readiness.md). The presentation labels those gaps instead of claiming acceptance.


## 2026-12-14 — Presentation pack and welcome-page theme

- Changed `src/survey_agent/cinema.py`: the welcome page no longer applies the light override and renders its purple theme; the `/main` workspace is untouched. The old override is kept as `LEGACY_LIGHT_WELCOME_STYLE` (unused).
- Added `presentation/`: six-slide deck (.pptx and .pdf with speaker notes and timings), and a separate one-page summary of architecture, trade-offs and limitations.
- Checks: full suite run before and after the change on the same Python 3.13 environment: 381 tests, 9 failures, 5 errors both times with the identical failing-test list, so the change added no failures. The failing tests were not edited. Welcome page rendered and inspected in Chromium. No live model call, scan or deployment was run.

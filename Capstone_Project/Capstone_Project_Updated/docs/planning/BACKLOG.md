# Open work

Trace: project-plan.md milestones and D-01–D-08. Acceptance: each unresolved item names its blocked step and decision; historical evidence is not current acceptance. Proof: project-plan.md, ../../specs/evaluation-and-ci.md and ../evidence/README.md.

| Item | Blocks | Decision | Status |
| --- | --- | --- | --- |
| Demonstrate effective GitHub required check and blocked merge with actual access | 8 | D-06 | Open; a local red test is insufficient |
| Repeat Docker deployment/rollback for this changed application | 9 | D-07 | Historical evidence exists; current changes unverified |
| Freeze a new held-out natural-language set before any tuning, obtain independent expected-answer review and add a dedicated runner | 8 | D-13 | Open; existing questions are development cases |
| Approve whether caching is useful before designing it | Future enhancement | D-14 | No result cache benchmark is claimed |
| Review light palette and decide whether dark mode should become a separate feature | UI review | D-11 | Light mode selected for this pass; dark mode deferred |
| Confirm exact historical approver/date for decisions whose source only records role or draft | Final delivery | D-01–D-08 | Do not invent approval history |
| Resolve baseline dashboard/presentation regression failures without weakening numerical oracles | Final acceptance | D-15 | 8 failures and 1 error before changes; same identities in current-full-suite.txt |
| Exercise native browser authentication challenge, voice permissions and print dialog end to end | UI review | D-10 | Local HTTP auth and actual panel rendering verified; full interactive browser flow remains unverified |

No result caching layer was identified in src/survey_agent. No cache speedup is reported. Test-fixture byte/template reuse is test infrastructure, not a serving-result cache.

There is a small existing functools.lru_cache(maxsize=1) in validation.py for loading the contract schema. It is schema memoization, not analytical result/intent caching. It was not benchmarked or changed.

The held-out runner would require files beyond Phase A's explicit document-only list and independent reference review. It was not silently created in another phase. Existing development evaluation remains available; held-out acceptance is unmet.


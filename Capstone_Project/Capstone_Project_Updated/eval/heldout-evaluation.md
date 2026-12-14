# Held-out evaluation status

Trace: ../specs/evaluation-and-ci.md and ../tests/fixtures/expected_answers.json. Acceptance HOLD-AC-01: separately frozen questions, disjoint IDs and normalized text from questions.json, independent expected operands and review, named reproducible runner, explicit measured pass/fail. Current result: NOT RUN / acceptance unmet.

The existing tests/fixtures/questions.json and expected_answers.json are development/reference cases, not a demonstrated held-out set. No retained evidence establishes a separate untouched question inventory. Calling them held-out would fabricate independence.

Existing reproducible runner: python -B eval/run.py (development evaluation only; it is not a held-out runner). A dedicated held-out runner and frozen independent set remain BACKLOG D-13. No compiler/model tuning was performed against a new set during this pass. No held-out pass rate is claimed.

A future run must freeze content hashes before tuning, reject overlap by IDs and normalized question text, use independently reviewed expectations, retain every case and exit nonzero for failures/missing mandatory cases. This document records the gap rather than substituting a plan for execution.


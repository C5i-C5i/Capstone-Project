---
name: capstone-test-first
description: Develop this capstone through approved contracts, independently verified failing tests and module-by-module implementation with honest full-suite reporting.
---

# Capstone test-first work

Read root AGENTS.md and the relevant approved specs/contracts. Verify the current step and allowed files before editing. Contracts and their tests belong to Step 5; behavior fixtures/failing tests to Step 6; implementation to Step 7. Do not move code earlier to make a test run look successful.

Derive cases from numbered acceptance criteria and retain requirement -> criterion -> executable test -> metric links. Use independently computed expected values, not production compiler output. Have the designated data owner review metric semantics and reference answers; general project approval is not that review.

The verified set needs at least 40 answerable questions, 15 must-refuse questions and 25 planted bad SQL statements, plus separate clarification, valid-query, chart and report cases. Include approved period/segment movement questions as answerable cases and causal requests as refusals. Test every plotted/reported number against source SQL and independently checked expectations.

Run the new tests before implementation and show actual failure output. Fail on missing behavior through a runnable test boundary; distinguish setup/import/fixture errors from meaningful expected red assertions. Do not claim a broken collector demonstrates a behavioral failure.

In Step 7 implement one module at a time. Run its relevant tests and the full suite after each module. Implemented-module tests must pass; disclose remaining future-module failures, as accepted in Step 2. All required tests must pass by Step 7 exit. Never skip, xfail, weaken a test, or copy production answers into the oracle to hide missing behavior.

Keep stubbed model tests and live-model checks separate. A stub cannot prove actual GPT interpretation, latency or cost. Do not install a test framework or package without approval; prefer approved tools and built-in facilities where sufficient.

For each run report command, output, exit status, counts, what the tests prove and remaining limits. Stop for user approval at the active step boundary.

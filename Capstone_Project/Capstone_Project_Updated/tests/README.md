# Test-first baseline: Step 6

Status: Step 6 review draft. Step 5 is approved; no application implementation is authorized yet. All fixture records and examples are fictional. No new dependency is used.

## What is frozen

The [fixture inventory](fixtures/questions.json) contains exactly 40 distinct answerable questions, 18 wholly must-refuse questions and five separate clarification questions. [Expected answers](fixtures/expected_answers.json) contain explicit integer operands, exact rendered values, scope, dimensions and definition versions. [SQL cases](fixtures/sql_cases.json) contain 35 distinct planted bad statements and five positive controls covering the five base metrics. [View cases](fixtures/view_cases.json) cover each of the five base metrics across scalar, grouped, monthly trend, period change and segment change views: 25 chart cases and the same 25 report cases.

The [synthetic microfixture](fixtures/synthetic_survey.json) has 30 invitations, 24 responses and 71 answer rows. It is deliberately small enough for hand checking and does not satisfy or replace the >=500-row generated baseline. Generator tests separately require 800 participants, 2,400 invitations, 1,800 responses (1,200 completed/600 partial), and >=3,600 answers. No seeded production generator or permanent SQLite database has been created in Step 6.

The user is the data owner. [REFERENCE_REVIEW.md](REFERENCE_REVIEW.md) is the concrete numerical review package. Its [manifest](fixtures/reference_manifest.json) remains pending_explicit_review until the user explicitly approves that exact digest/reference set. Step approval, an artificial unit-test registry, and contract examples are not executable catalog approvals. No owner signature, approval timestamp or catalog approval event is invented here.

## Independent computation

[reference_oracle.py](reference_oracle.py) iterates directly over frozen records. It imports no production code, SQL engine, query compiler, renderer or contract example results. Ratios use exact Fraction values; HALF_UP display rounding is implemented by integer quotient/remainder arithmetic independently of production Decimal logic. [Hand checks](fixtures/hand_checks.json) enumerate invitation/score IDs and totals for six aggregate scopes, plus two deliberately sensitive change calculations.

[test_reference.py](test_reference.py) recomputes all frozen expectations, compares hand totals and source SQL, validates the inventory/relationships, and detects deliberately wrong eligibility/join reference queries. Its pass proves the fixture/oracle checks agree, not that the production compiler works or that the owner approved the answers. Mutation of a real production compiler must still be demonstrated after that compiler exists; no absent implementation is claimed mutation-tested now.

[behavior_support.py](behavior_support.py) loads a fixed hand-authored microfixture into temporary SQLite with declared keys and constraints. Its seed=0 metadata marks the fixture identity; no random baseline algorithm is implemented there. It also executes a separately authored source query. Behavior accuracy checks require all three to agree: frozen record arithmetic, actual emitted source SQL executed on an independent read-only connection, and the application's advertised figures/operand rows. This avoids making a production query its own only oracle.

## Runnable red boundary

No production files or placeholder implementations are added under src/. invoke() looks for a real callable in src/survey_agent/{module}.py. If that capability is absent, it returns a test-owned MissingBehavior observation; observed() fails with an explicit assertion naming the missing behavior. It never supplies a successful fake answer, guard decision or report. If an existing module has a broken dependency/import or throws unexpectedly, the error is not concealed.

This makes all tests discoverable and distinguishes expected missing-functionality failures from collector/fixture errors. The current red tests stop at the missing-capability assertion; they do not yet demonstrate incorrect numerical output, a guard bypass or a live-model failure. Once the capability exists the same test continues into the numerical/security assertions without skips or altered expectations.

Module call boundaries are private test integration interfaces, not new public HTTP routes. These names document what the later implementation must expose; none is an implementation in this step:

| Module boundary | Expected observable behavior |
| --- | --- |
| generator.generate(output_path, seed, reference_date) | Creates the real seeded baseline at a new output path; returns metadata. Never overwrites active/existing output. |
| knowledge.build(definitions, output_dir), approve(catalog, metric_id, version, owner, expected_digest, confirmed), resolve(catalog, metric_id, version), revoke(catalog, metric_id, version, owner, reason) | Builds draft exact-version catalog; explicit approval/revocation and immutable digest checks; invalid or unapproved resolution raises ValueError. The approve CLI remains a separate Step 7 delivery obligation. |
| sql_guard.validate(connection, sql, parameters, plan, registry), execute(..., limits optional) | Validation returns allowed/reason; execution returns answer rows or refusal/operational_error without denied analytical stepping. Fixed SQL controls are test inputs, never public user SQL authority. |
| compiler.compute(connection, metric_id, parameters, registry) | Real ResultBundle with declared query/bind/approval/snapshot lineage and correct independent values. |
| qa.answer(question, model, connection, registry) | Real contract-compliant answer, refusal, clarification or operational_error; no result numbers from the model. |
| charts.build(connection, registry, metric_id, parameters) | bundle and html; every accessible metric-table row carries data-figure-id so values can be checked independently of SQL text. |
| reports.generate(connection, registry, metric_id, parameters, report_period, output_dir, now) | manifest, provenance, html and persisted manifest_path; report_period is the prior calendar month. Trend/baseline context may span earlier covered months while the report itself stays monthly. |
| reports.run_due(connection, registry, config, output_dir, now) | published list, duplicates count and failures list; injected UTC clock, pinned definitions, no model calls. |
| api.handle(method, path, body, headers, connection, registry, model) | status/body/headers for the real handler. This is not a running HTTP server or network integration test. |
| ui.render(response) | Synthetic-labeled escaped HTML with separate clarification/refusal presentation. |

ScriptedModel is an intent/proposal double only. It supplies the expected metric and typed parameters or a refusal/clarification action, never a numerical result or SQL. These QA tests prove orchestration against a known proposal once implemented; they cannot prove GPT comprehension, live refusal routing, live exactness or latency. The same frozen questions are reserved for the later live evaluation. Unit fixture registries are clearly marked fixture_only and confined to tests; they must never become a production approval bypass. Production knowledge controls have separate failing tests.

## Test groups, traceability and proof limits

| Test file / case IDs | Spec criteria / planned groups | What passing would prove |
| --- | --- | --- |
| test_reference.py | DATA-AC-04; KNOW-AC-03/04/05; EVAL-AC-01/02; T-01, T-03, T-09, T-16, T-17 | Inventory, relationships, frozen independent arithmetic, hand checks and reference-SQL agreement. No production behavior or owner approval. |
| test_behavior_questions.py, CompilerQuestionTests Q01-Q40 | KNOW-AC-03/04/05/06/07; SQL-AC-05; T-06, T-08, T-09, T-12 | Compiler results and emitted source queries match exact independently computed operands and values, including joins, empty/missing data and unrounded changes. |
| test_behavior_questions.py, QAQuestionTests Q01-Q40/R01-R18/C01-C05 | QA-AC-02/03/04/05; T-09, T-10, T-11, T-12 | Real QA orchestration uses code results/provenance with a scripted intent, separates refusal/clarification, and avoids SQL for nonanswers. |
| test_behavior_questions.py, QABoundaryTests | QA-AC-01/08; KNOW-AC-02; T-04, T-05 | Injected result/SQL fields, draft metrics, unavailable model and out-of-coverage requests fail safely without numerical fallback or hidden retry. |
| test_behavior_sql.py, SQL01-SQL35 and VALID01-VALID05 | SQL-AC-01/02/04/05/07; T-06, T-07, T-08, T-17 | Real guard/executor catch planted statements before stepping, leave snapshots unchanged and accept valid controls with correct operands. |
| test_behavior_sql.py, remaining boundary cases | SQL-AC-01/03/06/07; T-07, T-08 | Parameter/approval/deadline controls. The separately passing fixture-read-only prerequisite proves only the test connection, not production connection setup or all defense-in-depth cases. |
| test_behavior_views.py, ChartAccuracyTests VIEW01-VIEW25 | VIEW-AC-01/02/03/07/08; T-10, T-12, T-13, T-15 | Every chart's figures and accessible table values match actual source SQL and independent values with complete provenance. |
| test_behavior_views.py, ReportAccuracyTests VIEW01-VIEW25 | VIEW-AC-01/03/07/08; T-10, T-12, T-13 | Every report figure, manifest, persisted artifact and sidecar/HTML hash is consistent with exact source results and monthly report identity. |
| test_behavior_views.py, ReportJobTests | VIEW-AC-04/05/06; T-14 | UTC scheduling, previous-month coverage, duplicate suppression, revoked definitions and output failures do not publish partial success. |
| test_behavior_modules.py, GeneratorTests | DATA-AC-01/02/03/05/06; T-01, T-02 | Actual seeded baseline sizes, reproducibility, constraints, synthetic metadata, date bounds and overwrite refusal. |
| test_behavior_modules.py, KnowledgeTests | KNOW-AC-01/02/08; T-03, T-04 | Complete draft build, explicit digest-bound approval, confirmation, immutability and revocation. No operator identity authentication claim. |
| test_behavior_modules.py, APIBehaviorTests/UIBehaviorTests | QA-AC-06/07; SEC-AC-06; T-15 | Handler request/status/header boundaries, no public write/approval routes, traversal/origin rejection and escaped synthetic UI. |
| Existing test_contracts.py/test_contract_validator.py | Step 5 contract mappings in contracts/README.md | Consumer shape/status/provenance checks and bounded test-checker behavior; no provider integration. |

The groups provide partial proving coverage, not proof that every clause of all 61 acceptance criteria has a complete executable test yet. Real HTTP transport, full SQL defense-in-depth/resource probes, concurrency/stale-worker recovery, logging/retention, live GPT, measured evaluation/CI enforcement and Docker rollback still need their authorized integration/evidence checks. This limitation must not be replaced with a claim that the complete SRS has been verified. Tests here do not create the Step 8 evaluation script.

## Commands and red-stage acceptance

Reference checks:

```powershell
python -B -m unittest discover -s tests -p 'test_reference.py' -v
```

Behavior tests (expected failures before implementation):

```powershell
python -B -m unittest discover -s tests -p 'test_behavior*.py'
```

Full available suite (must show remaining failures):

```powershell
python -B -m unittest discover -s tests -p 'test_*.py'
```

Tests use TemporaryDirectory for isolated synthetic databases and clean only their own generated paths. Windows sandbox access to the user temporary directory may require the tool's approval flow; that is an environment restriction, not an expected red assertion. Fix fixture/setup errors before treating a run as the red baseline. Use -B to avoid creating bytecode artifacts in this repository.

Actual counts/output and exit status are supplied at the review gate, without claiming expected failures passed. Stop after Step 6 for explicit approval of this step and the frozen reference manifest. Implementation and actual catalog approve-command events remain Step 7 work.

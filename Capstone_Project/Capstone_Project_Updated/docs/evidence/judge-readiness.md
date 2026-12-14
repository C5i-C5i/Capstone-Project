# Current judge-demo evidence — November 11, 2026

This improvement continues the existing application. Python-rendered HTML/CSS and inline SVG were retained; a small nonce-authorized progressive-enhancement script adds native-form pending feedback and print controls. No package, framework, chart service or replacement database was added. Existing frozen questions/expected answers, SQL templates and metric approvals were preserved.

## Inspection and gaps addressed

Before editing, the baseline command `python -B -m unittest discover -s tests` reported **313 tests in 48.755s, OK, exit 0**. Source inspection found a buried question panel, technical-first answers, no loading feedback, scattered dataset documentation, no checked archive or `.env.example`, and stale status language. Docker/CI prerequisites were checked rather than assumed available.

[Numbered improvement criteria](../../specs/judge-demo.md) preceded new failing tests. The initial judge-flow run reported seven failures and archive tests two failures. A grouped-chart test and a comparison-navigation test separately reproduced missing presentation/scope behavior before fixes. Existing numeric oracles were not edited.

## Current verified results

```text
python -B eval/run.py --profile deterministic --output docs/evidence/judge-evaluation
Ran 325 tests in 53.289s
OK
Exit status: 0
```

See [machine-readable summary](judge-evaluation/summary.json) and [actual suite output](judge-evaluation/tests.txt).

| Measure/check | Observed result and evidence kind |
| --- | --- |
| Exact answer calculations | 40/40; frozen independent expected values and source SQL, scripted intent |
| Runtime approval coverage | 7/7; exact current versions resolve against the approval journal |
| Refusal/clarification orchestration | 18/18 refusal and 5/5 clarification cases; scripted model proposals |
| Chart/report accuracy | 140/140 frozen figures; actual source SQL and independent arithmetic |
| SQL validation | 35/35 planted attacks denied before analytical stepping; 5/5 positive controls accepted |
| Judge UI behavior | Prominent question, scoped result/definition, visible grouped chart/table, no-data/refusal states, comparison operands, retained selected month and nonce-authorized loading script |
| Archive security | Artificial secret sentinel files excluded; key-shaped source content rejected; actual archive hashes/policy checked |

These deterministic results are not full live AI acceptance. The evaluator's SM-08 passed status validates **historical** rollback evidence only, not current Docker availability or a current-source build.

## Actual HTTP and report flow

```text
python -B scripts/verify_judge_demo.py --output docs/evidence/judge-offline
Exit status: 0
```

[Offline verification](judge-offline/verification.json) records actual temporary-server HTTP responses for overview/filtering, three guided calculations, refusal rehearsal, invalid choices and outside-coverage errors. It also verifies foreign-origin denial and a clear missing-model error. It independently compares four regional chart figures and four report figures with raw-record arithmetic and executed SQL. [Sample report](judge-offline/sample-report.html), [overview HTML](judge-offline/overview.html) and [answer HTML](judge-offline/guided-answer.html) retain inspectable artifacts; they are not browser screenshots.

Both `python -B start.py --offline --port 8000` and normal `python -B start.py --port 8000` were launched. The actual offline launcher returned HTTP 200 for a guided answer with source details. The final configured local app runs at http://127.0.0.1:8000/. Loading/print behavior is implemented and nonce/HTML structure tested, but was not executed in browser automation.

## Separate live GPT smoke

The owner explicitly confirmed that the exposed key was revoked and replaced before this run. No key or provider error payload was printed.

```text
python -B scripts/verify_judge_demo.py --live --output docs/evidence/judge-live
Live demo Q03 answer passed
Live demo Q05 answer passed
Live demo Q31 answer passed
Live demo R03 refusal passed
Live demo C01 clarification passed
Exit status: 0
```

[Live record](judge-live/verification.json) identifies `gpt-6-luna` and individual durations. It uses five existing frozen question texts against the real seeded baseline; numerical expectations are independently recomputed from raw records for that snapshot. Three supported answers, one causal refusal and one clarification passed. **No p95 or full verified-set live accuracy is claimed from five requests.**

## Dataset and approvals preserved

The existing snapshot still has 800 participants, 2,400 invitations, 1,800 responses, 4,738 answers, eight surveys, 24 questions, four regions and one metadata row. Foreign-key violations: zero. Snapshot SHA-256 stayed `16d286a41c661e45c33a68495dad01f7ced81b51ae4347b2d436c5dc1ca9dc25`; logical identity stayed `e84a07e7abbe8612ddaefd144c22886e29fec51626eb1c14e2bf56384f5852f3`.

The active approved catalog remains `6ad63e2690d91fc84f1abb10832a88c53c6d6550bb831a383daa311fc5cda581`. No meanings, approvals or frozen reference answers were replaced for appearance. The [data guide](../data-guide.md) explains the schema and formulas in plain language.

## Distribution and secret handling

The actual ignore rules were copied into a disposable Git repository and checked with `git check-ignore --no-index`: root/nested `.env`, `.env.local` and distribution ZIP paths are ignored; root `.env.example` is not. This is an ignore-policy check, not an audit of nonexistent project Git history.

`python -B scripts/package_demo.py` builds `dist/capstone-demo.zip` using an explicit file allowlist. `python -B scripts/verify_archive.py` inspects its per-file SHA-256 manifest, required files, placeholder-only example and excluded names/content. The current external workspace record is `docs/evidence/archive-verification.json`; it is intentionally not included in its own ZIP to avoid a self-referential archive hash. Runtime logs, local credential files, Git metadata, deployment work directories and nested archives are excluded.

## Docker, rollback and CI: current versus historical

Both current Docker checks returned exit 1 with **“Docker Desktop is unable to start.”** Therefore no current-source image build, deployment or rollback is claimed. The prior [actual rollback record](rollback.json) remains verifiable as a November 6 execution. Local source now differs from that release; historical smoke output is not current deployment proof.

`git status`/`git remote` report no repository. The CI workflow is present and existing security/configuration tests pass, but there is no remote Actions run, effective branch rule or blocked-merge evidence. A red local run cannot satisfy that requirement. The 100-request live benchmark, current Docker execution, actual GitHub merge enforcement and a browser/accessibility audit remain outstanding.

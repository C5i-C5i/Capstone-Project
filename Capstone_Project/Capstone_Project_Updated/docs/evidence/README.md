# Observed evidence — November 6, 2026

**For the current November 11 revision, use [judge-readiness.md](judge-readiness.md).** This page and the records below are historical; they do not establish current Docker availability, current-source deployment or completion of live acceptance.

This page retains the initial implementation checks. For the later BI dashboard replacement, 308-test run and current deployment, see [dashboard redesign evidence](dashboard-redesign.md). The initial rollback record is preserved in [rollback-initial.json](rollback-initial.json); [rollback.json](rollback.json) now contains the actual dashboard deployment and rollback.

These are actual local results, not full capstone acceptance. Planning approvals and exact runtime owner approval are recorded in the conversation. Runtime approval events are in [the journal](../../knowledge/catalog/events.jsonl); frozen reference approval is [separate](../../knowledge/reference-approval.json).

## Test-first and regression checks

Before delivery implementation, evaluator/CI/Docker tests failed on missing files. The first UI run also had an import setup error; correcting that setup produced the intended missing-layout failure. Four initial delivery checks subsequently passed. A new report revision test failed with `AssertionError: 1 != 2`, then passed after explicit revisions were implemented. Existing frozen reference values were not changed.

The actual deterministic command was:

```text
python -B eval/run.py --profile deterministic
Ran 301 tests in 38.479s
OK
Exit status: 0
```

The evaluator itself runs the full unittest suite. Its output and summary are retained locally under `eval/artifacts/latest/` and copied into this evidence directory. The real loopback HTTP regression separately reported `Ran 1 test in 2.045s`, `OK`, exit 0. It checks the page/form/report panel, missing-model HTTP 503 and invalid SQL-field HTTP 400 through an actual temporary server.

| Measure | Observed result | Scope |
| --- | --- | --- |
| SM-01 | 40/40 exact | Independent frozen operands and source SQL; scripted intent |
| SM-02 | 7/7 approved | Exact owner-approved runtime versions/current journal |
| SM-03 | 18/18 refusals; 5/5 clarifications | Scripted intent; no live model claim |
| SM-04 | 140/140 figures | Chart/report cases, independent values, HTML and SQL provenance |
| SM-05 | 35/35 bad statements caught; 5/5 positive controls | Real guard/executor, denied stepping and snapshot integrity |
| SM-06 | Not run | Replacement key/model configuration unavailable |
| SM-07 | Not demonstrated | No configured GitHub repository/authentication |
| SM-08 | Demonstrated | Actual local Docker A → B → A, health, independent smoke and duplicate prevention |

## Actual Docker rollback

Command: `python -B scripts/deploy_demo.py` (exit 0). Docker Desktop engine 29.9.2/linux-amd64 ran the application using an official Python 3.14.0 image pinned to digest `d13fa0424035d290decef3d575cea23d1b7d5952cdf429df8f5542c71e961576`.

```text
Verified stage 1 capstone-a sha256:792e00b4af272b7ee880164efa4d44bc45282d23bb1ad306f7bdc04efa6c28db
Verified stage 2 capstone-b sha256:1794bd76ba270fb767f5df5b8c67751f2bff11d9c661ae490810629126a43f71
Verified stage 3 capstone-a sha256:792e00b4af272b7ee880164efa4d44bc45282d23bb1ad306f7bdc04efa6c28db
Rollback demonstrated: docs/evidence/rollback.json
```

[Machine-readable rollback evidence](rollback.json) includes actual command outputs/exits, container/image identities, health JSON, read-only/non-root restrictions, source SQL smoke results, restored snapshot/catalog identities, duplicate report checks and measured transitions. It does not contain environment values. Model configuration was absent, so chat readiness correctly remained not_ready even though deterministic container health passed.

## Acceptance boundaries

The workflow exists but no GitHub Actions run, branch protection or blocked merge has been demonstrated. Full delivery evaluation must fail until those records and the live workload pass. [Limitations](../limitations.md) and the [demo script](../demo-script.md) identify the remaining prerequisites. The evaluator's deterministic profile intentionally does not require live/external measures; it must never be presented as final acceptance.

The final actual command `python -B eval/run.py --profile delivery --output eval/artifacts/delivery` ran `301 tests in 35.663s`, `OK`, then exited **1** because live evaluation and blocked-merge evidence were unavailable. [Delivery summary](delivery-summary.json) and [test output](delivery-tests.txt) retain this result. [Deterministic summary](deterministic-summary.json) and [test output](deterministic-tests.txt) retain the separate successful local profile. `python -B scripts/verify_delivery.py` exited 0 after checking documentation links, six frozen file hashes and actual rollback evidence.

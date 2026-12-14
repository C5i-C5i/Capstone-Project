# BI dashboard redesign

The user authorized a complete UI and analytics-dashboard redesign. [Numbered criteria](../../specs/dashboard-ui.md) preceded [seven failing dashboard tests](../../tests/test_dashboard.py). The baseline ran seven tests and reported 11 failures including subtests. An empty-data test initially named the wrong survey; direct independent record iteration identified Survey 2/west as the empty cohort before implementation.

The new layout uses a compact navigation rail, report tabs, five KPI cards, monthly completion trend, regional completion bars, regional performance table, filter pane and scoped question panel. The product identity is AI-Powered Data Agent. Synthetic data and source provenance remain visible; setup information is collapsed. No new package, framework, browser automation tool or external asset was added.

Dashboard plans call the existing compiler and merge its bundles. They do not introduce alternative SQL or metric calculations. Survey, region and UTC reporting month apply to every selected-month figure; the trend uses the same survey/region and up to six fully covered months. Every figure resolves in the consolidated definitions/source-data/SQL section. Revocation suppresses the dashboard instead of publishing partial values. Chat receives typed scope context from the current filters.

Actual targeted check:

```text
python -B -m unittest discover -s tests -p test_dashboard.py -v
Ran 7 tests in 3.507s
OK
Exit status: 0
```

After strengthening the expected inventory independently of production plans, the final full-suite/frozen evaluation reported:

```text
python -B eval/run.py --profile deterministic --output eval/artifacts/dashboard
Ran 308 tests in 45.850s
OK
Exit status: 0
```

[Evaluation summary](dashboard-summary.json) and [actual test output](dashboard-tests.txt) retain this result. The existing 40/40 exact answers, 18/18 scripted refusals, 5/5 clarifications, 140/140 chart/report figures, 35/35 denied SQL attacks and 5/5 positive controls still pass. Runtime approvals cover seven versions. Live model interpretation and GitHub blocked-merge evidence remain unavailable.

Actual deployment was repeated through `python -B scripts/deploy_demo.py` (exit 0), retaining [new A/B/A evidence](rollback.json). New A image: `sha256:a38fbfd5be45bed0bbba3a2d9cc3723f8f8f2f82bcc047fe4b6f4e6db433397e`; B: `sha256:ac4f2266983c73c841d142f82e092d31f70f821552508b3c22c64eb9624e544d`; restored A equals the first identity. The initial demonstration is preserved separately in [historical evidence](rollback-initial.json).

```text
python -B scripts/check_dashboard.py
Actual HTTP dashboard: 3/3 scopes; 15/15 KPI values match independent records; charts and branding present.
Exit status: 0
```

[HTTP evidence](dashboard-http.json) records actual responses for all-surveys September, Survey 1 September, and Survey 1/north August. Expected values come from direct record iteration through the independent oracle. [Served HTML](dashboard-preview.html) is retained for inspection. This is HTTP/HTML/SVG verification, not a browser screenshot or pixel-layout audit. The running dashboard is at http://127.0.0.1:8765.

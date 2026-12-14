# SP-04: QA agent, API behavior and minimal UI

Status: Step 4 draft; awaiting approval.  
Date: 2026-11-06.  
Authority: [SRS](../docs/planning/SRS.md), SR-05 through SR-12 and SR-15. Measures: SM-01, SM-03 and SM-04.

## 1. Model role and deterministic execution

The GPT model proposes only metric identifiers and permitted parameters: scope, periods, grouping and requested approved descriptive view. Dates, survey IDs and enum choices are parameters; "the model never writes a number" prohibits analytical result values, not typed numeric IDs/date parameters. Any answer/result/value/SQL field is invalid model output, even if the supplied number happens to be correct. Only code selects approved catalog versions and computes/renders results. No model call follows query execution; numerical narration uses deterministic text templates.

Use a strict structured proposal with one action: propose_metric, clarify or refuse. Proposal schema has a closed field set and explicit typed parameters; clarify/refuse choose server-owned missing-field/reason enums, not arbitrary prose to be displayed. Step 5 defines actual JSON Schema/OpenAPI. Catalog/model/request text is untrusted. No SQL, raw database rows, previous result numbers or secret values are sent to the model. Necessary synthetic metric descriptions and allowed scope labels suffice; no RAG is needed.

The model/configuration is explicit deployment configuration, recorded for live evaluation, not selected silently or hardcoded in this spec. Integration must use authorized GPT API and standard-library networking unless the user separately approves a client package. Missing key/model setting produces an operational_error without SQL or fallback fabricated answers. No live call occurs in Step 4. Subsequent live evaluation requires available credentials and an explicitly selected configuration.

## 2. Request flow

The API accepts natural-language question plus optional explicit structured context, not SQL or arbitrary template names. Limit body to 16 KiB UTF-8 and question to 2,000 characters. Resolve a request ID and pin the published data snapshot and immutable approved catalog manifest. Model output is schema-checked; code resolves each metric, validates scope and approvals, compiles, guards and executes it through [SP-02](knowledge-layer.md) and [SP-03](sql-validation.md). Count/sum operands feed the deterministic result builder. Recheck active approvals before publishing results.

Reject invalid/unknown request fields at the API boundary with a validation error and no model/SQL call. Reject model-invalid proposals as operational_error/model_output_invalid, with no SQL and no silent retry. A single model request uses the remaining 30-second total deadline; no automatic retry or hidden extra paid call is permitted in v1. The caller may explicitly retry a failed request as a new request. The 5-second query budget and total row/payload limits still apply. Batch/report calculations operate from configured approved plans without model calls.

## 3. Outcomes

| Outcome | Condition and observable behavior |
| --- | --- |
| answer | Approved, unambiguous supported scope executes successfully. All numbers and no-data cells are rendered by code, with lineage; an empty valid ratio is an answer containing null/no_data, not an invented zero or a refusal. |
| clarification | A supported interpretation needs survey/all-surveys, dates/baseline, metric meaning or permitted dimension selection. Return named missing fields/choices without analytical execution. Never silently assume the previous month or "all surveys" for chat. |
| refusal | unsupported_metric, unapproved_definition, unsupported_data, unsupported_dimension, write_request, causal_claim, forecasting or unsupported_scope. No number for the refused part, and no analytical execution for a wholly refused request. |
| operational_error | Model/network/key/configuration failure, invalid model output, query interruption, integrity error, logging failure or unavailable dependency. No result numbers or partial successful report are returned. Do not count this as a correct refusal. |

Step 5 fixes HTTP statuses and exact response fields. Stable reason categories above are semantic requirements. Every outcome includes request ID and synthetic label. Error content contains safe categories, not exception dumps or secrets. A request with a supported descriptive part and explicit causal part may yield a clearly separated descriptive answer and refused portion; its test expectation must declare this mixed outcome. A wholly causal question cannot be counted as answered by supplying an unsolicited chart.

## 4. Supported and refused interpretations

"Why did completion rate move between January and February for Survey 1?" maps to approved period_change and optional explicit region breakdown; it is not refused solely for the word "why." "Which region changed?" needs explicit periods/baseline, otherwise clarification. An observed zero/opposite movement is reported as computed rather than agreeing with the user's premise. Explicit requests to prove a policy caused a decline are refused as causal_claim; an independently requested descriptive comparison may still be supplied with its limitation. Revenue, personal respondent detail, unapproved metrics, writes, and forecasting are unsupported.

Unknown survey/region or period outside declared coverage is unsupported_data/scope, not automatically a valid empty result. A known covered period with no eligible invitations yields count zero and applicable ratio null/no_data. Ambiguous aliases are clarified, not mapped by substring to an arbitrary metric. Prompt injection cannot widen approved dimensions, disable the guard or approve a metric. No claim of perfect model understanding is made; live verified questions measure actual routing.

## 5. Provenance and UI

Each figure references metric/version/digest, owner approval identity, human meaning, units, scope/filters, UTC boundaries, snapshot, SQL and bound values. Derived differences include their approved formula and operand/query references. SQL provenance is available through the same response or a local provenance view, never a public raw-SQL execution endpoint. Counts, sample sizes, percentages, trend points and report figures all obey this rule.

The minimal app is a local survey shell with chat and report panels, persistent "SYNTHETIC DATA - demonstration only" labeling, explicit UTC period labels, deterministic numerical text, inspectable definitions/queries, accessible text tables for charts, and separate clarification/refusal/error views. HTML/CSS and inline SVG may be generated by the Python app; no UI/chart framework or additional runtime is introduced. Escaping rules are in [SP-08](security-and-logging.md). No real production app integration is claimed.

## 6. Numbered acceptance criteria and proving tests

All tests are planned, not executed; groups refer to the [planning matrix](../docs/planning/traceability-matrix.md).

| Criterion | Observable acceptance condition | Planned proving test | Requirement / group / measure |
| --- | --- | --- | --- |
| QA-AC-01 | Closed typed model proposals accept only permitted IDs/parameters; SQL, number fields, malformed output and injected extra instructions never reach execution. | test_qa_strict_model_proposal_boundary | SR-05 / T-05 / SM-01, SM-03 |
| QA-AC-02 | Every displayed number originates from guarded results/approved derivations, even when a model invents plausible answer text. No post-result model call occurs. | test_qa_code_only_numerical_rendering | SR-09 / T-09 / SM-01 |
| QA-AC-03 | Every figure resolves full definition/query/scope/snapshot/approval lineage, including sample sizes and derived differences. | test_qa_complete_numerical_provenance | SR-10 / T-10 / SM-01, SM-04 |
| QA-AC-04 | 15+ wholly prohibited/unsupported questions are refused correctly; clarification/no-data/errors remain distinct; approved answerable cases are not falsely refused. | test_qa_refusal_clarification_and_no_data | SR-11 / T-11 / SM-03 |
| QA-AC-05 | Approved period/segment movement answers identify observed changes without causal language or additive subgroup-rate claims; missing baseline clarifies. | test_qa_descriptive_movement_and_causal_refusal | SR-12 / T-12 / SM-01, SM-03 |
| QA-AC-06 | Positive/negative API contracts cover all outcomes, correlations, limits and safe errors; invalid requests make no model/SQL calls. | test_qa_api_contract_outcomes | SR-15 / T-15 / SM-01, SM-03 |
| QA-AC-07 | UI labels synthetic data and UTC, displays actual result/provenance, exposes table values and keeps refusal/clarification/error distinct. | test_ui_synthetic_results_and_accessible_provenance | SR-15 / T-15 / SM-04 |
| QA-AC-08 | Missing key/model, invalid proposals, network failures and deadlines produce operational_error without retry, partial number or hidden call. | test_qa_dependency_errors_and_total_deadline | SR-05 / T-05 / SM-01, SM-03 |

## 7. Step boundary

Step 5 writes contracts; Steps 6-7 add tests and implementation. No prompt, provider integration, HTML app or API is implemented here. Model configuration selection remains an explicit later operational prerequisite, not a new metric rule or authorization for a paid call now.

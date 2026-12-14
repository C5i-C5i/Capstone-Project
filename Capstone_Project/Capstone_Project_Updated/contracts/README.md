# API contracts, version 1.0.0

Status: Step 5 draft; awaiting approval. Step 4 was approved in the conversation. These contracts create no API provider, database, metric approval or live-model integration.

## Files and authority

- [schema.json](schema.json) is JSON Schema Draft 2020-12. Its root validates ChatRequest; `$defs` contains shared request, result, provenance, model-proposal, report and health types.
- [openapi.json](openapi.json) is OpenAPI 3.1.1, deliberately pinned rather than claiming the newest version. Its schemas reference the JSON Schema file, avoiding duplicate shapes.
- [test_contracts.py](../tests/test_contracts.py) checks positive/negative consumer examples and semantic relationships between contract fields.
- [test_contract_validator.py](../tests/test_contract_validator.py) checks the bounded test checker in [contract_support.py](../tests/contract_support.py). [contract_fixtures.py](../tests/contract_fixtures.py) contains fictional shape examples, not executable approvals or the Step 6 verified question set.

Authority is [QA/API](../specs/qa-agent.md), [knowledge](../specs/knowledge-layer.md), [SQL validation](../specs/sql-validation.md), [charts/reports](../specs/charts-and-reports.md), [deployment](../specs/deploy-and-rollback.md) and [security](../specs/security-and-logging.md). Approved invitation-cohort semantics remain unchanged. JSON Schema specifies structure; acceptance criteria, guard/executor tests and independent numerical oracles establish actual behavior later.

## HTTP surface

The default server is http://127.0.0.1:8000. This is a loopback, single-operator demonstration, without public authentication or production tenancy claims. All paths and method choices below are contract declarations, not implemented routes.

| Method and path | Input / success payload | Scope |
| --- | --- | --- |
| POST /v1/chat | ChatRequest / ChatSuccess | Natural-language question and optional typed context; answer, clarification or refusal. No SQL or client approval/model/key controls. |
| GET /v1/metrics | No body / Catalog | Currently approved definitions and exact identities only. Empty catalog is allowed; execution still requires approval. |
| GET /v1/reports | Optional opaque cursor / ReportList | At most 100 published report manifests per page; descending generated_at then report_id order. Null cursor means last page. |
| GET /v1/reports/{report_id} | Opaque ID / ReportDetail | Published immutable manifest. Failed jobs never masquerade as published reports. |
| GET /v1/reports/{report_id}/provenance | Opaque ID / ReportProvenance | Correlated access wrapper around the immutable numerical sidecar. |
| GET /v1/reports/{report_id}/html | Opaque ID / text/html | Escaped synthetic report HTML; restrictive content policy. |
| GET /v1/health | No body / Health | Local deterministic checks, no GPT call; model availability is explicitly not_probed. |

There is no public raw-SQL, approval/revocation, database-write, report-schedule mutation or arbitrary-file endpoint. The approved local report worker/configuration produces reports without a model call. The model-proposal schema is an internal contract, not an additional public endpoint. Unknown query fields, GET bodies, unsupported methods, path traversal and foreign origins are rejected; there is no permissive cross-origin fallback.

All JSON objects are closed. Reject unknown fields, duplicate JSON keys, invalid UTF-8 and nonfinite numbers. POST /v1/chat requires application/json, at most 16,384 UTF-8 bytes, and a nonblank question of at most 2,000 characters. Dates use real UTC calendar timestamps with second precision and Z. Survey is a positive integer or explicit `all`; region is north/south/east/west. Incomplete context may lead to clarification, but a supplied period object must contain both boundaries. Integral JSON numbers follow JSON Schema integer semantics; booleans are never integers. Integer transport is limited to the exact safe range +/-9,007,199,254,740,991.

## Status and outcome semantics

| HTTP status | Payload and meaning |
| --- | --- |
| 200 | Chat answer, clarification or refusal; the endpoint's declared catalog/report shape; or ready health. A business refusal is not a server failure. |
| 400 | ClientError: invalid_json or invalid_request; no model/SQL call. |
| 403 | ClientError: origin_not_allowed. |
| 404 | ClientError: not_found; unknown report/opaque cursor/route. |
| 405 | ClientError: method_not_allowed; include an accurate Allow header. |
| 413 | ClientError: payload_too_large. |
| 415 | ClientError: unsupported_media_type. |
| 500 | OperationalError: integrity_error, audit_unavailable or internal_error. |
| 503 | OperationalError: model_unavailable, model_configuration_missing or snapshot_unavailable. Health is an explicit exception: degraded/not_ready Health with safe check enums. |
| 504 | OperationalError: query_timeout or request_timeout. |

model_output_invalid uses 500; it is not a correct refusal or client validation error. Retryable is a server-controlled boolean, never an automatic retry instruction. Model calls are limited to one per chat request, under the 30-second total deadline; each SQL query has at most five seconds of that remaining budget. Error responses contain safe enums/messages, never raw provider exceptions or secrets. Every JSON response includes request_id and the synthetic label. X-Request-ID equals that envelope value; all responses use Cache-Control: no-store and X-Content-Type-Options: nosniff. These headers are provider obligations; inspecting their declaration does not prove they are sent.

Health 200 requires all local checks ok, chat_configuration configured and status ready. Missing key/model configuration makes chat not_ready, even if deterministic metric/report facilities remain usable. Health never claims a successful GPT probe. Unavailable core dependencies yield 503 Health; unexpected handler failures may use 500 OperationalError.

## Model proposal and numerical lineage

The internal ModelProposal is exactly one of propose_metric, clarify or refuse. propose_metric chooses one of five base metrics and a scalar/grouped/monthly_trend/period_change/segment_change parameter shape. Period change requires a baseline; segment change requires explicit baseline/current segments. Grouping is limited to unique survey_id/region values. Model output cannot choose version/approval, SQL or an analytical answer value. Dates and IDs are permitted parameters. Clarification/refusal choose closed server-owned enums without model-authored display prose.

Code resolves actual approved versions. Two comparison periods must be nonempty and nonoverlapping; segments must differ; monthly trends require full calendar-month boundaries and at most 24 buckets. These cross-field/calendar rules are asserted separately from basic schema shape. Dataset coverage, actual approval validity, schema/parameter correctness, scope consistency with the original question and SQL safety are runtime obligations, not facts established by a valid JSON document.

ResultBundle contains pinned snapshot/catalog identities, complete approved-definition declarations, queries with bound values and integer operand rows, figures and views. Each base figure must resolve exactly one source row by query ID, definition, scope and dimensions. Query row_index is contiguous from zero. No duplicate IDs, dangling dependencies, orphan figures or cyclic operand references are valid. Derived figures identify an approved period_change/segment_change definition, baseline then current operand figure IDs, current_minus_baseline formula and the complete union of source queries. Source SQL is evidence text, not executable authority granted by the schema's SELECT pattern.

Counts use exact nonnegative integers for base metrics; approved count differences may be negative. Ratios, means and point differences use canonical two-decimal strings under approved HALF_UP rounding, not JSON floats. A missing denominator gives value null, status no_data and reason no_data. Base counts still return zero, not no_data. Completion-rate changes use percentage_points. Display and calculation correctness require Step 6 independent expectations and Step 7 execution; contract examples do not measure either. Every answer bundle is at most 1 MiB serialized, with at most 1,000 figures and aggregate rows across the request. No partial/truncated answer is permitted.

Mixed requests use answer.refused_parts for explicitly refused portions, separate from the descriptive result. Wholly refused requests contain no figures/bundle/value. Operational errors and clarification are distinct shapes and must not improve refusal correctness scores.

## Report artifact integrity

ReportManifest identifies one published job attempt, UTC period, pinned snapshot/catalog/definitions, template version and revision. Its scope period equals the report period, and artifact URLs resolve only that report's opaque ID. HTML hashes cover its stored UTF-8 bytes. Sidecar hashes cover canonical UTF-8 JSON of the immutable ReportSidecar: sorted keys, compact separators, no nonfinite values, no trailing newline. The provenance HTTP response wraps that object with a new access request_id and synthetic label; the wrapper is not included in the published sidecar digest. This preserves immutable report identity while correlating each retrieval.

The sidecar's report/job/attempt and snapshot/catalog/definition identities must match the manifest; its bundle obeys the same lineage rules as chat. File existence, actual hash verification, escaping, atomic publication, current approval enforcement and source-SQL figure accuracy remain future provider/report tests. Shape-valid fake digests/approval fields cannot authorize execution.

## Contract tests and traceability

Run the relevant tests with Python only:

```powershell
python -B -m unittest discover -s tests -p 'test_contract*.py' -v
```

Run the full available suite:

```powershell
python -B -m unittest discover -s tests -p 'test_*.py' -v
```

Both commands run the same available tests at Step 5; later behavior tests will expand the full suite. No test is skipped because an API provider is absent: these are consumer contract checks, not fake provider integration. Provider behavior tests belong to Steps 6-7 and must expose actual missing functionality there.

| Criteria / requirement / planned group | Executable contract tests and what they prove |
| --- | --- |
| QA-AC-06 / SR-15 / T-15 | test_schema_vocabulary_and_all_local_references, test_openapi_path_methods_are_read_only_business_operations, test_openapi_reuses_schema_shapes_without_copies, test_openapi_acceptance_criteria_resolve_to_specs: contract graph, operation surface and valid criterion links. |
| QA-AC-01, SEC-AC-06 / SR-05, SR-15 / T-05, T-15 | test_request_minimal_and_typed_context_examples, test_request_rejects_secret_sql_model_and_approval_controls, test_request_question_and_nested_field_limits, test_request_raw_bytes_duplicate_keys_and_utf8: closed request shape and parsing/size boundaries. |
| QA-AC-01, QA-AC-05 / SR-05, SR-12 / T-05, T-12 | test_model_proposes_all_five_supported_views, test_model_clarify_and_refuse_use_closed_reason_enums, test_model_rejects_sql_answer_values_and_unknown_metrics, test_model_nested_fields_and_view_requirements, test_model_period_and_segment_relational_invariants: proposal structure and scope relationships, not model comprehension. |
| QA-AC-04, QA-AC-06 / SR-11, SR-15 / T-11, T-15 | test_all_chat_outcomes_have_distinct_shapes_and_statuses, test_wrong_status_outcome_pair_is_rejected, test_error_category_matches_http_status, test_refusal_cannot_contain_numbers_or_bundle, test_mixed_answer_explicitly_separates_refused_part: outcome/category/status separation and numerical-field exclusion. |
| QA-AC-03, KNOW-AC-01, KNOW-AC-02 / SR-03, SR-04, SR-10 / T-03, T-04, T-10 | test_answer_base_and_derived_examples_have_complete_lineage, test_answer_requires_synthetic_label_and_provenance_fields, test_definition_is_approved_complete_and_matches_exact_identity, test_bundle_rejects_duplicate_and_dangling_provenance_ids, test_bundle_rejects_orphan_figures_and_wrong_units: declared provenance and approval identity consistency, not genuine owner approval. |
| KNOW-AC-05, QA-AC-03 / SR-09, SR-10 / T-09, T-10 | test_exact_decimal_and_integer_numeric_shapes, test_no_data_is_null_and_never_a_count_fallback, test_query_snapshot_scope_and_bindings_are_consistent, test_figure_source_row_is_unique_and_matches_dimensions, test_derived_lineage_requires_operands_queries_and_no_cycles, test_payload_and_result_cardinality_limits, test_total_operand_row_limit_spans_multiple_queries, test_serialized_answer_byte_limit_is_enforced: numeric transport, zero/null distinction, scope/row/operand relations and limits, not arithmetic accuracy. |
| VIEW-AC-07, SEC-AC-06 / SR-10, SR-15 / T-10, T-15 | test_catalog_and_report_routes_have_positive_examples, test_report_manifest_has_only_published_immutable_artifacts, test_report_manifest_and_sidecar_share_pinned_identity, test_report_ids_and_cursors_cannot_be_paths, test_report_sidecar_canonical_hash_excludes_access_wrapper, test_report_html_has_security_policy_and_no_store_contract: report shapes, correlated immutable identities and declared output policy. |
| DEPLOY-AC-02, QA-AC-06 / SR-15, SR-21 / T-15, T-21 | test_health_ready_and_not_ready_have_honest_statuses, test_every_operation_defines_errors_and_correlation_headers: readiness/status consistency and declared error/correlation headers, not a running health endpoint. |
| Test-checker assurance, supporting T-15 | All 12 ContractCheckerTests methods exercise boolean/integer equality, oneOf/ref siblings, local-only refs, unsupported vocabulary failures, required/closed objects, arrays/bounds, UTC calendar checks, strict JSON parsing and boolean schemas. |

These contract checks provide partial evidence for listed criteria; actual model/SQL/API/chart/report/security behavior remains unverified. They do not replace the planned behavioral proving tests with stronger claims.

## Validation limits and dependencies

No dependency is added. contract_support.py is test-only and cannot be imported by production code as a shortcut around Step 7 validation. Its bounded evaluator implements only the assertions used in these schemas and rejects unknown keywords/formats. It is not a full Draft 2020-12 implementation or an official OpenAPI meta-schema validator. It resolves local references only and never fetches a remote schema. Additional schema vocabulary or an external validation package requires review and, for a package, explicit approval.

The contract dialects were checked against the primary [JSON Schema core](https://json-schema.org/draft/2020-12/json-schema-core), [validation vocabulary](https://json-schema.org/draft/2020-12/json-schema-validation) and [OpenAPI 3.1.1 specification](https://spec.openapis.org/oas/v3.1.1.html). Reviewing those references does not establish full external-validator certification. Actual relevant/full-suite output is supplied at this step's review gate. No API call, SQL query, verified question evaluation, CI gate, deployment or rollback is claimed executed.

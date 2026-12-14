# SP-03: SQL validation and read-only execution

Status: Step 4 draft; awaiting approval.  
Date: 2026-11-06.  
Authority: [SRS](../docs/planning/SRS.md), SR-06, SR-07, SR-08 and SR-17. Measures: SM-01 and SM-05.

## 1. Boundary and dependencies

Only SQL produced from an approved resolved metric plan may run. The guard is not a general natural-language-to-SQL parser or a service accepting public SQL. User/model SQL is never a candidate for execution. Defense combines independent reconstruction of canonical allowed query shape, parameter validation, SQLite prepare-time authorization and read-only connection restrictions. No keyword blacklist or SELECT prefix check is sufficient.

Python's built-in sqlite3 and standard library are the implementation boundary; no SQL parser package is added. Supported query forms are deliberately finite. A future need for arbitrary SQL syntax requires a new approved spec and dependency decision.

## 2. Validation sequence

1. Resolve exact metric/derivation versions, approval events, schema/snapshot identity and typed scope under [SP-02](knowledge-layer.md). Reject expired/revoked/missing approval or out-of-coverage scope before SQL preparation.
2. Reconstruct the expected canonical query from the resolved plan's supported primitive and dimension whitelist through the guard's trusted template registry. Require exact text equality, declared operand projection and exact parameter-name set/types/values. Extra placeholders, comments, semicolons, altered joins, hidden subqueries or edited predicates cannot be accepted merely because SQLite can parse them. Compiler and guard agreement is insufficient proof of metric correctness; the independent oracle must also pass.
3. Open the known published snapshot using SQLite read-only mode. Install a deny-by-default authorizer, disable extension loading and establish progress/deadline handlers. Server-owned connection setup is distinct from a user's analytical query; no arbitrary PRAGMA from a request is allowed. Inspect schema/metadata using fixed internal operations before serving, never through the model path.
4. Submit EXPLAIN for the exact already-matched SELECT and bound values under the authorizer before analytical execution. EXPLAIN is itself stepped to return instructions; the analytical SELECT must not be stepped or compute its aggregates on data. Denied authorization or invalid bindings reject the query. Do not parse EXPLAIN output as a stable API or use it as semantic authorization. No user-defined SQL function is registered. PRAGMA or other unmatched statements are rejected before this stage; EXPLAIN is not a sandbox for arbitrary statements.
5. Execute only the exact validated query/parameters on the same restricted connection and snapshot, after rechecking approvals; enforce limits while fetching. A validation result is tied to plan/query/parameter/snapshot/approval digests and is not reusable for different values or text. Close on failure. Return only declared aggregate operands to deterministic rendering.

## 3. Allowlist

Approved templates may read invitations, responses, answers and questions solely through approved joins/filter predicates. They may project COUNT, SUM, COALESCE, CASE, comparisons, boolean combinations, bound parameters and required fixed literals; group by approved survey/region fields. COUNT/SUM over approved projections support all base metrics; means/rates/differences are derived in code from integer operands. Templates may use LEFT JOIN to preserve zero-completion cohorts, but only with fixed relationships and denominator-preserving aggregation. No raw row dump or wildcard column projection is permitted.

Only SELECT/READ/FUNCTION actions necessary for those exact templates are permitted by the authorizer. Read columns are limited to the metric's required IDs, eligibility, dates, status, score, item_key and survey/region scope. sqlite_master/catalog introspection, participant labels, dataset_metadata and unrelated columns are denied in analytical queries. Startup metadata checks have separate fixed internal authorization and cannot be invoked through the public API.

Prohibit INSERT/UPDATE/DELETE/REPLACE, DDL, PRAGMA from queries, ATTACH/DETACH, transactions, VACUUM, extension loading, user-defined functions, file/network functions, recursive queries, UNION, arbitrary subqueries, Cartesian joins, dynamic identifiers, comments and multiple statements. Approved templates use one statement without a trailing semicolon. Not every syntactically valid read is authorized. Bind names/values are exact; reject booleans as integer IDs, nonfinite numbers, raw expressions and unknown filter codes. Strings resembling SQL are never concatenated; incompatible typed scope is rejected before query preparation.

## 4. Resource limits and failure outcomes

Proposed Step 4 limits are 5 seconds per analytical query, 30 seconds for the entire request including model/validation/rendering, at most 1,000 aggregate rows per request, at most 24 monthly buckets, at most 2 comparison periods, and a 1 MiB serialized answer/provenance payload. SQLite progress callbacks check elapsed monotonic time at intervals of at most 1,000 virtual-machine operations. Total request limit takes precedence over a per-query budget; multi-query derivations share it. Guard rejects oversized planned result cardinality before execution when determinable; fetching row 1,001 fails the request without publishing a partial answer. Guard never silently truncates results.

Bounded scope/size violations return a stable unsupported_scope/limit response as defined in [SP-04](qa-agent.md); interrupted execution, unavailable snapshot and SQLite errors return operational_error categories. No rejected, timed-out or failed query produces a numerical answer. Failed validation audit includes category/digests, never raw untrusted SQL. Cleanup releases connections on every path.

## 5. Planted bad-query coverage

At least 25 distinct planted bad statements exercise writes, schema edits, attachments, PRAGMA, multiple statements, comments hiding extra operations, recursive/UNION forms, forbidden reads/functions, altered eligibility/date/joins, projection expansion, tautologies, unauthorized subgroup fields, parameter injection and deliberately excessive query work. Positive controls cover every approved primitive/dimension/filter combination. Oversized scopes and binding errors are additional cases, not substitutes for the 25 statement cases. Tests must prove no analytical execution occurred after rejection; writes also leave snapshot contents unchanged.

## 6. Numbered acceptance criteria and proving tests

All tests below are planned. Groups refer to the [planning matrix](../docs/planning/traceability-matrix.md).

| Criterion | Observable acceptance condition | Planned proving test | Requirement / group / measure |
| --- | --- | --- | --- |
| SQL-AC-01 | Exact plan/query/bind/schema/approval match is necessary; altered WHERE/joins/projections or reused validation token fails. | test_sql_canonical_plan_and_bindings | SR-06 / T-06 / SM-01, SM-05 |
| SQL-AC-02 | Rejection occurs before analytical stepping; compilation-time authorization denies unauthorized functions/columns/operations without trusting EXPLAIN output format. | test_sql_validation_precedes_execution | SR-07 / T-07 / SM-05 |
| SQL-AC-03 | Runtime connection is read-only and denies all write/schema/attach/extension paths even with a bypassed outer guard. | test_sql_read_only_and_authorizer_defense | SR-08 / T-08 / SM-05 |
| SQL-AC-04 | >=25 planted bad statements are caught, snapshot unchanged, and rejection reasons stable. | test_sql_planted_bad_statements | SR-17 / T-17 / SM-05 |
| SQL-AC-05 | Every approved valid template/binding control validates and executes with independent expected operands. | test_sql_approved_positive_controls | SR-08 / T-08 / SM-01, SM-05 |
| SQL-AC-06 | Query deadline, total deadline, rows/buckets/bytes limits fail without partial output; all connections close. | test_sql_resource_limits_and_cleanup | SR-08 / T-08 / SM-05 |
| SQL-AC-07 | Approval revocation or snapshot/schema substitution between validation and execution fails closed. | test_sql_approval_and_snapshot_binding | SR-07 / T-07 / SM-05 |

## 7. Step boundary

No guard, parser, database or planted fixture is implemented here. Step 6 writes adversarial tests; Step 7 must demonstrate them against the real executor as well as the guard, without treating template equality as proof of metric semantics.

Technical references checked during Step 4: Python documents sqlite3 authorizer/progress callbacks and URI connections in its [sqlite3 reference](https://docs.python.org/3/library/sqlite3.html). SQLite documents that [authorizer callbacks run during compilation](https://www.sqlite.org/c3ref/set_authorizer.html), and that [EXPLAIN changes stepping behavior, still invokes the authorizer, and has unstable output](https://www.sqlite.org/lang_explain.html). Those facts motivate the restricted SELECT-only validation design; they do not prove this project's guard works.

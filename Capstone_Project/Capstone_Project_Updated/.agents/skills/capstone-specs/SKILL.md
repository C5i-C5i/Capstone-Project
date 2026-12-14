---
name: capstone-specs
description: Write or review numbered Survey Metric Assistant specifications with measurable acceptance criteria and proving-test mappings during authorized specification work.
---

# Capstone specification writing

Read root AGENTS.md, docs/planning/SRS.md and docs/planning/traceability-matrix.md. Confirm the active step authorizes spec changes. Planned spec domains are data/schema, knowledge, SQL validation, QA, charts/reports, evaluation/CI, deploy/rollback and security/logging.

Trace each numbered requirement to SRS IDs. Give each acceptance criterion a stable domain-prefixed ID and map it to named proving tests and a success measure where applicable. Describe inputs, observable output, rejection/error behavior and reproducibility boundaries. Distinguish planned tests from existing executable tests.

Resolve semantics explicitly: main/lookup classification; metric population, grain, denominator, joins and filters; time boundaries; rounding and empty data; approved comparison rules; report cadence; SQL/resource limits; performance workload and log policy. If meanings are unclear or specs conflict, stop and ask before choosing dependent behavior. Do not silently convert a proposed metric into an approved definition.

Preserve the architecture: model proposes identifiers/parameters; code checks owner approval, compiles and validates SQL, executes read-only and renders numbers. A changed definition needs fresh approval. Specify observable checks that every chat/chart/report number has definition and query lineage. Descriptive movement is supported; causal attribution is not.

Specify positive and negative cases, including missing approvals, malicious proposals/SQL, missing observations, valid zero, ambiguous scope and operational failure. Name how an independent oracle proves results. No new dependency is approved by a spec; explain and request approval before adding one.

Review all eight domains for compatible terminology and boundaries. Check criterion uniqueness and SRS/test/metric mappings, run the available checks and suite, show actual output, and stop for the step's approval before contracts or implementation.

# SP-10: Agent workflow index

Trace: qa-agent.md, AGENTS.md Model and SQL boundary, SR-04–SR-10. Acceptance WF-AC-01: sequence below matches executable code, including nonanswer/error exits. Proving tests: tests/test_behavior_questions.py QAQuestionTests and QABoundaryTests; tests/test_behavior_modules.py knowledge approval cases; tests/test_behavior_sql.py guard cases. This is an index of existing behavior, not new metric authority.

1. HTTP admission validates origin, method, size and request contract. The local chat authentication extension is specified separately in agent-credentials.md.
2. qa.answer creates a 30-second deadline and a synthetic response envelope. It builds a restricted catalog of approved-state definitions.
3. GPTModel (or a clearly labeled scripted test model) proposes only a ModelProposal: permitted metric identifier/parameters, refusal, or clarification.
4. Code validates the proposal contract and deadline. Refusal and clarification finish without analytical SQL. Provider/invalid-output failures return safe operational categories.
5. compiler.compute resolves the exact approved definition and validates scope; it constructs code-owned SQL/binds. sql_guard.compile_query also resolves approval and constructs the finite permitted query shape.
6. sql_guard.validate checks exact reconstructed SQL/binds, schema/operation/function restrictions and current approval before execution. sql_guard.execute applies SQLite authorization/read-only/resource restrictions and executes validated SQL; denial never becomes an answer.
7. Compiler renders results and bundles definitions, versions, snapshot, scope, SQL, binds, operands and derived lineage.
8. qa.answer validates the response contract and payload bound and writes allowlisted audit metadata before releasing the answer. Audit failure suppresses success. Presentation consumes the shared bundle.

Review against src/survey_agent/qa.py, compiler.py and sql_guard.py, rather than assuming every function is literally defined in qa.py.


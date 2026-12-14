# Capstone presentation run of show

**Format:** 15 minutes presented + 5 minutes panel Q&A. Six slides total, including the cover. Replace the speaker placeholders with the actual team members before submission; every member must present and defend their own area.

| Slide | Time | Purpose and key content | Speaker cue |
|---:|---:|---|---|
| 1. AI-Powered Data Agent | 2 min | Introduce Project 34, the fictional survey analyst, the inconsistent-answer / limited-traceability problem, and the synthetic-only scope. State that business impact is not yet measured against a baseline. | Member A: business case, users, boundaries. |
| 2. From question to evidence | 2 min | Walk the architecture: analyst → local UI/API → Responses API proposes metric and typed scope → closed validation → approved catalog/compiler → guarded read-only SQLite → shared answer/chart/report result with provenance. Mention the separate RAG extension only as optional scope. | Member B: architecture and model boundary. |
| 3. Built with controls | 2 min | Show how Codex was governed: `AGENTS.md`, standards/skills, specifications, contracts, test-first history and review record. Explain the SQL and approval boundary, synthetic-only policy, secret handling, CI gate, and what the model cannot do. Present the actual review/scan status, including open items. | Member C: engineering and security. |
| 4. Live system demonstration | 5 min | From the reviewed clean clone: start the app, show its synthetic label and filters, submit one supported metric question, inspect its definition/filters/query evidence, show one grouped chart/report using the same result, then demonstrate a causal refusal. If the network fails, use a recording captured from that same reviewed revision. Guided examples are no-model controls and must be labelled as such. | Members A–D share the demo and narrate their components. Use only synthetic data. |
| 5. What the evidence says | 3 min | State test date, run type and actual result together: the dated deterministic run passed its fixed checks; the later recorded full regression run had 8 failures and 1 error; five historical live smoke cases passed; the 100-request live benchmark, p95, baseline, current deployment, merge block and current security scan remain unproven. Show the CI evaluation gate and explain which evidence is historical. | Member D: measures, baseline, CI and delivery evidence. |
| 6. Limits and next steps | 1 min | Name the synthetic-only and finite-coverage limits, the exposed archive credential requiring revocation, open security/deployment/evaluation work, and the next actions. State what the system deliberately refuses: unsupported data, unapproved metrics, writes and causal attribution. | All members: each gives one sentence on their owned next action. |

## Demo checklist

Do not present the existing dated run as a fresh result. Before the panel, the team must fix the failures recorded in `docs/evidence/current-full-suite.txt`, then execute the demo from the same clean clone/revision that is presented. Use a newly issued project-scoped key from the approved secret manager for live AI; never use a value from the supplied archive. Run the real live evaluation only after the test set, baseline, p95 method, sample count and cost limit are agreed. Capture a short fallback recording only after that reviewed revision works end to end.

## Panel Q&A — 5 minutes

Every member should be ready to explain the whole request path, the approved metric boundary, why SQL is application-owned, what a deterministic pass does and does not prove, the chosen OpenAI components and alternatives, secret handling, deployment status, and one limitation in their own area. Do not claim that a local red CI run is a blocked merge, that a Docker recipe is a deployment, or that five live requests establish 100-request accuracy or p95.

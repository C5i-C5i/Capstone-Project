---
name: capstone-evidence
description: Capture and explain actual capstone verification, evaluation, merge-gate, deployment, rollback and demo evidence without substituting plans or simulated runs for observed outcomes.
---

# Capstone evidence recording

Read root AGENTS.md and the acceptance criteria for the claim being evidenced. Verify file scope: before evidence documents are authorized, show results in the review conversation rather than adding later-step files. Do not rerun paid or external mutations merely to produce a nicer transcript without the necessary authorization.

For each claim retain the command/tool invocation, actual stdout/stderr and exit status, scope and counts, environment, and commit or content identity. Add fixture seed/reference date, definition/catalog/snapshot versions and model configuration when relevant. Record unsuccessful runs as well as corrective runs; never reconstruct output from expectations.

Label evidence as document validation, deterministic tests, stubbed-model tests, live-model evaluation, real CI enforcement or actual deployment. Explain what each proves and its limits. A discovered empty suite is absence of tests, not a passing suite. Targets and measurements must remain distinguishable.

Measure the required success metrics by script with frozen case denominators. Report missing cases, approvals, timeouts and errors; never count a skipped mandatory check as success. Redact keys and sensitive environment values before they can enter logs or artifacts. Only synthetic data is allowed.

For the merge gate, retain the failing commit and required check, effective repository rules including bypass behavior, and actual blocked-merge evidence. A failing Actions job or local simulation alone is insufficient. Use authorized access; do not invent evidence if permissions are unavailable.

For deployment and rollback, retain before/change/restored application, catalog and database identities plus actual health and representative metric check outputs. A Dockerfile, health-check definition or written restore procedure alone proves no executed restoration.

Run relevant checks and the full available suite at each gate. Present changes, real results, remaining limits and the approval stop. Final evidence documents and demo artifacts belong to their named steps; this skill does not authorize earlier creation.

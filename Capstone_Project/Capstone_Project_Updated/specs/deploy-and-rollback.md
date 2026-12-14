# SP-07: Docker deployment, health and rollback

Status: Step 4 draft; awaiting approval.  
Date: 2026-11-06.  
Authority: [SRS](../docs/planning/SRS.md), SR-21 and SR-22. Measure: SM-08.

## 1. Local deployment scope

Demonstrate deployment on the operator's local Docker host, without a cloud account, Kubernetes, Compose, hosted database or new dependency. The Python application serves the minimal UI/API; a separate optional worker process/container handles the scheduled report loop from [SP-05](charts-and-reports.md). Use the same built image for both roles. Docker engine availability is a Step 9 prerequisite to verify, not evidence supplied by this spec.

The final Dockerfile/image/commands belong to Step 9. Select and record an explicit supported Python base-image version and immutable digest then, rather than inventing a digest now. No third-party Python package is required by this design. If packaging requires additional tools, explain them and request approval before adding them.

## 2. Release identity and execution restrictions

A release manifest pins application commit/content hash, image digest, Python/SQLite versions, schema and generator versions, database file/logical digests, catalog/definition digests, active approval identities and report-template/configuration identity. The deployment checks compatibility and metadata synthetic flag before exposing readiness. No floating latest catalog/snapshot selection is allowed.

Mount the serving database snapshot and approved catalog read-only; mount current revocation state read-only separately so an old release cannot resurrect revoked approval. Writable report/job/log directories are separate and scoped. Run as a non-root image user, with a read-only container root filesystem and a bounded temporary directory where needed. Bind the service to local loopback host access; no public production deployment is part of the capstone. The default service port is 8000, configurable explicitly without changing metric semantics.

Pass the GPT API key only as a runtime environment value obtained from the operator environment, never through a build argument, committed env file or command containing the literal secret. Do not dump container environment/inspection fields into evidence. Model identifier is explicit runtime configuration; record its nonsecret identity. No API key is needed for deterministic health/metric smoke checks. Missing key affects model-backed readiness status according to the API contract without revealing values.

## 3. Health and smoke checks

Provide a deterministic local health endpoint with no GPT call. It checks application responsiveness, selected snapshot/schema/synthetic metadata identity, read-only query capability, required approved catalog presence and writable operational output paths. Return safe ready/degraded/not_ready categories and release identity; do not expose file system paths, secrets or raw exceptions. Model availability cannot be inferred from health and is listed as not_probed; absent required key/model configuration makes chat not_ready. Reports and deterministic smoke may still be separately inspectable.

Proposed Docker health policy: every 10 seconds, 2-second probe timeout, 10-second start period, three consecutive failures mark unhealthy. Keep each health operation bounded and independent of external networking. The Docker probe uses Python standard-library HTTP facilities inside the container, with no curl/wget dependency. If full snapshot hashing exceeds probe time, verify hashes at startup and check pinned immutable handles/metadata on subsequent probes; never claim mutable inputs are immutable without read-only deployment enforcement.

A separate representative metric smoke check executes the real compiler/guard/executor path with owner-approved definitions and known synthetic fixture expectations. Check completion rate, satisfaction and one approved change with exact values and provenance. This uses structured deterministic plans, not a stub pretending to be a live model. Live GPT behavior has separate evaluation evidence.

## 4. Demonstrated deployment and rollback procedure

1. Preflight Docker availability and image compatibility; retain safe version output and release manifest hashes. Keep a known good release A and its compatible approved catalog/snapshot ready for restoration.
2. Deploy A; run actual health checks and deterministic metric smoke; record success/failure, request IDs and release identities.
3. Build/deploy a visibly different release B (for example, changed build version), using a distinct digest. Verify B's health and version so the demonstration proves an actual change occurred. Do not deliberately corrupt data or revoke definitions to manufacture a failure.
4. Stop B and restore A with A's compatible catalog and snapshot, retaining current authoritative revocations. Restart/pause the report worker in coordination so no job publishes against a mismatched release. No schema migration is needed because snapshots are immutable release artifacts.
5. Run health and representative metric smoke again; assert the restored identities equal A, differ from B where expected, and exact metric/provenance expectations match. Confirm no duplicate scheduled report publication for the same job key.
6. Retain actual command output/exit status and machine-readable before/change/after checks. If restoration fails or old approvals are now invalid, keep service not_ready, preserve evidence, and report rollback failure. Never bypass current approval controls to make rollback pass.

No zero-downtime claim is made; record measured interruption and recovery duration without a fabricated target. Do not delete known-good images/snapshots or unrelated containers as part of demonstration. Release history and artifact integrity enable repeatability, but only the executed sequence proves rollback.

## 5. Numbered acceptance criteria and proving tests

All tests below are planned. Groups refer to the [planning matrix](../docs/planning/traceability-matrix.md).

| Criterion | Observable acceptance condition | Planned proving test | Requirement / group / measure |
| --- | --- | --- | --- |
| DEPLOY-AC-01 | A local image starts with pinned compatible app/catalog/snapshot, read-only mounts and synthetic metadata; mismatches prevent readiness. | test_deploy_release_identity_and_compatibility | SR-21 / T-21 / SM-08 |
| DEPLOY-AC-02 | Health is bounded and deterministic, makes no GPT request, uses actual local dependencies and reports failures/configuration honestly. | test_deploy_health_and_readiness | SR-21 / T-21 / SM-08 |
| DEPLOY-AC-03 | Runtime key is environment-only, absent from image layers/build args/evidence; container cannot write serving data/catalog. | test_deploy_secret_and_read_only_mounts | SR-21 / T-21 / SM-08 |
| DEPLOY-AC-04 | Real A -> B -> A execution retains distinct release identities and actual health/smoke outputs, with restored expected numbers/provenance. | test_rollback_actual_release_and_metric_restoration | SR-22 / T-22 / SM-08 |
| DEPLOY-AC-05 | Current revocations cannot be rolled back; invalid old approval prevents readiness/publication rather than reauthorizing a definition. | test_rollback_respects_current_approval_state | SR-22 / T-22 / SM-08 |
| DEPLOY-AC-06 | Report worker coordination preserves job identity and prevents duplicate publication across release changes. | test_rollback_report_worker_coordination | SR-22 / T-22 / SM-08 |
| DEPLOY-AC-07 | Script verifies historical command exits, manifests, health and smoke expectations; an unrun recipe or incomplete restoration fails evidence acceptance. | test_rollback_evidence_completeness | SR-22 / T-22 / SM-08 |

## 6. Step boundary

No Dockerfile, image, deployment command implementation or rollback evidence is created here. Step 9 must execute the demonstrations; a passed document check cannot satisfy any deployment acceptance criterion.

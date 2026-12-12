---
doc_id: "inc-2026-04-spark-executor-oom"
title: "Incident INC-2026-04: Spark Micro-Batch Compaction Skew OOMKill"
category: "incident_archive"
service: "data-pipeline"
doc_version: "1.0"
effective_date: "2026-04-07"
status: "active"
environment: "production"
audience: "engineering"
---

# Incident INC-2026-04: Spark Micro-Batch Compaction Skew OOMKill

## Incident Metadata
- **Incident ID:** `inc-2026-04-spark-executor-oom`
- **Primary Service:** `data-pipeline`
- **Date:** `2026-04-07`
- **Assigned Severity:** `SEV-3`
- **Total Duration:** `45 minutes`

## Executive Summary & Timeline
On `2026-04-07`, automated multi-window SLO burn-rate monitors in `observability-hub` alerted the `data-pipeline` on-call rotation. Initial triage via ClickHouse distributed traces and regional Prometheus dashboards isolated the blast radius within 6 minutes and prevented broader multi-region contagion.

## Root Cause Analysis
A single high-volume Enterprise merchant emitted 4.2M billing events in 10 minutes, skewing one Spark partition and causing worker pods to hit cgroup v2 `memory.max` with exit code 137 (`ERR-MESH-7018`).

During investigation, responders confirmed that existing runbooks provided clear isolation boundaries, though edge-case telemetry gaps delayed initial diagnosis by several minutes. All customer data integrity invariants (double-entry ledger zero-sum checks and sovereign region pinning) remained intact throughout the event.

## Remediation & Long-Term Preventive Actions
Enabled Spark Adaptive Query Execution (AQE) skew-join splitting and salted `org_id` partition keys across 64 buckets during nightly 256MB Iceberg compaction.

### Verification & Follow-Up
1. Synthetic regression tests reproducing the exact failure signature were added to the staging chaos suite (`env=staging`).
2. Grafana alert panels and `veloctl` diagnostic subcommands were updated to surface this failure mode in under 60 seconds.
3. Blameless review completed at the weekly Thursday Engineering Reliability Review with all P0/P1 action items closed within SLA.

---
doc_id: "inc-2026-07-clickhouse-merge-backlog"
title: "Incident INC-2026-07-B: ClickHouse Too-Many-Parts Merge Backlog"
category: "incident_archive"
service: "observability-hub"
doc_version: "1.0"
effective_date: "2026-07-29"
status: "active"
environment: "production"
audience: "engineering"
---

# Incident INC-2026-07-B: ClickHouse Too-Many-Parts Merge Backlog

## Incident Metadata
- **Incident ID:** `inc-2026-07-clickhouse-merge-backlog`
- **Primary Service:** `observability-hub`
- **Date:** `2026-07-29`
- **Assigned Severity:** `SEV-3`
- **Total Duration:** `50 minutes`

## Executive Summary & Timeline
On `2026-07-29`, automated multi-window SLO burn-rate monitors in `observability-hub` alerted the `observability-hub` on-call rotation. Initial triage via ClickHouse distributed traces and regional Prometheus dashboards isolated the blast radius within 6 minutes and prevented broader multi-region contagion.

## Root Cause Analysis
Misconfigured OpenTelemetry batch processors flushed 1-second micro-inserts into ClickHouse hot NVMe tables, generating 1,200 unmerged parts per partition and slowing trace search.

During investigation, responders confirmed that existing runbooks provided clear isolation boundaries, though edge-case telemetry gaps delayed initial diagnosis by several minutes. All customer data integrity invariants (double-entry ledger zero-sum checks and sovereign region pinning) remained intact throughout the event.

## Remediation & Long-Term Preventive Actions
Standardized OTel Collector batch exporter flush interval to `5s` or `16,384` spans and increased ClickHouse background merge pool threads.

### Verification & Follow-Up
1. Synthetic regression tests reproducing the exact failure signature were added to the staging chaos suite (`env=staging`).
2. Grafana alert panels and `veloctl` diagnostic subcommands were updated to surface this failure mode in under 60 seconds.
3. Blameless review completed at the weekly Thursday Engineering Reliability Review with all P0/P1 action items closed within SLA.

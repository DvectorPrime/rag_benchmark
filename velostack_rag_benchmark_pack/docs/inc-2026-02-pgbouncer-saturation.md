---
doc_id: "inc-2026-02-pgbouncer-saturation"
title: "Incident INC-2026-02: PgBouncer Transaction Pool Saturation During Tax Batch"
category: "incident_archive"
service: "data-pipeline"
doc_version: "1.0"
effective_date: "2026-02-11"
status: "active"
environment: "production"
audience: "engineering"
---

# Incident INC-2026-02: PgBouncer Transaction Pool Saturation During Tax Batch

## Incident Metadata
- **Incident ID:** `inc-2026-02-pgbouncer-saturation`
- **Primary Service:** `data-pipeline`
- **Date:** `2026-02-11`
- **Assigned Severity:** `SEV-2`
- **Total Duration:** `29 minutes`

## Executive Summary & Timeline
On `2026-02-11`, automated multi-window SLO burn-rate monitors in `observability-hub` alerted the `data-pipeline` on-call rotation. Initial triage via ClickHouse distributed traces and regional Prometheus dashboards isolated the blast radius within 6 minutes and prevented broader multi-region contagion.

## Root Cause Analysis
A scheduled quarterly VAT reporting export held open idle-in-transaction sessions against the primary PostgreSQL ledger shard, exhausting 800 of 1,000 PgBouncer server connections and triggering `ERR-GW-4029` 15-second gRPC deadlines on synchronous invoice queries.

During investigation, responders confirmed that existing runbooks provided clear isolation boundaries, though edge-case telemetry gaps delayed initial diagnosis by several minutes. All customer data integrity invariants (double-entry ledger zero-sum checks and sovereign region pinning) remained intact throughout the event.

## Remediation & Long-Term Preventive Actions
Configured `idle_in_transaction_session_timeout = 15000ms` on OLTP pools and routed all quarterly reporting exports strictly to dedicated read replicas and Apache Iceberg snapshots.

### Verification & Follow-Up
1. Synthetic regression tests reproducing the exact failure signature were added to the staging chaos suite (`env=staging`).
2. Grafana alert panels and `veloctl` diagnostic subcommands were updated to surface this failure mode in under 60 seconds.
3. Blameless review completed at the weekly Thursday Engineering Reliability Review with all P0/P1 action items closed within SLA.

---
doc_id: "inc-2026-05-snowflake-credits"
title: "Incident INC-2026-05: Unbounded BI Query Starving Snowflake Warehouse Sync"
category: "incident_archive"
service: "data-pipeline"
doc_version: "1.0"
effective_date: "2026-05-12"
status: "active"
environment: "production"
audience: "engineering"
---

# Incident INC-2026-05: Unbounded BI Query Starving Snowflake Warehouse Sync

## Incident Metadata
- **Incident ID:** `inc-2026-05-snowflake-credits`
- **Primary Service:** `data-pipeline`
- **Date:** `2026-05-12`
- **Assigned Severity:** `SEV-2`
- **Total Duration:** `41 minutes`

## Executive Summary & Timeline
On `2026-05-12`, automated multi-window SLO burn-rate monitors in `observability-hub` alerted the `data-pipeline` on-call rotation. Initial triage via ClickHouse distributed traces and regional Prometheus dashboards isolated the blast radius within 6 minutes and prevented broader multi-region contagion.

## Root Cause Analysis
An ad-hoc analyst `CROSS JOIN` on `VELO_BI_SYNC_WH` queued 15-minute external table refreshes past the 180-second timeout (`ERR-PIPE-5031`), delaying fresh dashboard metrics for 35 minutes.

During investigation, responders confirmed that existing runbooks provided clear isolation boundaries, though edge-case telemetry gaps delayed initial diagnosis by several minutes. All customer data integrity invariants (double-entry ledger zero-sum checks and sovereign region pinning) remained intact throughout the event.

## Remediation & Long-Term Preventive Actions
Isolated automated ETL refreshes onto a dedicated multi-cluster warehouse (`MIN_CLUSTER_COUNT=1, MAX_CLUSTER_COUNT=3`) separate from interactive analyst BI queries and enforced a 600s statement timeout.

### Verification & Follow-Up
1. Synthetic regression tests reproducing the exact failure signature were added to the staging chaos suite (`env=staging`).
2. Grafana alert panels and `veloctl` diagnostic subcommands were updated to surface this failure mode in under 60 seconds.
3. Blameless review completed at the weekly Thursday Engineering Reliability Review with all P0/P1 action items closed within SLA.

---
doc_id: "inc-2025-08-offset-pagination-cpu"
title: "Incident INC-2025-08: Deep Offset Pagination Exhausting Ledger Read CPU"
category: "incident_archive"
service: "api-gateway"
doc_version: "1.0"
effective_date: "2025-08-19"
status: "active"
environment: "production"
audience: "engineering"
---

# Incident INC-2025-08: Deep Offset Pagination Exhausting Ledger Read CPU

## Incident Metadata
- **Incident ID:** `inc-2025-08-offset-pagination-cpu`
- **Primary Service:** `api-gateway`
- **Date:** `2025-08-19`
- **Assigned Severity:** `SEV-2`
- **Total Duration:** `37 minutes`

## Executive Summary & Timeline
On `2025-08-19`, automated multi-window SLO burn-rate monitors in `observability-hub` alerted the `api-gateway` on-call rotation. Initial triage via ClickHouse distributed traces and regional Prometheus dashboards isolated the blast radius within 6 minutes and prevented broader multi-region contagion.

## Root Cause Analysis
A merchant accounting sync script scraped 1.2 million historical invoices using `?offset=900000&limit=100`, pinning read-replica CPU at 99%.

During investigation, responders confirmed that existing runbooks provided clear isolation boundaries, though edge-case telemetry gaps delayed initial diagnosis by several minutes. All customer data integrity invariants (double-entry ledger zero-sum checks and sovereign region pinning) remained intact throughout the event.

## Remediation & Long-Term Preventive Actions
Motivated `adr-012-cursor-pagination-v3`, replacing offset pagination with indexed keyset cursors (`starting_after`) across all v3/v4 APIs.

### Verification & Follow-Up
1. Synthetic regression tests reproducing the exact failure signature were added to the staging chaos suite (`env=staging`).
2. Grafana alert panels and `veloctl` diagnostic subcommands were updated to surface this failure mode in under 60 seconds.
3. Blameless review completed at the weekly Thursday Engineering Reliability Review with all P0/P1 action items closed within SLA.

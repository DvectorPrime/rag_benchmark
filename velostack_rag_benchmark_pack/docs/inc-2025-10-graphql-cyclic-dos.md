---
doc_id: "inc-2025-10-graphql-cyclic-dos"
title: "Incident INC-2025-10: Unbounded Cyclic GraphQL Query Causing Gateway OOM"
category: "incident_archive"
service: "api-gateway"
doc_version: "1.0"
effective_date: "2025-10-14"
status: "active"
environment: "production"
audience: "engineering"
---

# Incident INC-2025-10: Unbounded Cyclic GraphQL Query Causing Gateway OOM

## Incident Metadata
- **Incident ID:** `inc-2025-10-graphql-cyclic-dos`
- **Primary Service:** `api-gateway`
- **Date:** `2025-10-14`
- **Assigned Severity:** `SEV-2`
- **Total Duration:** `16 minutes`

## Executive Summary & Timeline
On `2025-10-14`, automated multi-window SLO burn-rate monitors in `observability-hub` alerted the `api-gateway` on-call rotation. Initial triage via ClickHouse distributed traces and regional Prometheus dashboards isolated the blast radius within 6 minutes and prevented broader multi-region contagion.

## Root Cause Analysis
A buggy third-party dashboard generated a 19-level deep cyclic GraphQL query (`org -> invoices -> customer -> org`), causing API Gateway worker memory exhaustion.

During investigation, responders confirmed that existing runbooks provided clear isolation boundaries, though edge-case telemetry gaps delayed initial diagnosis by several minutes. All customer data integrity invariants (double-entry ledger zero-sum checks and sovereign region pinning) remained intact throughout the event.

## Remediation & Long-Term Preventive Actions
Deployed GraphQL Shield enforcing hard AST depth `<= 8` and complexity `<= 1,000` (`ERR-GW-4037`).

### Verification & Follow-Up
1. Synthetic regression tests reproducing the exact failure signature were added to the staging chaos suite (`env=staging`).
2. Grafana alert panels and `veloctl` diagnostic subcommands were updated to surface this failure mode in under 60 seconds.
3. Blameless review completed at the weekly Thursday Engineering Reliability Review with all P0/P1 action items closed within SLA.

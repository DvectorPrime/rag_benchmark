---
doc_id: "inc-2024-11-dublin-az-power"
title: "Incident INC-2024-11: Legacy eu-west-1 Single-AZ Power Event"
category: "incident_archive"
service: "compute-mesh"
doc_version: "1.0"
effective_date: "2024-11-03"
status: "active"
environment: "production"
audience: "engineering"
---

# Incident INC-2024-11: Legacy eu-west-1 Single-AZ Power Event

## Incident Metadata
- **Incident ID:** `inc-2024-11-dublin-az-power`
- **Primary Service:** `compute-mesh`
- **Date:** `2024-11-03`
- **Assigned Severity:** `SEV-1`
- **Total Duration:** `51 minutes`

## Executive Summary & Timeline
On `2024-11-03`, automated multi-window SLO burn-rate monitors in `observability-hub` alerted the `compute-mesh` on-call rotation. Initial triage via ClickHouse distributed traces and regional Prometheus dashboards isolated the blast radius within 6 minutes and prevented broader multi-region contagion.

## Root Cause Analysis
A cloud provider power disruption in one `eu-west-1` availability zone took 51 minutes to fail over under legacy managed RDS DNS propagation.

During investigation, responders confirmed that existing runbooks provided clear isolation boundaries, though edge-case telemetry gaps delayed initial diagnosis by several minutes. All customer data integrity invariants (double-entry ledger zero-sum checks and sovereign region pinning) remained intact throughout the event.

## Remediation & Long-Term Preventive Actions
Directly drove the architectural transition to self-managed 3-AZ Patroni + etcd clusters (`adr-004-patroni-etcd-postgres`) and subsequent sovereign migration to `eu-central-1` Frankfurt (`adr-016-eu-central-1-sovereign-migration`).

### Verification & Follow-Up
1. Synthetic regression tests reproducing the exact failure signature were added to the staging chaos suite (`env=staging`).
2. Grafana alert panels and `veloctl` diagnostic subcommands were updated to surface this failure mode in under 60 seconds.
3. Blameless review completed at the weekly Thursday Engineering Reliability Review with all P0/P1 action items closed within SLA.

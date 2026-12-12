---
doc_id: "inc-2025-12-fx-volatility-spike"
title: "Incident INC-2025-12: Sudden GBP/EUR Volatility Exceeding Legacy 15-Minute FX Locks"
category: "incident_archive"
service: "billing-engine"
doc_version: "1.0"
effective_date: "2025-12-09"
status: "active"
environment: "production"
audience: "engineering"
---

# Incident INC-2025-12: Sudden GBP/EUR Volatility Exceeding Legacy 15-Minute FX Locks

## Incident Metadata
- **Incident ID:** `inc-2025-12-fx-volatility-spike`
- **Primary Service:** `billing-engine`
- **Date:** `2025-12-09`
- **Assigned Severity:** `SEV-2`
- **Total Duration:** `2 hours`

## Executive Summary & Timeline
On `2025-12-09`, automated multi-window SLO burn-rate monitors in `observability-hub` alerted the `billing-engine` on-call rotation. Initial triage via ClickHouse distributed traces and regional Prometheus dashboards isolated the blast radius within 6 minutes and prevented broader multi-region contagion.

## Root Cause Analysis
During a central bank rate announcement, legacy 900-second (15-minute) FX quote locks exposed VeloStack treasury to $18,400 in adverse slippage across delayed captures.

During investigation, responders confirmed that existing runbooks provided clear isolation boundaries, though edge-case telemetry gaps delayed initial diagnosis by several minutes. All customer data integrity invariants (double-entry ledger zero-sum checks and sovereign region pinning) remained intact throughout the event.

## Remediation & Long-Term Preventive Actions
Shortened guaranteed FX locks in API v4 to **300 seconds (5 minutes)** (`ERR-BILL-2039`) and removed silent `auto_requote=true`.

### Verification & Follow-Up
1. Synthetic regression tests reproducing the exact failure signature were added to the staging chaos suite (`env=staging`).
2. Grafana alert panels and `veloctl` diagnostic subcommands were updated to surface this failure mode in under 60 seconds.
3. Blameless review completed at the weekly Thursday Engineering Reliability Review with all P0/P1 action items closed within SLA.

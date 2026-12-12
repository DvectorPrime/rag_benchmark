---
doc_id: "inc-2026-07-envoy-retry-amplification"
title: "Incident INC-2026-07: Envoy Retry Budget Amplification on Billing Timeouts"
category: "incident_archive"
service: "api-gateway"
doc_version: "1.0"
effective_date: "2026-07-16"
status: "active"
environment: "production"
audience: "engineering"
---

# Incident INC-2026-07: Envoy Retry Budget Amplification on Billing Timeouts

## Incident Metadata
- **Incident ID:** `inc-2026-07-envoy-retry-amplification`
- **Primary Service:** `api-gateway`
- **Date:** `2026-07-16`
- **Assigned Severity:** `SEV-2`
- **Total Duration:** `22 minutes`

## Executive Summary & Timeline
On `2026-07-16`, automated multi-window SLO burn-rate monitors in `observability-hub` alerted the `api-gateway` on-call rotation. Initial triage via ClickHouse distributed traces and regional Prometheus dashboards isolated the blast radius within 6 minutes and prevented broader multi-region contagion.

## Root Cause Analysis
Aggressive Envoy automatic retries (3x per 504) compounded a brief 9-second Postgres checkpoint stall in `billing-engine`, temporarily tripling inbound gRPC queue depth.

During investigation, responders confirmed that existing runbooks provided clear isolation boundaries, though edge-case telemetry gaps delayed initial diagnosis by several minutes. All customer data integrity invariants (double-entry ledger zero-sum checks and sovereign region pinning) remained intact throughout the event.

## Remediation & Long-Term Preventive Actions
Capped Envoy retry budgets globally to `20%` of active requests and disabled automatic proxy retries on non-idempotent POST paths lacking an `Idempotency-Key`.

### Verification & Follow-Up
1. Synthetic regression tests reproducing the exact failure signature were added to the staging chaos suite (`env=staging`).
2. Grafana alert panels and `veloctl` diagnostic subcommands were updated to surface this failure mode in under 60 seconds.
3. Blameless review completed at the weekly Thursday Engineering Reliability Review with all P0/P1 action items closed within SLA.

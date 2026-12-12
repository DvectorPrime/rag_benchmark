---
doc_id: "inc-2026-05-tls-legacy-merchant"
title: "Incident INC-2026-05-B: Legacy Merchant TLS 1.1 Webhook Rejection Surge"
category: "incident_archive"
service: "webhook-dispatcher"
doc_version: "1.0"
effective_date: "2026-05-27"
status: "active"
environment: "production"
audience: "engineering"
---

# Incident INC-2026-05-B: Legacy Merchant TLS 1.1 Webhook Rejection Surge

## Incident Metadata
- **Incident ID:** `inc-2026-05-tls-legacy-merchant`
- **Primary Service:** `webhook-dispatcher`
- **Date:** `2026-05-27`
- **Assigned Severity:** `SEV-3`
- **Total Duration:** `12 minutes`

## Executive Summary & Timeline
On `2026-05-27`, automated multi-window SLO burn-rate monitors in `observability-hub` alerted the `webhook-dispatcher` on-call rotation. Initial triage via ClickHouse distributed traces and regional Prometheus dashboards isolated the blast radius within 6 minutes and prevented broader multi-region contagion.

## Root Cause Analysis
Following our cryptographic hardening rollout (`sec-encryption-standards-2026`), 11 legacy merchant endpoints still terminating TLS 1.1 began failing with `ERR-WH-3029`.

During investigation, responders confirmed that existing runbooks provided clear isolation boundaries, though edge-case telemetry gaps delayed initial diagnosis by several minutes. All customer data integrity invariants (double-entry ledger zero-sum checks and sovereign region pinning) remained intact throughout the event.

## Remediation & Long-Term Preventive Actions
Proactively emailed technical contacts with `openssl s_client` diagnostics and confirmed TLS 1.2 legacy egress grace remains available until December 31, 2026 while TLS 1.0/1.1 stays strictly blocked.

### Verification & Follow-Up
1. Synthetic regression tests reproducing the exact failure signature were added to the staging chaos suite (`env=staging`).
2. Grafana alert panels and `veloctl` diagnostic subcommands were updated to surface this failure mode in under 60 seconds.
3. Blameless review completed at the weekly Thursday Engineering Reliability Review with all P0/P1 action items closed within SLA.

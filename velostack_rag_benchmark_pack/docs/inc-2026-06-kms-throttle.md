---
doc_id: "inc-2026-06-kms-throttle"
title: "Incident INC-2026-06: AWS KMS GenerateDataKey Throttling Burst"
category: "incident_archive"
service: "storage-vault"
doc_version: "1.0"
effective_date: "2026-06-21"
status: "active"
environment: "production"
audience: "engineering"
---

# Incident INC-2026-06: AWS KMS GenerateDataKey Throttling Burst

## Incident Metadata
- **Incident ID:** `inc-2026-06-kms-throttle`
- **Primary Service:** `storage-vault`
- **Date:** `2026-06-21`
- **Assigned Severity:** `SEV-2`
- **Total Duration:** `19 minutes`

## Executive Summary & Timeline
On `2026-06-21`, automated multi-window SLO burn-rate monitors in `observability-hub` alerted the `storage-vault` on-call rotation. Initial triage via ClickHouse distributed traces and regional Prometheus dashboards isolated the blast radius within 6 minutes and prevented broader multi-region contagion.

## Root Cause Analysis
A bulk migration of 2.1 million small invoice PDFs bypassed the 5-minute in-RAM DEK cache (`dek_cache_ttl=300s`), exceeding regional AWS KMS soft quotas and elevating vault write latency.

During investigation, responders confirmed that existing runbooks provided clear isolation boundaries, though edge-case telemetry gaps delayed initial diagnosis by several minutes. All customer data integrity invariants (double-entry ledger zero-sum checks and sovereign region pinning) remained intact throughout the event.

## Remediation & Long-Term Preventive Actions
Requested AWS KMS quota increase to 50,000 req/s per region and enabled batched envelope DEK reuse per tenant migration session within the 5-minute window.

### Verification & Follow-Up
1. Synthetic regression tests reproducing the exact failure signature were added to the staging chaos suite (`env=staging`).
2. Grafana alert panels and `veloctl` diagnostic subcommands were updated to surface this failure mode in under 60 seconds.
3. Blameless review completed at the weekly Thursday Engineering Reliability Review with all P0/P1 action items closed within SLA.

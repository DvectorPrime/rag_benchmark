---
doc_id: "inc-2026-08-byok-revocation"
title: "Incident INC-2026-08-B: Customer Accidental AWS IAM Policy Edit Triggering BYOK Lockout"
category: "incident_archive"
service: "storage-vault"
doc_version: "1.0"
effective_date: "2026-08-26"
status: "active"
environment: "production"
audience: "engineering"
---

# Incident INC-2026-08-B: Customer Accidental AWS IAM Policy Edit Triggering BYOK Lockout

## Incident Metadata
- **Incident ID:** `inc-2026-08-byok-revocation`
- **Primary Service:** `storage-vault`
- **Date:** `2026-08-26`
- **Assigned Severity:** `SEV-2`
- **Total Duration:** `14 minutes`

## Executive Summary & Timeline
On `2026-08-26`, automated multi-window SLO burn-rate monitors in `observability-hub` alerted the `storage-vault` on-call rotation. Initial triage via ClickHouse distributed traces and regional Prometheus dashboards isolated the blast radius within 6 minutes and prevented broader multi-region contagion.

## Root Cause Analysis
An Enterprise customer's Terraform sweep accidentally removed VeloStack's `kms:Decrypt` grant from their CMK ARN, immediately surfacing `ERR-STOR-6015` across their vault reads.

During investigation, responders confirmed that existing runbooks provided clear isolation boundaries, though edge-case telemetry gaps delayed initial diagnosis by several minutes. All customer data integrity invariants (double-entry ledger zero-sum checks and sovereign region pinning) remained intact throughout the event.

## Remediation & Long-Term Preventive Actions
The circuit-isolated `SUSPENDED_BYOK` state prevented KMS throttling retries from impacting other tenants. TAM guided the customer to restore the IAM grant and verified health via `veloctl secrets kms-health`.

### Verification & Follow-Up
1. Synthetic regression tests reproducing the exact failure signature were added to the staging chaos suite (`env=staging`).
2. Grafana alert panels and `veloctl` diagnostic subcommands were updated to surface this failure mode in under 60 seconds.
3. Blameless review completed at the weekly Thursday Engineering Reliability Review with all P0/P1 action items closed within SLA.

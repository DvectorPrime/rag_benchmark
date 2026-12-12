---
doc_id: "inc-2025-06-legacy-ssh-audit"
title: "Incident INC-2025-06: Orphaned Contractor SSH Key Discovered in Pre-Audit"
category: "incident_archive"
service: "auth-service"
doc_version: "1.0"
effective_date: "2025-06-15"
status: "active"
environment: "production"
audience: "engineering"
---

# Incident INC-2025-06: Orphaned Contractor SSH Key Discovered in Pre-Audit

## Incident Metadata
- **Incident ID:** `inc-2025-06-legacy-ssh-audit`
- **Primary Service:** `auth-service`
- **Date:** `2025-06-15`
- **Assigned Severity:** `SEV-2`
- **Total Duration:** `4 hours`

## Executive Summary & Timeline
On `2025-06-15`, automated multi-window SLO burn-rate monitors in `observability-hub` alerted the `auth-service` on-call rotation. Initial triage via ClickHouse distributed traces and regional Prometheus dashboards isolated the blast radius within 6 minutes and prevented broader multi-region contagion.

## Root Cause Analysis
A quarterly security audit discovered an inactive contractor's static SSH public key still present on legacy `bastion-01` 9 days after contract end (zero logins occurred).

During investigation, responders confirmed that existing runbooks provided clear isolation boundaries, though edge-case telemetry gaps delayed initial diagnosis by several minutes. All customer data integrity invariants (double-entry ledger zero-sum checks and sovereign region pinning) remained intact throughout the event.

## Remediation & Long-Term Preventive Actions
Accelerated `adr-006-teleport-jit-zero-trust` to completely retire static SSH keys and enforce Okta SCIM 15-minute offboarding plus Teleport 4-hour JIT leases.

### Verification & Follow-Up
1. Synthetic regression tests reproducing the exact failure signature were added to the staging chaos suite (`env=staging`).
2. Grafana alert panels and `veloctl` diagnostic subcommands were updated to surface this failure mode in under 60 seconds.
3. Blameless review completed at the weekly Thursday Engineering Reliability Review with all P0/P1 action items closed within SLA.

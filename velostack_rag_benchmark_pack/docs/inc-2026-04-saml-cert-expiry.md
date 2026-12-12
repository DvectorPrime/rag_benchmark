---
doc_id: "inc-2026-04-saml-cert-expiry"
title: "Incident INC-2026-04-B: Customer IdP SAML Certificate Rotation Mismatch"
category: "incident_archive"
service: "auth-service"
doc_version: "1.0"
effective_date: "2026-04-22"
status: "active"
environment: "production"
audience: "engineering"
---

# Incident INC-2026-04-B: Customer IdP SAML Certificate Rotation Mismatch

## Incident Metadata
- **Incident ID:** `inc-2026-04-saml-cert-expiry`
- **Primary Service:** `auth-service`
- **Date:** `2026-04-22`
- **Assigned Severity:** `SEV-3`
- **Total Duration:** `35 minutes`

## Executive Summary & Timeline
On `2026-04-22`, automated multi-window SLO burn-rate monitors in `observability-hub` alerted the `auth-service` on-call rotation. Initial triage via ClickHouse distributed traces and regional Prometheus dashboards isolated the blast radius within 6 minutes and prevented broader multi-region contagion.

## Root Cause Analysis
Three Enterprise tenants rotated their Okta X.509 signing certificates without uploading the secondary cert to VeloStack SSO settings, triggering `ERR-AUTH-1034` login rejections for their staff.

During investigation, responders confirmed that existing runbooks provided clear isolation boundaries, though edge-case telemetry gaps delayed initial diagnosis by several minutes. All customer data integrity invariants (double-entry ledger zero-sum checks and sovereign region pinning) remained intact throughout the event.

## Remediation & Long-Term Preventive Actions
Added automated 30-day and 7-day X.509 expiration warning webhooks plus dual-certificate staging slots in the Enterprise SSO console.

### Verification & Follow-Up
1. Synthetic regression tests reproducing the exact failure signature were added to the staging chaos suite (`env=staging`).
2. Grafana alert panels and `veloctl` diagnostic subcommands were updated to surface this failure mode in under 60 seconds.
3. Blameless review completed at the weekly Thursday Engineering Reliability Review with all P0/P1 action items closed within SLA.

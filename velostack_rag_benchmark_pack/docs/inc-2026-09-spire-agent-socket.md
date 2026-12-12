---
doc_id: "inc-2026-09-spire-agent-socket"
title: "Incident INC-2026-09: SPIRE Agent Restart Delay on Kernel-Patched EKS Node"
category: "incident_archive"
service: "compute-mesh"
doc_version: "1.0"
effective_date: "2026-09-07"
status: "active"
environment: "production"
audience: "engineering"
---

# Incident INC-2026-09: SPIRE Agent Restart Delay on Kernel-Patched EKS Node

## Incident Metadata
- **Incident ID:** `inc-2026-09-spire-agent-socket`
- **Primary Service:** `compute-mesh`
- **Date:** `2026-09-07`
- **Assigned Severity:** `SEV-2`
- **Total Duration:** `11 minutes`

## Executive Summary & Timeline
On `2026-09-07`, automated multi-window SLO burn-rate monitors in `observability-hub` alerted the `compute-mesh` on-call rotation. Initial triage via ClickHouse distributed traces and regional Prometheus dashboards isolated the blast radius within 6 minutes and prevented broader multi-region contagion.

## Root Cause Analysis
After a rolling AMI kernel patch, one EKS worker node's SPIRE Agent failed to bind its Unix domain socket cleanly, causing 3 pods on that host to hit `ERR-MESH-7026` as their 4-hour SVIDs expired.

During investigation, responders confirmed that existing runbooks provided clear isolation boundaries, though edge-case telemetry gaps delayed initial diagnosis by several minutes. All customer data integrity invariants (double-entry ledger zero-sum checks and sovereign region pinning) remained intact throughout the event.

## Remediation & Long-Term Preventive Actions
Added an automated node-problem-detector check that cordons any node where SPIRE Agent fails SVID renewal at the 65% lifetime mark (leaving 84 minutes of safety margin before expiration).

### Verification & Follow-Up
1. Synthetic regression tests reproducing the exact failure signature were added to the staging chaos suite (`env=staging`).
2. Grafana alert panels and `veloctl` diagnostic subcommands were updated to surface this failure mode in under 60 seconds.
3. Blameless review completed at the weekly Thursday Engineering Reliability Review with all P0/P1 action items closed within SLA.

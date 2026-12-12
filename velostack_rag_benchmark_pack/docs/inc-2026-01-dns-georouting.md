---
doc_id: "inc-2026-01-dns-georouting"
title: "Incident INC-2026-01: GeoDNS Healthcheck Flap in eu-central-1"
category: "incident_archive"
service: "compute-mesh"
doc_version: "1.0"
effective_date: "2026-01-19"
status: "active"
environment: "production"
audience: "engineering"
---

# Incident INC-2026-01: GeoDNS Healthcheck Flap in eu-central-1

## Incident Metadata
- **Incident ID:** `inc-2026-01-dns-georouting`
- **Primary Service:** `compute-mesh`
- **Date:** `2026-01-19`
- **Assigned Severity:** `SEV-2`
- **Total Duration:** `18 minutes`

## Executive Summary & Timeline
On `2026-01-19`, automated multi-window SLO burn-rate monitors in `observability-hub` alerted the `compute-mesh` on-call rotation. Initial triage via ClickHouse distributed traces and regional Prometheus dashboards isolated the blast radius within 6 minutes and prevented broader multi-region contagion.

## Root Cause Analysis
Transient BGP packet loss on a single Frankfurt ISP transit peer caused external GeoDNS monitors to mark `eu-central-1` edge POPs unhealthy for 6 minutes, routing 22% of DACH stateless API reads temporarily through secondary EU edge endpoints.

During investigation, responders confirmed that existing runbooks provided clear isolation boundaries, though edge-case telemetry gaps delayed initial diagnosis by several minutes. All customer data integrity invariants (double-entry ledger zero-sum checks and sovereign region pinning) remained intact throughout the event.

## Remediation & Long-Term Preventive Actions
Multi-vantage consensus quorum (requiring 3 of 5 independent regional probes before draining GeoDNS weights) was deployed to eliminate single-peer false positives. Zero EU PII left sovereign database shards because read/write routing enforces tenant region pinning.

### Verification & Follow-Up
1. Synthetic regression tests reproducing the exact failure signature were added to the staging chaos suite (`env=staging`).
2. Grafana alert panels and `veloctl` diagnostic subcommands were updated to surface this failure mode in under 60 seconds.
3. Blameless review completed at the weekly Thursday Engineering Reliability Review with all P0/P1 action items closed within SLA.

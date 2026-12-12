---
doc_id: "inc-2026-08-kafka-rebalance"
title: "Incident INC-2026-08: Kafka Consumer Rebalance Storm During Schema Deploy"
category: "incident_archive"
service: "data-pipeline"
doc_version: "1.0"
effective_date: "2026-08-18"
status: "active"
environment: "production"
audience: "engineering"
---

# Incident INC-2026-08: Kafka Consumer Rebalance Storm During Schema Deploy

## Incident Metadata
- **Incident ID:** `inc-2026-08-kafka-rebalance`
- **Primary Service:** `data-pipeline`
- **Date:** `2026-08-18`
- **Assigned Severity:** `SEV-2`
- **Total Duration:** `33 minutes`

## Executive Summary & Timeline
On `2026-08-18`, automated multi-window SLO burn-rate monitors in `observability-hub` alerted the `data-pipeline` on-call rotation. Initial triage via ClickHouse distributed traces and regional Prometheus dashboards isolated the blast radius within 6 minutes and prevented broader multi-region contagion.

## Root Cause Analysis
A memory-heavy Protobuf transformation caused `cg-billing-lakehouse-v2` workers to exceed `max.poll.interval.ms` (300s), triggering 14 consecutive rebalances (`ERR-PIPE-5012`) and pushing lag to 620,000 messages.

During investigation, responders confirmed that existing runbooks provided clear isolation boundaries, though edge-case telemetry gaps delayed initial diagnosis by several minutes. All customer data integrity invariants (double-entry ledger zero-sum checks and sovereign region pinning) remained intact throughout the event.

## Remediation & Long-Term Preventive Actions
Applied `rb-kafka-lag-recovery-2026`: reduced `max.poll.records` from 500 to 100, enforced `CooperativeStickyAssignor`, and scaled consumers to the 32-partition ceiling.

### Verification & Follow-Up
1. Synthetic regression tests reproducing the exact failure signature were added to the staging chaos suite (`env=staging`).
2. Grafana alert panels and `veloctl` diagnostic subcommands were updated to surface this failure mode in under 60 seconds.
3. Blameless review completed at the weekly Thursday Engineering Reliability Review with all P0/P1 action items closed within SLA.

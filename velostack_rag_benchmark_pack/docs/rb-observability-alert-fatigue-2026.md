---
doc_id: "rb-observability-alert-fatigue-2026"
title: "Runbook: Incident Severity Matrix, PagerDuty Escalation & SLO Burn-Rate Alerting (v1.7)"
category: "runbooks"
service: "observability-hub"
doc_version: "1.7"
effective_date: "2026-08-20"
status: "active"
environment: "production"
audience: "engineering"
---

# Runbook: Incident Severity Matrix, PagerDuty Escalation & SLO Burn-Rate Alerting (v1.7)

## Incident Severity Definitions & Response SLAs

| Severity | Definition | PagerDuty Ack SLA | Status Page Update Cadence |
| :--- | :--- | :--- | :--- |
| **SEV-1** | Production outage affecting > 5% of API traffic, active payment processing failure, confirmed data loss, or confirmed security/PII breach | **15 minutes** (auto-escalates to secondary at 10m, Engineering Manager at 15m) | Every 30 minutes |
| **SEV-2** | Major feature degradation, single-tenant Enterprise outage, Kafka lag > 500k messages, or ledger reconciliation variance > $100 / 0.05% | **30 minutes** | Every 2 hours |
| **SEV-3** | Minor non-blocking bug, elevated retries without customer-visible failure, or staging infrastructure disruption | **Next business day (8 business hours)** | None required |

## Multi-Window Multi-Burn-Rate SLO Alerting
To eliminate noisy static CPU/memory paging, `observability-hub` pages on-call engineers using Google SRE multi-window burn-rate alerts over a 30-day rolling error budget:
- **Fast Burn (SEV-1 Page Immediately):** Consuming **`2%` of the 30-day error budget within 1 hour** (burn rate `14.4x`), confirmed across both a 1-hour long window and a 5-minute short window (prevents alerts lingering after recovery).
- **Medium Burn (SEV-2 Page):** Consuming **`5%` of the 30-day error budget within 6 hours** (burn rate `6x`), confirmed across 6h and 30m windows.
- **Slow Burn (Ticket Only — No Page):** Consuming **`10%` of the 30-day error budget within 3 days** (burn rate `1x`), automatically filing a Jira ticket in `SRE-SLO`.

## Postmortem Requirement
Every **SEV-1** incident and any **SEV-2** incident lasting longer than 60 minutes requires a blameless postmortem drafted within **48 business hours** and reviewed at the Thursday Engineering Reliability Review.

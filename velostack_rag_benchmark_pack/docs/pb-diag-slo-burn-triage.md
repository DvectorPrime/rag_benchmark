---
doc_id: "pb-diag-slo-burn-triage"
title: "Diagnostic Playbook: Multi-Window SLO Burn-Rate Alert Triage"
category: "runbooks"
service: "observability-hub"
doc_version: "1.2"
effective_date: "2026-09-20"
status: "active"
environment: "production"
audience: "engineering"
---

# Diagnostic Playbook: Multi-Window SLO Burn-Rate Alert Triage

## Purpose & Target Service
- **Service:** `observability-hub`
- **Telemetry Stack:** Prometheus/Thanos (15s scrape) + ClickHouse (30-day hot NVMe, 100% error trace retention)

Triages fast-burn SEV-1 alerts (2% of 30-day error budget burned in 1h across 1h/5m windows) and medium-burn SEV-2 alerts (5% burned in 6h).

## Primary Prometheus Alert Expression (PromQL)
```promql
(sum(rate(http_requests_total{status=~"5.."}[1h])) / sum(rate(http_requests_total[1h]))) > (14.4 * 0.0001)
```

## ClickHouse Diagnostic Query (Hot 30-Day Tier)
```sql
SELECT service, status_code, err_code, count() AS errs FROM otel_traces WHERE timestamp > now() - INTERVAL 1 HOUR AND status_code >= 500 GROUP BY service, status_code, err_code ORDER BY errs DESC LIMIT 20;
```

## Triage Decision Checklist
1. Confirm alert scope: single `org_id` noisy neighbor vs. regional AZ issue vs. global control-plane regression.
2. Check Argo Rollouts deployment history over the last 60 minutes; if a 5% or 25% canary correlates with the error spike, trigger immediate rollback before deep root-cause debugging.
3. Correlate failing `trace_id` values inside ClickHouse (all error spans and >2,000ms latency outliers are guaranteed present by tail-based sampling).
4. Escalate to SEV-1 (15-minute PagerDuty ack SLA) if public API availability impacts >5% of traffic, payment processing halts, or unauthorized PII access is suspected.

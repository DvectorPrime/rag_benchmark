---
doc_id: "pb-diag-billing-idempotency"
title: "Diagnostic Playbook: Auditing Idempotency Conflicts & FX Expirations"
category: "runbooks"
service: "billing-engine"
doc_version: "1.2"
effective_date: "2026-09-20"
status: "active"
environment: "production"
audience: "engineering"
---

# Diagnostic Playbook: Auditing Idempotency Conflicts & FX Expirations

## Purpose & Target Service
- **Service:** `billing-engine`
- **Telemetry Stack:** Prometheus/Thanos (15s scrape) + ClickHouse (30-day hot NVMe, 100% error trace retention)

Identifies buggy client retry middleware mutating payloads within the 24-hour idempotency TTL, slow checkout funnels missing the 300s FX quote lock, or runaway dunning loops approaching the 12-retry card cap.

## Primary Prometheus Alert Expression (PromQL)
```promql
sum(rate(billing_errors_total{err_code=~"ERR-BILL-2017|ERR-BILL-2039|ERR-BILL-2045"}[5m])) by (err_code, org_id) > 5
```

## ClickHouse Diagnostic Query (Hot 30-Day Tier)
```sql
SELECT org_id, err_code, count() AS hits FROM otel_logs WHERE service = 'billing-engine' AND err_code IN ('ERR-BILL-2017', 'ERR-BILL-2039', 'ERR-BILL-2045') AND timestamp > now() - INTERVAL 1 HOUR GROUP BY org_id, err_code ORDER BY hits DESC;
```

## Triage Decision Checklist
1. Confirm alert scope: single `org_id` noisy neighbor vs. regional AZ issue vs. global control-plane regression.
2. Check Argo Rollouts deployment history over the last 60 minutes; if a 5% or 25% canary correlates with the error spike, trigger immediate rollback before deep root-cause debugging.
3. Correlate failing `trace_id` values inside ClickHouse (all error spans and >2,000ms latency outliers are guaranteed present by tail-based sampling).
4. Escalate to SEV-1 (15-minute PagerDuty ack SLA) if public API availability impacts >5% of traffic, payment processing halts, or unauthorized PII access is suspected.

---
doc_id: "pb-diag-webhook-dlq-depth"
title: "Diagnostic Playbook: Monitoring Per-Tenant Webhook DLQ & Circuit Breakers"
category: "runbooks"
service: "webhook-dispatcher"
doc_version: "1.2"
effective_date: "2026-09-20"
status: "active"
environment: "production"
audience: "engineering"
---

# Diagnostic Playbook: Monitoring Per-Tenant Webhook DLQ & Circuit Breakers

## Purpose & Target Service
- **Service:** `webhook-dispatcher`
- **Telemetry Stack:** Prometheus/Thanos (15s scrape) + ClickHouse (30-day hot NVMe, 100% error trace retention)

Pinpoints flapping merchant endpoints before or after tripping the 15-failure `ERR-WH-3022` circuit breaker so operators can run `veloctl dlq quarantine` and later replay at `--rate-limit 50/s`.

## Primary Prometheus Alert Expression (PromQL)
```promql
max(webhook_dlq_messages_queued) by (endpoint_id) > 5000
```

## ClickHouse Diagnostic Query (Hot 30-Day Tier)
```sql
SELECT endpoint_id, http_status, count() AS failures, avg(latency_ms) AS avg_ms FROM webhook_delivery_logs WHERE timestamp > now() - INTERVAL 15 MINUTE AND http_status >= 500 GROUP BY endpoint_id, http_status ORDER BY failures DESC LIMIT 20;
```

## Triage Decision Checklist
1. Confirm alert scope: single `org_id` noisy neighbor vs. regional AZ issue vs. global control-plane regression.
2. Check Argo Rollouts deployment history over the last 60 minutes; if a 5% or 25% canary correlates with the error spike, trigger immediate rollback before deep root-cause debugging.
3. Correlate failing `trace_id` values inside ClickHouse (all error spans and >2,000ms latency outliers are guaranteed present by tail-based sampling).
4. Escalate to SEV-1 (15-minute PagerDuty ack SLA) if public API availability impacts >5% of traffic, payment processing halts, or unauthorized PII access is suspected.

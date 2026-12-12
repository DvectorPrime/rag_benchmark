---
doc_id: "pb-diag-gateway-504-timeouts"
title: "Diagnostic Playbook: Tracing Upstream gRPC 15s Deadlines (ERR-GW-4029)"
category: "runbooks"
service: "api-gateway"
doc_version: "1.2"
effective_date: "2026-09-20"
status: "active"
environment: "production"
audience: "engineering"
---

# Diagnostic Playbook: Tracing Upstream gRPC 15s Deadlines (ERR-GW-4029)

## Purpose & Target Service
- **Service:** `api-gateway`
- **Telemetry Stack:** Prometheus/Thanos (15s scrape) + ClickHouse (30-day hot NVMe, 100% error trace retention)

Correlates 15,000ms gRPC deadline cancellations with downstream PgBouncer lock waits, slow SQL plans, or Envoy retry budget spikes.

## Primary Prometheus Alert Expression (PromQL)
```promql
histogram_quantile(0.99, sum(rate(envoy_upstream_rq_time_bucket{service="api-gateway"}[5m])) by (le, upstream_cluster)) > 10000
```

## ClickHouse Diagnostic Query (Hot 30-Day Tier)
```sql
SELECT trace_id, upstream_service, duration_ms, err_code FROM otel_traces WHERE err_code = 'ERR-GW-4029' AND timestamp > now() - INTERVAL 30 MINUTE ORDER BY duration_ms DESC LIMIT 25;
```

## Triage Decision Checklist
1. Confirm alert scope: single `org_id` noisy neighbor vs. regional AZ issue vs. global control-plane regression.
2. Check Argo Rollouts deployment history over the last 60 minutes; if a 5% or 25% canary correlates with the error spike, trigger immediate rollback before deep root-cause debugging.
3. Correlate failing `trace_id` values inside ClickHouse (all error spans and >2,000ms latency outliers are guaranteed present by tail-based sampling).
4. Escalate to SEV-1 (15-minute PagerDuty ack SLA) if public API availability impacts >5% of traffic, payment processing halts, or unauthorized PII access is suspected.

---
doc_id: "pb-diag-redis-hotkeys"
title: "Diagnostic Playbook: Redis L2 Rate-Limiter Memory & Eviction Diagnostics"
category: "runbooks"
service: "api-gateway"
doc_version: "1.2"
effective_date: "2026-09-20"
status: "active"
environment: "production"
audience: "engineering"
---

# Diagnostic Playbook: Redis L2 Rate-Limiter Memory & Eviction Diagnostics

## Purpose & Target Service
- **Service:** `api-gateway`
- **Telemetry Stack:** Prometheus/Thanos (15s scrape) + ClickHouse (30-day hot NVMe, 100% error trace retention)

Identifies runaway crawlers or unbatched loops saturating Redis L2 sliding-window shards and verifies `VELO_RL_FAIL_MODE` failover metrics.

## Primary Prometheus Alert Expression (PromQL)
```promql
redis_memory_fragmentation_ratio{cluster="redis-rl"} > 1.5 or rate(redis_evicted_keys_total{cluster="redis-rl"}[5m]) > 100
```

## ClickHouse Diagnostic Query (Hot 30-Day Tier)
```sql
SELECT org_id, count() AS reqs, countIf(status_code=429) AS throttled FROM gateway_access_logs WHERE timestamp > now() - INTERVAL 10 MINUTE GROUP BY org_id ORDER BY reqs DESC LIMIT 15;
```

## Triage Decision Checklist
1. Confirm alert scope: single `org_id` noisy neighbor vs. regional AZ issue vs. global control-plane regression.
2. Check Argo Rollouts deployment history over the last 60 minutes; if a 5% or 25% canary correlates with the error spike, trigger immediate rollback before deep root-cause debugging.
3. Correlate failing `trace_id` values inside ClickHouse (all error spans and >2,000ms latency outliers are guaranteed present by tail-based sampling).
4. Escalate to SEV-1 (15-minute PagerDuty ack SLA) if public API availability impacts >5% of traffic, payment processing halts, or unauthorized PII access is suspected.

---
doc_id: "pb-diag-postgres-wal-lag"
title: "Diagnostic Playbook: Patroni WAL Replication Lag & PgBouncer Pool Saturation"
category: "runbooks"
service: "data-pipeline"
doc_version: "1.2"
effective_date: "2026-09-20"
status: "active"
environment: "production"
audience: "engineering"
---

# Diagnostic Playbook: Patroni WAL Replication Lag & PgBouncer Pool Saturation

## Purpose & Target Service
- **Service:** `data-pipeline`
- **Telemetry Stack:** Prometheus/Thanos (15s scrape) + ClickHouse (30-day hot NVMe, 100% error trace retention)

Monitors synchronous standby WAL replay lag against the strict `<= 50MB` Patroni promotion gate and flags `idle in transaction` connections approaching the 15-second timeout.

## Primary Prometheus Alert Expression (PromQL)
```promql
pg_replication_lag_bytes{cluster="prod-ledger-us-east"} > 52428800
```

## ClickHouse Diagnostic Query (Hot 30-Day Tier)
```sql
SELECT datname, state, count() AS conns, max(age_seconds) AS max_age FROM pgbouncer_pool_snapshots WHERE timestamp > now() - INTERVAL 10 MINUTE GROUP BY datname, state;
```

## Triage Decision Checklist
1. Confirm alert scope: single `org_id` noisy neighbor vs. regional AZ issue vs. global control-plane regression.
2. Check Argo Rollouts deployment history over the last 60 minutes; if a 5% or 25% canary correlates with the error spike, trigger immediate rollback before deep root-cause debugging.
3. Correlate failing `trace_id` values inside ClickHouse (all error spans and >2,000ms latency outliers are guaranteed present by tail-based sampling).
4. Escalate to SEV-1 (15-minute PagerDuty ack SLA) if public API availability impacts >5% of traffic, payment processing halts, or unauthorized PII access is suspected.

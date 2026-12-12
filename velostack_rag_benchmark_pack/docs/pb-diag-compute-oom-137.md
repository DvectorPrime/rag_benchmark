---
doc_id: "pb-diag-compute-oom-137"
title: "Diagnostic Playbook: Investigating cgroup v2 OOMKills (Exit Code 137)"
category: "runbooks"
service: "compute-mesh"
doc_version: "1.2"
effective_date: "2026-09-20"
status: "active"
environment: "production"
audience: "engineering"
---

# Diagnostic Playbook: Investigating cgroup v2 OOMKills (Exit Code 137)

## Purpose & Target Service
- **Service:** `compute-mesh`
- **Telemetry Stack:** Prometheus/Thanos (15s scrape) + ClickHouse (30-day hot NVMe, 100% error trace retention)

Tracks pods approaching `memory.max` on Linux 6.6 cgroup v2 nodes before `ERR-MESH-7018` kernel termination and verifies `MALLOC_ARENA_MAX=2` tuning.

## Primary Prometheus Alert Expression (PromQL)
```promql
increase(kube_pod_container_status_terminated_reason{reason="OOMKilled"}[15m]) > 0
```

## ClickHouse Diagnostic Query (Hot 30-Day Tier)
```sql
SELECT pod_name, service, max(working_set_mb) AS peak_mb, any(limit_mb) AS limit_mb FROM k8s_memory_metrics WHERE timestamp > now() - INTERVAL 1 HOUR GROUP BY pod_name, service HAVING peak_mb > limit_mb * 0.90;
```

## Triage Decision Checklist
1. Confirm alert scope: single `org_id` noisy neighbor vs. regional AZ issue vs. global control-plane regression.
2. Check Argo Rollouts deployment history over the last 60 minutes; if a 5% or 25% canary correlates with the error spike, trigger immediate rollback before deep root-cause debugging.
3. Correlate failing `trace_id` values inside ClickHouse (all error spans and >2,000ms latency outliers are guaranteed present by tail-based sampling).
4. Escalate to SEV-1 (15-minute PagerDuty ack SLA) if public API availability impacts >5% of traffic, payment processing halts, or unauthorized PII access is suspected.

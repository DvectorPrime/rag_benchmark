---
doc_id: "pb-diag-kafka-consumer-lag"
title: "Diagnostic Playbook: Diagnosing Kafka Consumer Lag & Schema Violations"
category: "runbooks"
service: "data-pipeline"
doc_version: "1.2"
effective_date: "2026-09-20"
status: "active"
environment: "production"
audience: "engineering"
---

# Diagnostic Playbook: Diagnosing Kafka Consumer Lag & Schema Violations

## Purpose & Target Service
- **Service:** `data-pipeline`
- **Telemetry Stack:** Prometheus/Thanos (15s scrape) + ClickHouse (30-day hot NVMe, 100% error trace retention)

Separates uniform downstream Snowflake/Iceberg stalls (`ERR-PIPE-5012` / `ERR-PIPE-5031`) from single-partition poison-pill schema violations (`ERR-PIPE-5024`).

## Primary Prometheus Alert Expression (PromQL)
```promql
sum(kafka_consumergroup_lag{group="cg-billing-lakehouse-v2",topic="billing.events.v2"}) > 500000
```

## ClickHouse Diagnostic Query (Hot 30-Day Tier)
```sql
SELECT partition, min(offset) AS stuck_offset, any(err_code) AS err FROM pipeline_errors WHERE topic = 'billing.events.v2' AND timestamp > now() - INTERVAL 30 MINUTE GROUP BY partition;
```

## Triage Decision Checklist
1. Confirm alert scope: single `org_id` noisy neighbor vs. regional AZ issue vs. global control-plane regression.
2. Check Argo Rollouts deployment history over the last 60 minutes; if a 5% or 25% canary correlates with the error spike, trigger immediate rollback before deep root-cause debugging.
3. Correlate failing `trace_id` values inside ClickHouse (all error spans and >2,000ms latency outliers are guaranteed present by tail-based sampling).
4. Escalate to SEV-1 (15-minute PagerDuty ack SLA) if public API availability impacts >5% of traffic, payment processing halts, or unauthorized PII access is suspected.

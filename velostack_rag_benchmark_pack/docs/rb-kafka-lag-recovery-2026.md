---
doc_id: "rb-kafka-lag-recovery-2026"
title: "Runbook: Kafka Consumer Lag & Poison-Pill Recovery (v2.5)"
category: "runbooks"
service: "data-pipeline"
doc_version: "2.5"
effective_date: "2026-09-19"
status: "active"
environment: "production"
audience: "engineering"
---

# Runbook: Kafka Consumer Lag & Poison-Pill Recovery (v2.5)

## Trigger Thresholds
PagerDuty fires a **SEV-2** alert when consumer group `cg-billing-lakehouse-v2` accumulates lag exceeding **500,000 messages** or event-time delay exceeds **20 minutes** on topic `billing.events.v2` (32 partitions).

## Diagnosis Steps
1. Inspect lag per partition:
   ```bash
   kafka-consumer-groups.sh --bootstrap-server kafka-prod:9092 --describe --group cg-billing-lakehouse-v2
   ```
2. Distinguish between two root causes:
   - **Uniform lag across all 32 partitions:** Downstream sink bottleneck (Iceberg S3 throttling or Snowflake warehouse queuing) or rebalance storm (`ERR-PIPE-5012`).
   - **Single-partition stall (`CURRENT-OFFSET` frozen on 1 partition):** Poison-pill message causing repeated deserialization crashes (`ERR-PIPE-5024`).

## Recovery Procedure: Rebalance Storm
1. Lower `max.poll.records` from `500` to `100` and confirm `max.poll.interval.ms` is `300000` (5 minutes).
2. Confirm `partition.assignment.strategy` is set to `CooperativeStickyAssignor`.
3. Scale worker deployment replicas up to the partition ceiling (**maximum 32 replicas**—adding more than 32 pods yields idle consumers).

## Recovery Procedure: Poison-Pill Offset Skip
Never skip an offset on `billing.events.v2` without preserving the raw payload for reconciliation:
1. Extract the exact poison-pill message at `(partition P, offset O)` using `kcat -C -b kafka-prod:9092 -t billing.events.v2 -p P -o O -c 1 > /tmp/poison_P_O.bin`.
2. Upload the captured payload to `s3://velo-dlq-audit/poison-pills/` and open a Jira ticket in `DATA-INC` referencing the S3 URI (mandatory audit requirement).
3. Stop the consumer group, advance the single stalled partition by `+1` (`--shift-by 1`), and restart workers.
4. Verify lag drains at `> 5,000 msg/sec` and schedule a schema-fix backfill for the quarantined record.

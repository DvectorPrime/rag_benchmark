---
doc_id: "err-data-pipeline-2026"
title: "Data Pipeline & Lakehouse Error Reference (v2.3)"
category: "api_errors"
service: "data-pipeline"
doc_version: "2.3"
effective_date: "2026-06-18"
status: "active"
environment: "production"
audience: "engineering"
---

# Data Pipeline & Lakehouse Error Reference (v2.3)

## Overview
Covers ingestion, streaming ETL, Apache Iceberg compaction, and Snowflake warehouse synchronization errors emitted by `data-pipeline`.

## Detailed Error Specifications

### ERR-PIPE-5012 — Kafka Consumer Group Rebalance Storm

- **HTTP Status:** `503`
- **Retryable:** `Auto-recovered`
- **Alert Severity:** `High`
- **Component:** `kafka-ingest-workers`

**Summary & Root Cause**
Consumer instances repeatedly exceeded `max.poll.interval.ms` (default 300,000ms) while processing heavy micro-batches, causing the group coordinator to evict healthy workers and trigger continuous stop-the-world partition rebalances.

**Diagnostic Payload Example**
```json
{
  "error": {
    "code": "ERR-PIPE-5012",
    "group_id": "cg-billing-lakehouse-v2",
    "rebalances_10m": 14,
    "max_poll_interval_ms": 300000
  }
}
```

**Investigation Steps**
1. Check consumer lag metrics on `billing.events.v2`.
2. Inspect GC pause times and `max.poll.records` batch sizing in worker logs.

**Remediation & Prevention**
Reduce `max.poll.records` from 500 to 100, switch partition assignment strategy to `CooperativeStickyAssignor`, and follow `rb-kafka-lag-recovery-2026`.

### ERR-PIPE-5024 — Parquet Schema Evolution Incompatible Type Widening

- **HTTP Status:** `422`
- **Retryable:** `No`
- **Alert Severity:** `High`
- **Component:** `iceberg-compactor`

**Summary & Root Cause**
An upstream producer emitted a payload violating the Confluent Schema Registry `BACKWARD_TRANSITIVE` compatibility rule—most commonly narrowing `int64` to `int32`, renaming a required column without an alias, or changing a nested struct field to a primitive string.

**Diagnostic Payload Example**
```json
{
  "error": {
    "code": "ERR-PIPE-5024",
    "table": "iceberg.billing.ledger_entries",
    "column": "sequence_num",
    "expected": "long",
    "received": "int"
  }
}
```

**Investigation Steps**
1. Diff the producer Avro/Protobuf schema version against the registered schema ID.
2. Identify whether the offending records are parked in the `dlq.schema-violations` topic.

**Remediation & Prevention**
Roll back the breaking producer deploy or register a backward-compatible schema migration adding a nullable field. Replay quarantined records after deploying a transformer.

### ERR-PIPE-5031 — Snowflake External Table Sync Cold-Start Timeout

- **HTTP Status:** `504`
- **Retryable:** `Yes`
- **Alert Severity:** `Medium`
- **Component:** `warehouse-sync-orchestrator`

**Summary & Root Cause**
The 15-minute Snowflake external table refresh timed out after 180 seconds waiting for an auto-suspended `X-LARGE` analytics warehouse to resume under peak morning BI dashboard concurrency.

**Diagnostic Payload Example**
```json
{
  "error": {
    "code": "ERR-PIPE-5031",
    "warehouse": "VELO_BI_SYNC_WH",
    "timeout_seconds": 180,
    "queue_depth": 42
  }
}
```

**Investigation Steps**
Inspect Snowflake `QUERY_HISTORY` for `QUEUED_PROVISIONING_TIME` spikes during 08:00–10:00 UTC.

**Remediation & Prevention**
Enable multi-cluster auto-scaling (`MIN_CLUSTER_COUNT=1, MAX_CLUSTER_COUNT=3`) on `VELO_BI_SYNC_WH` and increase `AUTO_SUSPEND` from 60s to 300s during business hours.

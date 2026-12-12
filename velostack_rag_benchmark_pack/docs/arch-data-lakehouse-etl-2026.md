---
doc_id: "arch-data-lakehouse-etl-2026"
title: "Architecture Design: Real-Time Iceberg Lakehouse & Warehouse Sync (v2.2)"
category: "architecture"
service: "data-pipeline"
doc_version: "2.2"
effective_date: "2026-08-22"
status: "active"
environment: "production"
audience: "engineering"
---

# Architecture Design: Real-Time Iceberg Lakehouse & Warehouse Sync (v2.2)

## Streaming Pipeline Stages
1. **Event Bus:** Operational services emit Protobuf events to Kafka (`billing.events.v2`, 32 partitions) governed by Confluent Schema Registry with **`BACKWARD_TRANSITIVE`** compatibility enforcement (`ERR-PIPE-5024`).
2. **Micro-Batch Lakehouse Ingestion:** Apache Spark Structured Streaming consumes Kafka every **5 minutes**, deduplicates on `event_id`, and commits ACID snapshots into **Apache Iceberg** tables backed by S3 Parquet files.
3. **Compaction & Snapshot Expiry:** Nightly Iceberg maintenance merges small Parquet files into target 256MB blocks and expires snapshots older than 14 days (aligning with GDPR live erasure SLAs).
4. **Analytics Warehouse Sync:** Snowflake external tables refresh every **15 minutes** on `VELO_BI_SYNC_WH` (auto-scaling 1–3 clusters, 300s auto-suspend during peak UTC business hours to prevent `ERR-PIPE-5031`).

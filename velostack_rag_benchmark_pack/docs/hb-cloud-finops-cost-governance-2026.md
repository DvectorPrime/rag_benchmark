---
doc_id: "hb-cloud-finops-cost-governance-2026"
title: "Handbook: Cloud FinOps, Observability Cost Control & Tagging Policy"
category: "handbooks"
service: "observability-hub"
doc_version: "1.0"
effective_date: "2026-05-18"
status: "active"
environment: "production"
audience: "engineering"
---

# Handbook: Cloud FinOps, Observability Cost Control & Tagging Policy

## Cost Allocation & Primary Levers
Every AWS resource and Kubernetes namespace MUST carry `service`, `env`, `region`, and `cost_center` tags.
- **Observability Storage:** Moving from Elasticsearch to ClickHouse with tail-based trace sampling (100% errors, 100% >2s outliers, 5% healthy 2xx) reduced telemetry cost per million requests by 71% (`adr-002-clickhouse-telemetry-store`).
- **Warehouse Compute:** Snowflake `VELO_BI_SYNC_WH` uses `AUTO_SUSPEND=300s` during business hours and `60s` overnight to balance cold-start risk (`ERR-PIPE-5031`) against idle credit burn.
- **S3 Lakehouse Tiering:** Nightly Apache Iceberg compaction merges tiny files into 256MB Parquet blocks and expires snapshots older than 14 days to eliminate S3 GET/LIST waste.

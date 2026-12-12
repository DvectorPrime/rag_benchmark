---
doc_id: "cap-plan-data-pipeline-2026"
title: "Capacity & Scaling Plan: Kafka, Spark Iceberg & Snowflake Sync (H2 2026)"
category: "handbooks"
service: "data-pipeline"
doc_version: "1.0"
effective_date: "2026-10-02"
status: "active"
environment: "production"
audience: "engineering"
---

# Capacity & Scaling Plan: Kafka, Spark Iceberg & Snowflake Sync (H2 2026)

## Target Scale & Primary Bottleneck Profile
- **Service / Scope:** `data-pipeline`
- **Provisioned Target Scale:** 1.2M Protobuf events/min across 32 partitions per core topic
- **Core Scaling Architecture:** Apache Iceberg 256MB Parquet compaction + auto-scaling `VELO_BI_SYNC_WH`

## Headroom & Autoscaling Guardrails
1. **Steady-State Headroom:** Maintain at least **25% spare compute and IOPS capacity** in every availability zone so an unannounced single-AZ outage never triggers cascading overload while Karpenter provisions replacement nodes.
2. **Load-Test Verification:** Synthetic peak load tests at **1.5x Black Friday volume** run monthly in `staging` prior to quarterly capacity budget reviews.
3. **Failure Isolation:** All scaling thresholds respect strict tenant isolation boundaries—no single Enterprise or Growth customer burst may degrade p99 latency or error budgets for neighboring accounts (`pol-sla-enterprise-2026` 99.99% target).

## Q4 2026 – Q1 2027 Provisioning Milestones
- Review AWS Reserved Instance and Savings Plan commitments quarterly with Cloud FinOps (`hb-cloud-finops-cost-governance-2026`).
- Validate regional disaster recovery capacity targets (`RPO <= 5s`, `RTO <= 4m`) during each quarterly Chaos GameDay (`hb-chaos-gameday-testing-2026`).
- Track unit economics (compute + storage + KMS cost per 1M API calls) against Pricing v4.0 margin floors (`pol-api-rate-limits-pricing-2026`).

---
doc_id: "adr-007-iceberg-lakehouse-format"
title: "ADR-007: Standardizing on Apache Iceberg for S3 Analytical Lakehouse"
category: "architecture"
service: "data-pipeline"
doc_version: "1.0"
effective_date: "2025-07-15"
status: "active"
environment: "production"
audience: "engineering"
---

# ADR-007: Standardizing on Apache Iceberg for S3 Analytical Lakehouse

## Status & Metadata
- **Decision Status:** Accepted & Implemented (`active`)
- **Owning Service:** `data-pipeline`
- **Ratified Date:** `2025-07-15`
- **Reviewers:** Architecture Review Board (ARB), Security Engineering, SRE Leadership

## Context & Problem Statement
Raw partitioned Hive Parquet tables suffered from expensive S3 listing calls, lacked ACID snapshot isolation, and made GDPR row-level deletes slow and error-prone.

Prior to this decision, operational toil and tail-latency incidents during peak regional traffic demonstrated that incremental patches could not sustain VeloStack's 2026 growth targets (250k+ req/s regional gateway throughput and 99.99% Enterprise SLA). Engineering teams evaluated total cost of ownership, operational complexity during SEV-1 incidents, compliance auditability under SOC 2 Type II and GDPR, and developer ergonomics across internal services.

## Architectural Decision
Standardize analytical tables on Apache Iceberg with 5-minute Spark Structured Streaming commits, Confluent Schema Registry `BACKWARD_TRANSITIVE` validation, and 15-minute Snowflake external table sync.

## Consequences & Tradeoffs
Enabled atomic row-level GDPR erasures within the 14-day live SLA and cut Snowflake refresh scan overhead by 62%. Requires nightly compaction jobs to merge small Parquet files into 256MB blocks.

### Operational Safeguards Required
1. Automated synthetic canaries run every 60 seconds across all three sovereign regions (`us-east-1`, `eu-central-1`, `ap-southeast-1`) validating compliance with this ADR's invariants.
2. Any temporary deviation during an active SEV-1 incident requires a documented follow-up remediation ticket in Jira within 48 business hours.
3. Runbooks and CLI tooling (`veloctl`) encode the guardrails from this decision directly into pre-flight validation checks so manual operator error cannot silently bypass safety thresholds.

## Alternatives Considered and Rejected
- Delta Lake OSS (rejected: tighter coupling to Databricks runtime for advanced liquid clustering)
- Apache Hudi (rejected: higher operational complexity tuning MOR vs COW compaction)

## Verification & Audit Criteria
Compliance with this ADR is audited quarterly during the Engineering Reliability Review and verified via automated Open Policy Agent (OPA) checks in CI/CD pipelines before production Terraform and Helm releases are permitted to roll out.

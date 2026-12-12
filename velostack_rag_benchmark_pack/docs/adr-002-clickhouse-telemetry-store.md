---
doc_id: "adr-002-clickhouse-telemetry-store"
title: "ADR-002: Selecting ClickHouse Over Elasticsearch for Logs and Traces"
category: "architecture"
service: "observability-hub"
doc_version: "1.0"
effective_date: "2025-09-04"
status: "active"
environment: "production"
audience: "engineering"
---

# ADR-002: Selecting ClickHouse Over Elasticsearch for Logs and Traces

## Status & Metadata
- **Decision Status:** Accepted & Implemented (`active`)
- **Owning Service:** `observability-hub`
- **Ratified Date:** `2025-09-04`
- **Reviewers:** Architecture Review Board (ARB), Security Engineering, SRE Leadership

## Context & Problem Statement
Elasticsearch cluster memory and JVM heap costs grew 4.2x faster than API revenue as trace volume crossed 18 TB/day.

Prior to this decision, operational toil and tail-latency incidents during peak regional traffic demonstrated that incremental patches could not sustain VeloStack's 2026 growth targets (250k+ req/s regional gateway throughput and 99.99% Enterprise SLA). Engineering teams evaluated total cost of ownership, operational complexity during SEV-1 incidents, compliance auditability under SOC 2 Type II and GDPR, and developer ergonomics across internal services.

## Architectural Decision
Adopt ClickHouse backed by regional OpenTelemetry Collectors with inline PII redaction, 30-day NVMe hot storage, 365-day S3 cold tiering, and tail-based sampling (100% errors, 100% >2s outliers, 5% healthy 2xx).

## Consequences & Tradeoffs
Reduced monthly observability storage spend by 71% and improved p95 `trace_id` aggregation queries from 4.8s to 310ms. Required retraining engineers from Lucene DSL to SQL.

### Operational Safeguards Required
1. Automated synthetic canaries run every 60 seconds across all three sovereign regions (`us-east-1`, `eu-central-1`, `ap-southeast-1`) validating compliance with this ADR's invariants.
2. Any temporary deviation during an active SEV-1 incident requires a documented follow-up remediation ticket in Jira within 48 business hours.
3. Runbooks and CLI tooling (`veloctl`) encode the guardrails from this decision directly into pre-flight validation checks so manual operator error cannot silently bypass safety thresholds.

## Alternatives Considered and Rejected
- Elasticsearch with frozen tiers (rejected: high RAM-to-disk ratio)
- Grafana Loki + Tempo (rejected: slower ad-hoc high-cardinality group-bys across org_id and err_code)
- Datadog SaaS (rejected: $1.8M/yr projected ingest spend at scale)

## Verification & Audit Criteria
Compliance with this ADR is audited quarterly during the Engineering Reliability Review and verified via automated Open Policy Agent (OPA) checks in CI/CD pipelines before production Terraform and Helm releases are permitted to roll out.

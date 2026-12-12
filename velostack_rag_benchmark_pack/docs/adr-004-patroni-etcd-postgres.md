---
doc_id: "adr-004-patroni-etcd-postgres"
title: "ADR-004: Self-Managed Patroni + etcd PostgreSQL Clusters Over Managed RDS"
category: "architecture"
service: "data-pipeline"
doc_version: "1.0"
effective_date: "2025-08-19"
status: "active"
environment: "production"
audience: "engineering"
---

# ADR-004: Self-Managed Patroni + etcd PostgreSQL Clusters Over Managed RDS

## Status & Metadata
- **Decision Status:** Accepted & Implemented (`active`)
- **Owning Service:** `data-pipeline`
- **Ratified Date:** `2025-08-19`
- **Reviewers:** Architecture Review Board (ARB), Security Engineering, SRE Leadership

## Context & Problem Statement
Standard cloud-managed failover took 90–150 seconds with opaque DNS TTL lag and lacked granular WAL lag gates and custom PgBouncer pause hooks.

Prior to this decision, operational toil and tail-latency incidents during peak regional traffic demonstrated that incremental patches could not sustain VeloStack's 2026 growth targets (250k+ req/s regional gateway throughput and 99.99% Enterprise SLA). Engineering teams evaluated total cost of ownership, operational complexity during SEV-1 incidents, compliance auditability under SOC 2 Type II and GDPR, and developer ergonomics across internal services.

## Architectural Decision
Deploy PostgreSQL 16 with Patroni and 3-node etcd quorum per sovereign region (`us-east-1`, `eu-central-1`, `ap-southeast-1`), enforcing `<= 50MB` synchronous standby lag gates and `< 30s` automatic failover.

## Consequences & Tradeoffs
Cut unplanned failover RTO from 120s to <30s and allowed sub-4-second graceful planned switchovers via PgBouncer pausing (`rb-postgres-failover-2026`). Increased SRE ownership of kernel tuning and minor-version upgrades.

### Operational Safeguards Required
1. Automated synthetic canaries run every 60 seconds across all three sovereign regions (`us-east-1`, `eu-central-1`, `ap-southeast-1`) validating compliance with this ADR's invariants.
2. Any temporary deviation during an active SEV-1 incident requires a documented follow-up remediation ticket in Jira within 48 business hours.
3. Runbooks and CLI tooling (`veloctl`) encode the guardrails from this decision directly into pre-flight validation checks so manual operator error cannot silently bypass safety thresholds.

## Alternatives Considered and Rejected
- AWS Aurora PostgreSQL (rejected: proprietary storage pricing and cross-region sovereign audit friction)
- CockroachDB for primary ledger (rejected: higher write p99 latency on multi-row double-entry constraints)

## Verification & Audit Criteria
Compliance with this ADR is audited quarterly during the Engineering Reliability Review and verified via automated Open Policy Agent (OPA) checks in CI/CD pipelines before production Terraform and Helm releases are permitted to roll out.

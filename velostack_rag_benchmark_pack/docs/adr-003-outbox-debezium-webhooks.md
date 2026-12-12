---
doc_id: "adr-003-outbox-debezium-webhooks"
title: "ADR-003: Transactional Outbox and Debezium CDC for Webhook Emission"
category: "architecture"
service: "webhook-dispatcher"
doc_version: "1.0"
effective_date: "2025-11-08"
status: "active"
environment: "production"
audience: "engineering"
---

# ADR-003: Transactional Outbox and Debezium CDC for Webhook Emission

## Status & Metadata
- **Decision Status:** Accepted & Implemented (`active`)
- **Owning Service:** `webhook-dispatcher`
- **Ratified Date:** `2025-11-08`
- **Reviewers:** Architecture Review Board (ARB), Security Engineering, SRE Leadership

## Context & Problem Statement
Direct dual-writes (committing to PostgreSQL then publishing to Kafka) caused 0.03% phantom or lost billing webhooks during pod restarts.

Prior to this decision, operational toil and tail-latency incidents during peak regional traffic demonstrated that incremental patches could not sustain VeloStack's 2026 growth targets (250k+ req/s regional gateway throughput and 99.99% Enterprise SLA). Engineering teams evaluated total cost of ownership, operational complexity during SEV-1 incidents, compliance auditability under SOC 2 Type II and GDPR, and developer ergonomics across internal services.

## Architectural Decision
Write all webhook events into `domain_events_outbox` inside the originating PostgreSQL ACID transaction and stream WAL changes via Debezium into Kafka `webhooks.outbound.v2`.

## Consequences & Tradeoffs
Guaranteed at-least-once delivery with zero dual-write drift and <150ms p95 CDC latency. Added operational dependency on logical replication slots and Debezium heartbeat monitoring.

### Operational Safeguards Required
1. Automated synthetic canaries run every 60 seconds across all three sovereign regions (`us-east-1`, `eu-central-1`, `ap-southeast-1`) validating compliance with this ADR's invariants.
2. Any temporary deviation during an active SEV-1 incident requires a documented follow-up remediation ticket in Jira within 48 business hours.
3. Runbooks and CLI tooling (`veloctl`) encode the guardrails from this decision directly into pre-flight validation checks so manual operator error cannot silently bypass safety thresholds.

## Alternatives Considered and Rejected
- Two-Phase Commit XA transactions (rejected: severe lock contention and unsupported in Kafka)
- Application-level polling cron (rejected: high DB read load and >5s dispatch latency)

## Verification & Audit Criteria
Compliance with this ADR is audited quarterly during the Engineering Reliability Review and verified via automated Open Policy Agent (OPA) checks in CI/CD pipelines before production Terraform and Helm releases are permitted to roll out.

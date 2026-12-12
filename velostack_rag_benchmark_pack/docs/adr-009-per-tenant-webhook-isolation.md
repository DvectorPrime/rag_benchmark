---
doc_id: "adr-009-per-tenant-webhook-isolation"
title: "ADR-009: Sharded Per-Tenant Webhook Queues & Circuit Breakers"
category: "architecture"
service: "webhook-dispatcher"
doc_version: "1.0"
effective_date: "2026-06-11"
status: "active"
environment: "production"
audience: "engineering"
---

# ADR-009: Sharded Per-Tenant Webhook Queues & Circuit Breakers

## Status & Metadata
- **Decision Status:** Accepted & Implemented (`active`)
- **Owning Service:** `webhook-dispatcher`
- **Ratified Date:** `2026-06-11`
- **Reviewers:** Architecture Review Board (ARB), Security Engineering, SRE Leadership

## Context & Problem Statement
A single flapping merchant caused 1.8M retries in June 2026, starving shared worker goroutines for 112 minutes (`pm-2026-06-webhook-storm`).

Prior to this decision, operational toil and tail-latency incidents during peak regional traffic demonstrated that incremental patches could not sustain VeloStack's 2026 growth targets (250k+ req/s regional gateway throughput and 99.99% Enterprise SLA). Engineering teams evaluated total cost of ownership, operational complexity during SEV-1 incidents, compliance auditability under SOC 2 Type II and GDPR, and developer ergonomics across internal services.

## Architectural Decision
Isolate dispatch queues per `tenant_endpoint_id` (max 25 concurrent deliveries), enforce +/-20% jittered backoff across 7 attempts, and trip a circuit breaker (`ERR-WH-3022`) after 15 consecutive failures into a 72-hour DLQ.

## Consequences & Tradeoffs
Prevented noisy-neighbor contagion completely across 23 merchant outages in Q3 2026 (`slo-report-q3-2026`). Increased Redis state footprint by ~1.2GB per region.

### Operational Safeguards Required
1. Automated synthetic canaries run every 60 seconds across all three sovereign regions (`us-east-1`, `eu-central-1`, `ap-southeast-1`) validating compliance with this ADR's invariants.
2. Any temporary deviation during an active SEV-1 incident requires a documented follow-up remediation ticket in Jira within 48 business hours.
3. Runbooks and CLI tooling (`veloctl`) encode the guardrails from this decision directly into pre-flight validation checks so manual operator error cannot silently bypass safety thresholds.

## Alternatives Considered and Rejected
- Separate Kafka topic per tenant (rejected: ZooKeeper/KRaft partition metadata explosion at 50k+ endpoints)
- AWS SQS per-tenant queues (rejected: high API cost and complex dynamic provisioning)

## Verification & Audit Criteria
Compliance with this ADR is audited quarterly during the Engineering Reliability Review and verified via automated Open Policy Agent (OPA) checks in CI/CD pipelines before production Terraform and Helm releases are permitted to roll out.

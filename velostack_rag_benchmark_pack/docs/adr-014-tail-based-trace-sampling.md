---
doc_id: "adr-014-tail-based-trace-sampling"
title: "ADR-014: Tail-Based OpenTelemetry Sampling Over Head-Based Sampling"
category: "architecture"
service: "observability-hub"
doc_version: "1.0"
effective_date: "2025-11-14"
status: "active"
environment: "production"
audience: "engineering"
---

# ADR-014: Tail-Based OpenTelemetry Sampling Over Head-Based Sampling

## Status & Metadata
- **Decision Status:** Accepted & Implemented (`active`)
- **Owning Service:** `observability-hub`
- **Ratified Date:** `2025-11-14`
- **Reviewers:** Architecture Review Board (ARB), Security Engineering, SRE Leadership

## Context & Problem Statement
Head-based 5% sampling dropped 95% of rare `ERR-GW-4029` timeout traces, leaving on-call engineers blind during intermittent incidents.

Prior to this decision, operational toil and tail-latency incidents during peak regional traffic demonstrated that incremental patches could not sustain VeloStack's 2026 growth targets (250k+ req/s regional gateway throughput and 99.99% Enterprise SLA). Engineering teams evaluated total cost of ownership, operational complexity during SEV-1 incidents, compliance auditability under SOC 2 Type II and GDPR, and developer ergonomics across internal services.

## Architectural Decision
Deploy stateful trace-ID-routed OTel Gateway Collectors buffering spans for 15 seconds to retain 100% of error traces, 100% of >2,000ms latency traces, and 5% of healthy 2xx traces.

## Consequences & Tradeoffs
Eliminated missing-trace blind spots during SEV-1/SEV-2 triage while keeping ClickHouse ingest volume flat. Added ~18GB RAM per collector tier for 15-second span buffering.

### Operational Safeguards Required
1. Automated synthetic canaries run every 60 seconds across all three sovereign regions (`us-east-1`, `eu-central-1`, `ap-southeast-1`) validating compliance with this ADR's invariants.
2. Any temporary deviation during an active SEV-1 incident requires a documented follow-up remediation ticket in Jira within 48 business hours.
3. Runbooks and CLI tooling (`veloctl`) encode the guardrails from this decision directly into pre-flight validation checks so manual operator error cannot silently bypass safety thresholds.

## Alternatives Considered and Rejected
- 100% unsampled retention (rejected: 14x higher storage cost)
- Dynamic head-based sampling per route (rejected: still misses rare tail failures on high-QPS endpoints)

## Verification & Audit Criteria
Compliance with this ADR is audited quarterly during the Engineering Reliability Review and verified via automated Open Policy Agent (OPA) checks in CI/CD pipelines before production Terraform and Helm releases are permitted to roll out.

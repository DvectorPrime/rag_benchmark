---
doc_id: "adr-005-hybrid-l1-l2-rate-limiter"
title: "ADR-005: Hybrid Envoy WASM L1 + Redis Lua L2 Rate Limiting"
category: "architecture"
service: "api-gateway"
doc_version: "1.0"
effective_date: "2026-01-22"
status: "active"
environment: "production"
audience: "engineering"
---

# ADR-005: Hybrid Envoy WASM L1 + Redis Lua L2 Rate Limiting

## Status & Metadata
- **Decision Status:** Accepted & Implemented (`active`)
- **Owning Service:** `api-gateway`
- **Ratified Date:** `2026-01-22`
- **Reviewers:** Architecture Review Board (ARB), Security Engineering, SRE Leadership

## Context & Problem Statement
Synchronous Redis calls on every gateway request added 3–6ms p99 latency and created a hard availability dependency on Redis clusters.

Prior to this decision, operational toil and tail-latency incidents during peak regional traffic demonstrated that incremental patches could not sustain VeloStack's 2026 growth targets (250k+ req/s regional gateway throughput and 99.99% Enterprise SLA). Engineering teams evaluated total cost of ownership, operational complexity during SEV-1 incidents, compliance auditability under SOC 2 Type II and GDPR, and developer ergonomics across internal services.

## Architectural Decision
Implement an L1 in-memory token bucket inside Envoy WASM syncing counters asynchronously every 1 second to L2 Redis 7.2 Lua sliding-window counters, paired with `VELO_RL_FAIL_MODE` (`open` on public API, `closed` on auth login).

## Consequences & Tradeoffs
Achieved 250k req/s per region at <1.8ms p99 overhead and survived the Aug 2026 Redis fragmentation spike with zero public downtime (`pm-2026-08-redis-fragmentation`). Accepts up to ~3% burst overshoot during 1-second sync windows.

### Operational Safeguards Required
1. Automated synthetic canaries run every 60 seconds across all three sovereign regions (`us-east-1`, `eu-central-1`, `ap-southeast-1`) validating compliance with this ADR's invariants.
2. Any temporary deviation during an active SEV-1 incident requires a documented follow-up remediation ticket in Jira within 48 business hours.
3. Runbooks and CLI tooling (`veloctl`) encode the guardrails from this decision directly into pre-flight validation checks so manual operator error cannot silently bypass safety thresholds.

## Alternatives Considered and Rejected
- Pure Redis synchronous sliding window (rejected: single point of latency amplification)
- Pure local per-pod limits (rejected: unfair throttling when GeoDNS load imbalances occur)

## Verification & Audit Criteria
Compliance with this ADR is audited quarterly during the Engineering Reliability Review and verified via automated Open Policy Agent (OPA) checks in CI/CD pipelines before production Terraform and Helm releases are permitted to roll out.

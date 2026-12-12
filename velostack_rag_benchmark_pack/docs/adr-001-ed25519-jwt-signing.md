---
doc_id: "adr-001-ed25519-jwt-signing"
title: "ADR-001: Adopting Ed25519 Over RS256 for Access Token Signing"
category: "architecture"
service: "auth-service"
doc_version: "1.0"
effective_date: "2025-10-12"
status: "active"
environment: "production"
audience: "engineering"
---

# ADR-001: Adopting Ed25519 Over RS256 for Access Token Signing

## Status & Metadata
- **Decision Status:** Accepted & Implemented (`active`)
- **Owning Service:** `auth-service`
- **Ratified Date:** `2025-10-12`
- **Reviewers:** Architecture Review Board (ARB), Security Engineering, SRE Leadership

## Context & Problem Statement
RS256 2048-bit verification consumed 14% of API Gateway Envoy CPU at 200k req/s and produced bulky 780-byte tokens.

Prior to this decision, operational toil and tail-latency incidents during peak regional traffic demonstrated that incremental patches could not sustain VeloStack's 2026 growth targets (250k+ req/s regional gateway throughput and 99.99% Enterprise SLA). Engineering teams evaluated total cost of ownership, operational complexity during SEV-1 incidents, compliance auditability under SOC 2 Type II and GDPR, and developer ergonomics across internal services.

## Architectural Decision
Migrate all v3 access tokens to Ed25519 (`EdDSA`) with 15-minute TTL and 72-hour dual-key rotation windows via HashiCorp Vault Transit.

## Consequences & Tradeoffs
Verification throughput improved by 6.4x at the edge, JWT header+signature size shrank by 68%, and deterministic signing eliminated RNG-nonce side-channel classes. Legacy SDK v1/v2 clients required migration to SDK v3 (`guide-sdk-migration-v2-to-v3-2026`).

### Operational Safeguards Required
1. Automated synthetic canaries run every 60 seconds across all three sovereign regions (`us-east-1`, `eu-central-1`, `ap-southeast-1`) validating compliance with this ADR's invariants.
2. Any temporary deviation during an active SEV-1 incident requires a documented follow-up remediation ticket in Jira within 48 business hours.
3. Runbooks and CLI tooling (`veloctl`) encode the guardrails from this decision directly into pre-flight validation checks so manual operator error cannot silently bypass safety thresholds.

## Alternatives Considered and Rejected
- RS256 4096-bit (rejected: 3.1x slower verification)
- ES256 P-256 (rejected: NIST curve concerns and ECDSA k-nonce fragility)
- HS256 symmetric HMAC (rejected: requires distributing shared secrets to every edge POP)

## Verification & Audit Criteria
Compliance with this ADR is audited quarterly during the Engineering Reliability Review and verified via automated Open Policy Agent (OPA) checks in CI/CD pipelines before production Terraform and Helm releases are permitted to roll out.

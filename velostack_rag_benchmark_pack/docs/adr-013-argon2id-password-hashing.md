---
doc_id: "adr-013-argon2id-password-hashing"
title: "ADR-013: Migrating Interactive Password Storage from bcrypt to Argon2id"
category: "architecture"
service: "auth-service"
doc_version: "1.0"
effective_date: "2025-09-28"
status: "active"
environment: "production"
audience: "engineering"
---

# ADR-013: Migrating Interactive Password Storage from bcrypt to Argon2id

## Status & Metadata
- **Decision Status:** Accepted & Implemented (`active`)
- **Owning Service:** `auth-service`
- **Ratified Date:** `2025-09-28`
- **Reviewers:** Architecture Review Board (ARB), Security Engineering, SRE Leadership

## Context & Problem Statement
bcrypt's 72-byte input truncation and lower memory hardness made offline GPU cracking cheaper relative to modern memory-hard KDFs.

Prior to this decision, operational toil and tail-latency incidents during peak regional traffic demonstrated that incremental patches could not sustain VeloStack's 2026 growth targets (250k+ req/s regional gateway throughput and 99.99% Enterprise SLA). Engineering teams evaluated total cost of ownership, operational complexity during SEV-1 incidents, compliance auditability under SOC 2 Type II and GDPR, and developer ergonomics across internal services.

## Architectural Decision
Standardize on Argon2id (`m=65536` / 64 MiB, `t=3`, `p=4`) with transparent upgrade-on-login from legacy bcrypt hashes (`sec-encryption-standards-2026`).

## Consequences & Tradeoffs
Raised GPU cracking resistance substantially while keeping login verification CPU latency around 110ms per auth request. Dedicated isolated auth-hasher worker pods prevent login bursts from starving JWT issuance.

### Operational Safeguards Required
1. Automated synthetic canaries run every 60 seconds across all three sovereign regions (`us-east-1`, `eu-central-1`, `ap-southeast-1`) validating compliance with this ADR's invariants.
2. Any temporary deviation during an active SEV-1 incident requires a documented follow-up remediation ticket in Jira within 48 business hours.
3. Runbooks and CLI tooling (`veloctl`) encode the guardrails from this decision directly into pre-flight validation checks so manual operator error cannot silently bypass safety thresholds.

## Alternatives Considered and Rejected
- scrypt (rejected: harder parameter tuning across heterogeneous container memory limits)
- PBKDF2-SHA256 (rejected: weak resistance against ASIC/GPU attacks)

## Verification & Audit Criteria
Compliance with this ADR is audited quarterly during the Engineering Reliability Review and verified via automated Open Policy Agent (OPA) checks in CI/CD pipelines before production Terraform and Helm releases are permitted to roll out.

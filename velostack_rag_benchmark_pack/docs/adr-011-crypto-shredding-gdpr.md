---
doc_id: "adr-011-crypto-shredding-gdpr"
title: "ADR-011: Per-Tenant KMS Envelope Cryptographic Shredding for Backups"
category: "architecture"
service: "storage-vault"
doc_version: "1.0"
effective_date: "2026-02-11"
status: "active"
environment: "production"
audience: "engineering"
---

# ADR-011: Per-Tenant KMS Envelope Cryptographic Shredding for Backups

## Status & Metadata
- **Decision Status:** Accepted & Implemented (`active`)
- **Owning Service:** `storage-vault`
- **Ratified Date:** `2026-02-11`
- **Reviewers:** Architecture Review Board (ARB), Security Engineering, SRE Leadership

## Context & Problem Statement
Mutating immutable PostgreSQL WAL archives and S3 Glacier snapshots to fulfill GDPR Article 17 erasures risked corrupting disaster-recovery chains.

Prior to this decision, operational toil and tail-latency incidents during peak regional traffic demonstrated that incremental patches could not sustain VeloStack's 2026 growth targets (250k+ req/s regional gateway throughput and 99.99% Enterprise SLA). Engineering teams evaluated total cost of ownership, operational complexity during SEV-1 incidents, compliance auditability under SOC 2 Type II and GDPR, and developer ergonomics across internal services.

## Architectural Decision
Wrap each tenant's AES-256-GCM DEK in an isolated KMS key context; fulfill cold-backup erasure by destroying the tenant DEK wrapper within 30 calendar days (`sec-data-residency-gdpr-2026`).

## Consequences & Tradeoffs
Achieved provable cryptographic erasure of immutable backups while keeping RPO <= 5 seconds intact. Increased KMS API request volume by 22%, mitigated by 5-minute in-RAM DEK caching.

### Operational Safeguards Required
1. Automated synthetic canaries run every 60 seconds across all three sovereign regions (`us-east-1`, `eu-central-1`, `ap-southeast-1`) validating compliance with this ADR's invariants.
2. Any temporary deviation during an active SEV-1 incident requires a documented follow-up remediation ticket in Jira within 48 business hours.
3. Runbooks and CLI tooling (`veloctl`) encode the guardrails from this decision directly into pre-flight validation checks so manual operator error cannot silently bypass safety thresholds.

## Alternatives Considered and Rejected
- Rewriting historical snapshots daily (rejected: prohibitive compute cost and breaks WORM audit immutability)
- Shortening backup retention to 14 days (rejected: insufficient for delayed corruption detection)

## Verification & Audit Criteria
Compliance with this ADR is audited quarterly during the Engineering Reliability Review and verified via automated Open Policy Agent (OPA) checks in CI/CD pipelines before production Terraform and Helm releases are permitted to roll out.

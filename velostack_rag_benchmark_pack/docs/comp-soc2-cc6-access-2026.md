---
doc_id: "comp-soc2-cc6-access-2026"
title: "SOC 2 Type II Control Narrative: CC6 Logical & Physical Access (2026)"
category: "compliance_qa"
service: "auth-service"
doc_version: "2.0"
effective_date: "2026-08-20"
status: "active"
environment: "production"
audience: "security-and-auditors"
---

# SOC 2 Type II Control Narrative: CC6 Logical & Physical Access (2026)

## Control Scope & Governance
- **Control Owner:** Security, Compliance & Platform Reliability Engineering
- **Primary Technical Service:** `auth-service`
- **Effective Date:** `2026-08-20`
- **Status:** `active`

## Narrative & Technical Implementation
Documents evidence artifacts for AICPA Trust Services Criteria CC6.1–CC6.8: Teleport JIT 4-hour max leases, mandatory hardware FIDO2 WebAuthn MFA (SMS banned), Okta SCIM 15-minute offboarding, quarterly role recertification, and immutable WORM SQL transcripts for `prod-db-write`.

## Continuous Automated Evidence Collection
Rather than relying on point-in-time manual spreadsheets, VeloStack captures continuous audit evidence directly from production infrastructure:
1. **Identity & Access Evidence:** Teleport streams signed session start/end JSON events, peer approval IDs from `#sec-approvals`, and full `prod-db-write` SQL transcripts to immutable S3 Object-Lock storage (`velo-forensics-worm`).
2. **Encryption & Key Lifecycle Evidence:** HashiCorp Vault and AWS CloudTrail log every Ed25519 JWKS rotation, 30-day database root rotation, 90-day service key rotation, and GDPR DEK cryptographic shredding event.
3. **Reliability & Incident Evidence:** PagerDuty acknowledgment timestamps, ClickHouse SLO burn-rate alerts, and blameless postmortem tickets verify adherence to SEV-1 (15m ack) and patch remediation SLAs (Critical 24h, High 7d, Medium 30d, Low 90d).

## Exception Management
Any temporary deviation from documented controls requires a written risk-acceptance ticket approved jointly by the CISO and VP Engineering, with an explicit expiration date never exceeding 30 calendar days and compensating monitoring enabled in `observability-hub`.

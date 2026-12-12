---
doc_id: "comp-vendor-risk-management-2026"
title: "Third-Party Vendor Risk Assessment & Annual Review Policy (2026)"
category: "compliance_qa"
service: "observability-hub"
doc_version: "2.0"
effective_date: "2026-08-20"
status: "active"
environment: "production"
audience: "security-and-auditors"
---

# Third-Party Vendor Risk Assessment & Annual Review Policy (2026)

## Control Scope & Governance
- **Control Owner:** Security, Compliance & Platform Reliability Engineering
- **Primary Technical Service:** `observability-hub`
- **Effective Date:** `2026-08-20`
- **Status:** `active`

## Narrative & Technical Implementation
Governs onboarding of Tier-1 subprocessors handling customer data: requires current SOC 2 Type II or ISO 27001 certification, signed DPA with Standard Contractual Clauses, 24-hour breach notification clause, and annual security reassessment.

## Continuous Automated Evidence Collection
Rather than relying on point-in-time manual spreadsheets, VeloStack captures continuous audit evidence directly from production infrastructure:
1. **Identity & Access Evidence:** Teleport streams signed session start/end JSON events, peer approval IDs from `#sec-approvals`, and full `prod-db-write` SQL transcripts to immutable S3 Object-Lock storage (`velo-forensics-worm`).
2. **Encryption & Key Lifecycle Evidence:** HashiCorp Vault and AWS CloudTrail log every Ed25519 JWKS rotation, 30-day database root rotation, 90-day service key rotation, and GDPR DEK cryptographic shredding event.
3. **Reliability & Incident Evidence:** PagerDuty acknowledgment timestamps, ClickHouse SLO burn-rate alerts, and blameless postmortem tickets verify adherence to SEV-1 (15m ack) and patch remediation SLAs (Critical 24h, High 7d, Medium 30d, Low 90d).

## Exception Management
Any temporary deviation from documented controls requires a written risk-acceptance ticket approved jointly by the CISO and VP Engineering, with an explicit expiration date never exceeding 30 calendar days and compensating monitoring enabled in `observability-hub`.

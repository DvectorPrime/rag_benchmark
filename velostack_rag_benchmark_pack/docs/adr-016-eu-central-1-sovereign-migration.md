---
doc_id: "adr-016-eu-central-1-sovereign-migration"
title: "ADR-016: Migrating Primary EU Sovereign Region from Dublin to Frankfurt"
category: "architecture"
service: "storage-vault"
doc_version: "1.0"
effective_date: "2026-04-19"
status: "active"
environment: "production"
audience: "engineering"
---

# ADR-016: Migrating Primary EU Sovereign Region from Dublin to Frankfurt

## Status & Metadata
- **Decision Status:** Accepted & Implemented (`active`)
- **Owning Service:** `storage-vault`
- **Ratified Date:** `2026-04-19`
- **Reviewers:** Architecture Review Board (ARB), Security Engineering, SRE Leadership

## Context & Problem Statement
DACH and German BaFin-regulated enterprise prospects increasingly mandated mainland EU (`eu-central-1` Frankfurt) residency over Ireland (`eu-west-1`).

Prior to this decision, operational toil and tail-latency incidents during peak regional traffic demonstrated that incremental patches could not sustain VeloStack's 2026 growth targets (250k+ req/s regional gateway throughput and 99.99% Enterprise SLA). Engineering teams evaluated total cost of ownership, operational complexity during SEV-1 incidents, compliance auditability under SOC 2 Type II and GDPR, and developer ergonomics across internal services.

## Architectural Decision
Promote `eu-central-1` (Frankfurt) to primary EU sovereign production region effective July 1, 2026, retaining `eu-west-1` solely as DPO-gated catastrophic DR warm standby (`sec-data-residency-gdpr-2026`).

## Consequences & Tradeoffs
Unblocked 19 Enterprise deals representing $3.4M ARR while cutting median DACH API latency by 14ms. Required zero-downtime logical replication cutover completed in June 2026.

### Operational Safeguards Required
1. Automated synthetic canaries run every 60 seconds across all three sovereign regions (`us-east-1`, `eu-central-1`, `ap-southeast-1`) validating compliance with this ADR's invariants.
2. Any temporary deviation during an active SEV-1 incident requires a documented follow-up remediation ticket in Jira within 48 business hours.
3. Runbooks and CLI tooling (`veloctl`) encode the guardrails from this decision directly into pre-flight validation checks so manual operator error cannot silently bypass safety thresholds.

## Alternatives Considered and Rejected
- Operating dual active EU primaries simultaneously (rejected: doubled compliance audit scope and cross-border sync complexity)
- Maintaining Dublin primary with local edge caches only (rejected: did not satisfy BaFin data-at-rest residency clauses)

## Verification & Audit Criteria
Compliance with this ADR is audited quarterly during the Engineering Reliability Review and verified via automated Open Policy Agent (OPA) checks in CI/CD pipelines before production Terraform and Helm releases are permitted to roll out.

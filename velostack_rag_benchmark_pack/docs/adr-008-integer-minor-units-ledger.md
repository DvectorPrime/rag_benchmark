---
doc_id: "adr-008-integer-minor-units-ledger"
title: "ADR-008: Enforcing BIGINT Integer Minor Units Across All Billing APIs"
category: "architecture"
service: "billing-engine"
doc_version: "1.0"
effective_date: "2025-11-28"
status: "active"
environment: "production"
audience: "engineering"
---

# ADR-008: Enforcing BIGINT Integer Minor Units Across All Billing APIs

## Status & Metadata
- **Decision Status:** Accepted & Implemented (`active`)
- **Owning Service:** `billing-engine`
- **Ratified Date:** `2025-11-28`
- **Reviewers:** Architecture Review Board (ARB), Security Engineering, SRE Leadership

## Context & Problem Statement
Floating-point currency conversion caused a $14,200 JPY reconciliation mismatch in November 2025 (`pm-2025-11-ledger-rounding`).

Prior to this decision, operational toil and tail-latency incidents during peak regional traffic demonstrated that incremental patches could not sustain VeloStack's 2026 growth targets (250k+ req/s regional gateway throughput and 99.99% Enterprise SLA). Engineering teams evaluated total cost of ownership, operational complexity during SEV-1 incidents, compliance auditability under SOC 2 Type II and GDPR, and developer ergonomics across internal services.

## Architectural Decision
Store and transmit all monetary values strictly as `BIGINT` integer minor units validated against ISO-4217 exponents (`ERR-BILL-2023`), backed by deferred zero-sum double-entry constraints.

## Consequences & Tradeoffs
Eliminated rounding variance completely across 19 currencies. Required breaking API v4 schema migration and SDK `Money.from_major()` helper adoption.

### Operational Safeguards Required
1. Automated synthetic canaries run every 60 seconds across all three sovereign regions (`us-east-1`, `eu-central-1`, `ap-southeast-1`) validating compliance with this ADR's invariants.
2. Any temporary deviation during an active SEV-1 incident requires a documented follow-up remediation ticket in Jira within 48 business hours.
3. Runbooks and CLI tooling (`veloctl`) encode the guardrails from this decision directly into pre-flight validation checks so manual operator error cannot silently bypass safety thresholds.

## Alternatives Considered and Rejected
- PostgreSQL `NUMERIC(18,4)` (rejected: slower aggregation and still allowed ambiguous zero-decimal client inputs)
- String-encoded decimal JSON (rejected: inconsistent client parser rounding)

## Verification & Audit Criteria
Compliance with this ADR is audited quarterly during the Engineering Reliability Review and verified via automated Open Policy Agent (OPA) checks in CI/CD pipelines before production Terraform and Helm releases are permitted to roll out.

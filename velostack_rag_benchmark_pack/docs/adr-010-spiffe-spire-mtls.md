---
doc_id: "adr-010-spiffe-spire-mtls"
title: "ADR-010: SPIFFE/SPIRE Workload Identity for East-West mTLS"
category: "architecture"
service: "compute-mesh"
doc_version: "1.0"
effective_date: "2025-12-03"
status: "active"
environment: "production"
audience: "engineering"
---

# ADR-010: SPIFFE/SPIRE Workload Identity for East-West mTLS

## Status & Metadata
- **Decision Status:** Accepted & Implemented (`active`)
- **Owning Service:** `compute-mesh`
- **Ratified Date:** `2025-12-03`
- **Reviewers:** Architecture Review Board (ARB), Security Engineering, SRE Leadership

## Context & Problem Statement
Static long-lived internal TLS certificates created recurring expiration outages and relied on brittle VPC security-group IP rules.

Prior to this decision, operational toil and tail-latency incidents during peak regional traffic demonstrated that incremental patches could not sustain VeloStack's 2026 growth targets (250k+ req/s regional gateway throughput and 99.99% Enterprise SLA). Engineering teams evaluated total cost of ownership, operational complexity during SEV-1 incidents, compliance auditability under SOC 2 Type II and GDPR, and developer ergonomics across internal services.

## Architectural Decision
Deploy SPIRE Server and node DaemonSet Agents issuing 4-hour X.509 SVIDs rotated automatically at 50% lifetime (2 hours) via Envoy SDS.

## Consequences & Tradeoffs
Eliminated static internal certs and enabled cryptographic service-to-service authorization policies. Requires monitoring SPIRE Agent socket health to prevent `ERR-MESH-7026`.

### Operational Safeguards Required
1. Automated synthetic canaries run every 60 seconds across all three sovereign regions (`us-east-1`, `eu-central-1`, `ap-southeast-1`) validating compliance with this ADR's invariants.
2. Any temporary deviation during an active SEV-1 incident requires a documented follow-up remediation ticket in Jira within 48 business hours.
3. Runbooks and CLI tooling (`veloctl`) encode the guardrails from this decision directly into pre-flight validation checks so manual operator error cannot silently bypass safety thresholds.

## Alternatives Considered and Rejected
- Long-lived Cert-Manager CA certs (rejected: 90-day blast radius if pod compromised)
- Plaintext VPC-internal HTTP (rejected: fails Zero-Trust compliance)

## Verification & Audit Criteria
Compliance with this ADR is audited quarterly during the Engineering Reliability Review and verified via automated Open Policy Agent (OPA) checks in CI/CD pipelines before production Terraform and Helm releases are permitted to roll out.

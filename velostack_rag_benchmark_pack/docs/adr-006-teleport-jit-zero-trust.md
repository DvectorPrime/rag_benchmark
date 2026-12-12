---
doc_id: "adr-006-teleport-jit-zero-trust"
title: "ADR-006: Replacing Corporate VPN & SSH Bastions with Teleport JIT"
category: "architecture"
service: "auth-service"
doc_version: "1.0"
effective_date: "2025-10-29"
status: "active"
environment: "production"
audience: "engineering"
---

# ADR-006: Replacing Corporate VPN & SSH Bastions with Teleport JIT

## Status & Metadata
- **Decision Status:** Accepted & Implemented (`active`)
- **Owning Service:** `auth-service`
- **Ratified Date:** `2025-10-29`
- **Reviewers:** Architecture Review Board (ARB), Security Engineering, SRE Leadership

## Context & Problem Statement
Static SSH keys and 24-hour self-approved sudo leases created audit gaps for SOC 2 Type II and heightened lateral movement blast radius.

Prior to this decision, operational toil and tail-latency incidents during peak regional traffic demonstrated that incremental patches could not sustain VeloStack's 2026 growth targets (250k+ req/s regional gateway throughput and 99.99% Enterprise SLA). Engineering teams evaluated total cost of ownership, operational complexity during SEV-1 incidents, compliance auditability under SOC 2 Type II and GDPR, and developer ergonomics across internal services.

## Architectural Decision
Decommission OpenVPN and SSH bastions; mandate Teleport short-lived certificates (max 4-hour JIT lease), hardware FIDO2 WebAuthn MFA, and peer approval in `#sec-approvals` (`sec-access-control-rbac-2026`).

## Consequences & Tradeoffs
Achieved 100% session recording for `prod-db-write` and eliminated standing privileged keys. Added 2–5 minutes of approval latency for non-automated production changes.

### Operational Safeguards Required
1. Automated synthetic canaries run every 60 seconds across all three sovereign regions (`us-east-1`, `eu-central-1`, `ap-southeast-1`) validating compliance with this ADR's invariants.
2. Any temporary deviation during an active SEV-1 incident requires a documented follow-up remediation ticket in Jira within 48 business hours.
3. Runbooks and CLI tooling (`veloctl`) encode the guardrails from this decision directly into pre-flight validation checks so manual operator error cannot silently bypass safety thresholds.

## Alternatives Considered and Rejected
- AWS SSM Session Manager only (rejected: lacked unified Kubernetes + Postgres SQL transcript auditing)
- HashiCorp Boundary (rejected: immature Postgres wire-protocol recording at evaluation time)

## Verification & Audit Criteria
Compliance with this ADR is audited quarterly during the Engineering Reliability Review and verified via automated Open Policy Agent (OPA) checks in CI/CD pipelines before production Terraform and Helm releases are permitted to roll out.

---
doc_id: "adr-015-cgroup-v2-memory-governance"
title: "ADR-015: Standardizing Compute Mesh Nodes on Linux cgroup v2 & Guaranteed QoS"
category: "architecture"
service: "compute-mesh"
doc_version: "1.0"
effective_date: "2026-03-04"
status: "active"
environment: "production"
audience: "engineering"
---

# ADR-015: Standardizing Compute Mesh Nodes on Linux cgroup v2 & Guaranteed QoS

## Status & Metadata
- **Decision Status:** Accepted & Implemented (`active`)
- **Owning Service:** `compute-mesh`
- **Ratified Date:** `2026-03-04`
- **Reviewers:** Architecture Review Board (ARB), Security Engineering, SRE Leadership

## Context & Problem Statement
cgroup v1 page-cache accounting discrepancies caused unpredictable node-level kernel OOM kills affecting co-located payment pods.

Prior to this decision, operational toil and tail-latency incidents during peak regional traffic demonstrated that incremental patches could not sustain VeloStack's 2026 growth targets (250k+ req/s regional gateway throughput and 99.99% Enterprise SLA). Engineering teams evaluated total cost of ownership, operational complexity during SEV-1 incidents, compliance auditability under SOC 2 Type II and GDPR, and developer ergonomics across internal services.

## Architectural Decision
Upgrade all EKS worker AMIs to Linux 6.6 with unified cgroup v2, enforce Guaranteed QoS (`requests == limits`) on Tier-1 services, and inject `MALLOC_ARENA_MAX=2` into glibc containers.

## Consequences & Tradeoffs
Isolated OOMKills strictly to offending pods (`ERR-MESH-7018`, exit code 137) without destabilizing host kubelets or neighboring services.

### Operational Safeguards Required
1. Automated synthetic canaries run every 60 seconds across all three sovereign regions (`us-east-1`, `eu-central-1`, `ap-southeast-1`) validating compliance with this ADR's invariants.
2. Any temporary deviation during an active SEV-1 incident requires a documented follow-up remediation ticket in Jira within 48 business hours.
3. Runbooks and CLI tooling (`veloctl`) encode the guardrails from this decision directly into pre-flight validation checks so manual operator error cannot silently bypass safety thresholds.

## Alternatives Considered and Rejected
- Burstable QoS with swap enabled (rejected: unacceptable tail latency jitter on payment paths)
- Dedicated EC2 instances per microservice (rejected: 3.5x infrastructure waste)

## Verification & Audit Criteria
Compliance with this ADR is audited quarterly during the Engineering Reliability Review and verified via automated Open Policy Agent (OPA) checks in CI/CD pipelines before production Terraform and Helm releases are permitted to roll out.

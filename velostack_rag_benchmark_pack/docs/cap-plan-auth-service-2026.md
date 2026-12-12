---
doc_id: "cap-plan-auth-service-2026"
title: "Capacity & Scaling Plan: Auth Service Ed25519 & Argon2id Pools (H2 2026)"
category: "handbooks"
service: "auth-service"
doc_version: "1.0"
effective_date: "2026-10-02"
status: "active"
environment: "production"
audience: "engineering"
---

# Capacity & Scaling Plan: Auth Service Ed25519 & Argon2id Pools (H2 2026)

## Target Scale & Primary Bottleneck Profile
- **Service / Scope:** `auth-service`
- **Provisioned Target Scale:** 85k token verifications/s and 4k interactive Argon2id logins/s
- **Core Scaling Architecture:** Isolated password-hasher pods preventing login bursts from starving JWT issuance

## Headroom & Autoscaling Guardrails
1. **Steady-State Headroom:** Maintain at least **25% spare compute and IOPS capacity** in every availability zone so an unannounced single-AZ outage never triggers cascading overload while Karpenter provisions replacement nodes.
2. **Load-Test Verification:** Synthetic peak load tests at **1.5x Black Friday volume** run monthly in `staging` prior to quarterly capacity budget reviews.
3. **Failure Isolation:** All scaling thresholds respect strict tenant isolation boundaries—no single Enterprise or Growth customer burst may degrade p99 latency or error budgets for neighboring accounts (`pol-sla-enterprise-2026` 99.99% target).

## Q4 2026 – Q1 2027 Provisioning Milestones
- Review AWS Reserved Instance and Savings Plan commitments quarterly with Cloud FinOps (`hb-cloud-finops-cost-governance-2026`).
- Validate regional disaster recovery capacity targets (`RPO <= 5s`, `RTO <= 4m`) during each quarterly Chaos GameDay (`hb-chaos-gameday-testing-2026`).
- Track unit economics (compute + storage + KMS cost per 1M API calls) against Pricing v4.0 margin floors (`pol-api-rate-limits-pricing-2026`).

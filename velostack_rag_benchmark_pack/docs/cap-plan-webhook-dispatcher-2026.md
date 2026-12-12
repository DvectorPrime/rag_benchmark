---
doc_id: "cap-plan-webhook-dispatcher-2026"
title: "Capacity & Scaling Plan: Isolated Per-Tenant Webhook Workers (H2 2026)"
category: "handbooks"
service: "webhook-dispatcher"
doc_version: "1.0"
effective_date: "2026-10-02"
status: "active"
environment: "production"
audience: "engineering"
---

# Capacity & Scaling Plan: Isolated Per-Tenant Webhook Workers (H2 2026)

## Target Scale & Primary Bottleneck Profile
- **Service / Scope:** `webhook-dispatcher`
- **Provisioned Target Scale:** 120k outbound signed deliveries/s across 55k active merchant endpoints
- **Core Scaling Architecture:** Debezium CDC -> Kafka -> sharded Go worker pools with 72h DLQ

## Headroom & Autoscaling Guardrails
1. **Steady-State Headroom:** Maintain at least **25% spare compute and IOPS capacity** in every availability zone so an unannounced single-AZ outage never triggers cascading overload while Karpenter provisions replacement nodes.
2. **Load-Test Verification:** Synthetic peak load tests at **1.5x Black Friday volume** run monthly in `staging` prior to quarterly capacity budget reviews.
3. **Failure Isolation:** All scaling thresholds respect strict tenant isolation boundaries—no single Enterprise or Growth customer burst may degrade p99 latency or error budgets for neighboring accounts (`pol-sla-enterprise-2026` 99.99% target).

## Q4 2026 – Q1 2027 Provisioning Milestones
- Review AWS Reserved Instance and Savings Plan commitments quarterly with Cloud FinOps (`hb-cloud-finops-cost-governance-2026`).
- Validate regional disaster recovery capacity targets (`RPO <= 5s`, `RTO <= 4m`) during each quarterly Chaos GameDay (`hb-chaos-gameday-testing-2026`).
- Track unit economics (compute + storage + KMS cost per 1M API calls) against Pricing v4.0 margin floors (`pol-api-rate-limits-pricing-2026`).

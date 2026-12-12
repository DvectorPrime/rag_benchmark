---
doc_id: "hb-canary-deployment-rollouts-2026"
title: "Handbook: Production CI/CD, Canary Rollouts & Auto-Rollback Gates (2026)"
category: "handbooks"
service: "compute-mesh"
doc_version: "1.0"
effective_date: "2026-07-15"
status: "active"
environment: "production"
audience: "engineering"
---

# Handbook: Production CI/CD, Canary Rollouts & Auto-Rollback Gates (2026)

## Progressive Delivery Pipeline
All Tier-1 services (`api-gateway`, `auth-service`, `billing-engine`, `webhook-dispatcher`) deploy via Argo Rollouts across four gated traffic stages:
1. **Staging Verification (100% synthetic traffic):** Runs unit tests, TruffleHog secret scanning, Open Policy Agent (OPA) schema/ADR compliance checks, and chaos latency drills.
2. **Canary 5% (10 minutes):** Routes 5% of regional production traffic to the new container digest.
3. **Canary 25% (15 minutes):** Expands exposure while verifying ClickHouse error spans and p99 latency.
4. **Full Promotion 100%:** Completes rollout across AZs honoring `PodDisruptionBudget` (`minAvailable >= 75%`) and 90-second SIGTERM graceful drain (`rb-kubernetes-node-drain-2026`).

## Automated Rollback Triggers
Argo AnalysisTemplates abort and roll back automatically within 30 seconds if ANY gate breaches:
- HTTP 5xx rate increases by `> 0.25%` absolute over baseline.
- `ERR-AUTH-1019`, `ERR-GW-4029`, or `ERR-MESH-7018` (OOMKill exit 137) fires on canary pods.
- p99 latency degrades by `> 25%` compared to the stable ReplicaSet.

## Deployment Freezes
Production schema migrations and non-emergency deploys are frozen Fridays after 14:00 UTC and during peak Black Friday / end-of-quarter settlement closes unless approved by VP Engineering.

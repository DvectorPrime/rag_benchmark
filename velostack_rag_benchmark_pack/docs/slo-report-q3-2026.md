---
doc_id: "slo-report-q3-2026"
title: "Quarterly Reliability & SLO Performance Report — Q3 2026"
category: "postmortems_guides"
service: "observability-hub"
doc_version: "1.0"
effective_date: "2026-10-04"
status: "active"
environment: "production"
audience: "engineering"
---

# Quarterly Reliability & SLO Performance Report — Q3 2026

## Executive Reliability Summary (Jul – Sep 2026)
- **api-gateway:** `99.995%` availability (absorbed the Aug 4 Redis fragmentation event via `VELO_RL_FAIL_MODE=open` with zero customer-facing downtime; see `pm-2026-08-redis-fragmentation`).
- **auth-service:** `99.999%` availability (completed Q3 Ed25519 key rotation with 0 `ERR-AUTH-1019` errors).
- **billing-engine:** `99.999%` availability (zero reconciliation audit breaches).
- **webhook-dispatcher:** `99.997%` availability (circuit breakers automatically isolated 23 flapping merchant endpoints without affecting healthy traffic).
- **SLA Credits Issued (Q3 2026):** **$0** (all four core services exceeded the 99.99% Enterprise SLA threshold).

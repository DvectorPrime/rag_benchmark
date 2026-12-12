---
doc_id: "slo-report-q2-2026"
title: "Quarterly Reliability & SLO Performance Report — Q2 2026"
category: "postmortems_guides"
service: "observability-hub"
doc_version: "1.0"
effective_date: "2026-07-06"
status: "active"
environment: "production"
audience: "engineering"
---

# Quarterly Reliability & SLO Performance Report — Q2 2026

## Executive Reliability Summary (Apr – Jun 2026)
- **api-gateway:** `99.996%` availability (p99 latency `38ms`).
- **auth-service:** `99.999%` availability — zero incidents following the 72-hour JWKS overlap enforcement.
- **billing-engine:** `99.997%` availability (processed $1.42B GMV across 19 currencies).
- **webhook-dispatcher:** `99.914%` availability — degraded during the June 8 shared-pool retry storm (`pm-2026-06-webhook-storm`); architecture upgraded to per-tenant isolation and circuit breakers on June 14.
- **SLA Credits Issued (Q2 2026):** 9 Enterprise accounts received 10% credits for June webhook delays.

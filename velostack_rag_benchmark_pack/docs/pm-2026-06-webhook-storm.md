---
doc_id: "pm-2026-06-webhook-storm"
title: "Postmortem PM-2026-06: Shared Worker Pool Exhaustion During Merchant Webhook Storm"
category: "postmortems_guides"
service: "webhook-dispatcher"
doc_version: "1.0"
effective_date: "2026-06-14"
status: "active"
environment: "production"
audience: "engineering"
---

# Postmortem PM-2026-06: Shared Worker Pool Exhaustion During Merchant Webhook Storm

- **Incident Date:** June 8, 2026 (09:12 – 11:04 UTC)
- **Severity:** SEV-1
- **Duration:** 1 hour 52 minutes
- **Customer Impact:** Global webhook delivery p95 latency degraded from 320ms to 19 minutes across healthy merchants.

## Root Cause Analysis
A large e-commerce merchant suffered an origin database outage and began returning HTTP 503 after hanging for 28 seconds per request. At the time, `webhook-dispatcher` used a **shared Go worker pool** without per-tenant concurrency caps and retried on fixed intervals without randomized jitter. Over 3 hours, **1.8 million synchronized retries** piled up, pinning 98% of global delivery goroutines waiting on the dead merchant's TCP sockets and starving healthy tenants.

## Permanent Corrective Actions
1. **Per-Tenant Queue Isolation:** Replaced the global queue with sharded per-endpoint queues capped at 25 concurrent in-flight deliveries (`arch-webhook-delivery-engine-2026`).
2. **Circuit Breaker (`ERR-WH-3022`):** Automatic breaker trips after **15 consecutive 5xx responses or 10-second timeouts**, diverting events to a 72-hour DLQ.
3. **Jittered Exponential Backoff:** Added **+/- 20% jitter** across the 7-attempt backoff curve (`10s` to `6h`) and added throttled `veloctl dlq replay` CLI tooling (`rb-webhook-storm-mitigation-2026`).

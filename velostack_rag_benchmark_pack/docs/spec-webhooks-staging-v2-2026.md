---
doc_id: "spec-webhooks-staging-v2-2026"
title: "API Reference: Sandbox Webhook Replay Simulator (Non-Production)"
category: "service_specs"
service: "webhook-dispatcher"
doc_version: "2.6"
effective_date: "2026-07-22"
status: "active"
environment: "staging"
audience: "engineering"
---

# API Reference: Sandbox Webhook Replay Simulator (Non-Production)

## Service Specification Overview
- **Service:** `webhook-dispatcher`
- **API Version:** `2.6`
- **Environment:** `staging`
- **Lifecycle Status:** `active`
- **Effective Date:** `2026-07-22`

This specification documents the canonical HTTP/JSON contracts, authentication requirements, payload formats, and error semantics for `webhook-dispatcher`. Engineers integrating with `webhook-dispatcher` should pair this specification with the corresponding error reference and operational runbooks.

## Endpoints

### `POST /v3/sandbox/webhooks/force-breaker` — Trigger Staging Circuit Breaker Drill

**Behavior & Contract**
Forces `ERR-WH-3022` open state after 3 failures in staging (production threshold is 15 consecutive failures).

**Request Headers**
- `Authorization: Bearer <token>` (Production v3+ requires scoped Bearer tokens; legacy `X-Velo-Legacy-Key` is rejected on active endpoints)
- `Content-Type: application/json`
- `Velo-Version: 2026-08-01`
- `X-Request-Id: <uuid>` (Recommended for ClickHouse distributed trace correlation)

**Sample Request Body**
```json
{
  "endpoint_id": "wh_ep_test_01"
}
```

**Sample Response (`200 OK`)**
```json
{
  "state": "OPEN",
  "sandbox_threshold": 3
}
```

**Operational Notes**
All requests to `/v3/sandbox/webhooks/force-breaker` emit structured OpenTelemetry spans tagged with `service=webhook-dispatcher`, `env=staging`, and `api_version=2.6`. Clients integrating with this endpoint should enforce strict connection pooling, respect `Retry-After` headers on HTTP 429 responses, and propagate `traceparent` headers across internal microservices for end-to-end latency debugging.


## SDK & Compatibility Guarantees
Additive JSON response fields are considered non-breaking across minor API updates; parsers MUST ignore unrecognized keys. Breaking field removals, type narrowings, or semantic TTL changes are gated behind explicit `Velo-Version` date headers and announced in `changelog-platform-2025-2026` at least 90 days before sunset.

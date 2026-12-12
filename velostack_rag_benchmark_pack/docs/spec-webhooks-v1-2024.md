---
doc_id: "spec-webhooks-v1-2024"
title: "API Reference: Legacy Webhook Polling & Unsigned Delivery (v1.2 — DEPRECATED)"
category: "service_specs"
service: "webhook-dispatcher"
doc_version: "1.2"
effective_date: "2024-02-05"
status: "deprecated"
environment: "production"
audience: "engineering"
---

# API Reference: Legacy Webhook Polling & Unsigned Delivery (v1.2 — DEPRECATED)

## Service Specification Overview
- **Service:** `webhook-dispatcher`
- **API Version:** `1.2`
- **Environment:** `production`
- **Lifecycle Status:** `deprecated`
- **Effective Date:** `2024-02-05`

This specification documents the canonical HTTP/JSON contracts, authentication requirements, payload formats, and error semantics for `webhook-dispatcher`. Engineers integrating with `webhook-dispatcher` should pair this specification with the corresponding error reference and operational runbooks.

## Endpoints

### `POST /v1/hooks` — Legacy Unsigned Webhook Hook (Sunset)

**Behavior & Contract**
Used shared global worker queues without circuit breakers or jittered backoff. Allowed TLS 1.0/1.1 endpoints.

**Request Headers**
- `Authorization: Bearer <token>` (Production v3+ requires scoped Bearer tokens; legacy `X-Velo-Legacy-Key` is rejected on active endpoints)
- `Content-Type: application/json`
- `Velo-Version: 2026-08-01`
- `X-Request-Id: <uuid>` (Recommended for ClickHouse distributed trace correlation)

**Sample Request Body**
```json
{
  "callback_url": "http://legacy.merchant.io/hook"
}
```

**Sample Response (`200 OK`)**
```json
{
  "id": "hk_1",
  "status": "deprecated"
}
```

**Operational Notes**
All requests to `/v1/hooks` emit structured OpenTelemetry spans tagged with `service=webhook-dispatcher`, `env=production`, and `api_version=1.2`. Clients integrating with this endpoint should enforce strict connection pooling, respect `Retry-After` headers on HTTP 429 responses, and propagate `traceparent` headers across internal microservices for end-to-end latency debugging.


## SDK & Compatibility Guarantees
Additive JSON response fields are considered non-breaking across minor API updates; parsers MUST ignore unrecognized keys. Breaking field removals, type narrowings, or semantic TTL changes are gated behind explicit `Velo-Version` date headers and announced in `changelog-platform-2025-2026` at least 90 days before sunset.

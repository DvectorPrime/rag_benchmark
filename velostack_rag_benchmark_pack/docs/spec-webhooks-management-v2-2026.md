---
doc_id: "spec-webhooks-management-v2-2026"
title: "API Reference: Webhook Endpoints, Subscriptions & DLQ (v2.6)"
category: "service_specs"
service: "webhook-dispatcher"
doc_version: "2.6"
effective_date: "2026-07-22"
status: "active"
environment: "production"
audience: "engineering"
---

# API Reference: Webhook Endpoints, Subscriptions & DLQ (v2.6)

## Service Specification Overview
- **Service:** `webhook-dispatcher`
- **API Version:** `2.6`
- **Environment:** `production`
- **Lifecycle Status:** `active`
- **Effective Date:** `2026-07-22`

This specification documents the canonical HTTP/JSON contracts, authentication requirements, payload formats, and error semantics for `webhook-dispatcher`. Engineers integrating with `webhook-dispatcher` should pair this specification with the corresponding error reference and operational runbooks.

## Endpoints

### `POST /v3/webhooks/endpoints` — Register Isolated Per-Tenant Webhook Endpoint

**Behavior & Contract**
Creates a dedicated sharded delivery queue (max 25 concurrent deliveries, 10s HTTP timeout, 15-failure circuit breaker `ERR-WH-3022`). Supports `thin_payload_mode=true` for HIPAA and >512KB events (`ERR-WH-3005`).

**Request Headers**
- `Authorization: Bearer <token>` (Production v3+ requires scoped Bearer tokens; legacy `X-Velo-Legacy-Key` is rejected on active endpoints)
- `Content-Type: application/json`
- `Velo-Version: 2026-08-01`
- `X-Request-Id: <uuid>` (Recommended for ClickHouse distributed trace correlation)

**Sample Request Body**
```json
{
  "url": "https://api.merchant.io/velo-hook",
  "events": [
    "charge.captured",
    "refund.settled"
  ],
  "thin_payload_mode": true
}
```

**Sample Response (`200 OK`)**
```json
{
  "endpoint_id": "wh_ep_4410",
  "signing_secret": "whsec_live_...",
  "tls_minimum": "TLSv1.2"
}
```

**Operational Notes**
All requests to `/v3/webhooks/endpoints` emit structured OpenTelemetry spans tagged with `service=webhook-dispatcher`, `env=production`, and `api_version=2.6`. Clients integrating with this endpoint should enforce strict connection pooling, respect `Retry-After` headers on HTTP 429 responses, and propagate `traceparent` headers across internal microservices for end-to-end latency debugging.
### `POST /v3/webhooks/endpoints/{id}/rotate-secret` — Zero-Downtime 24-Hour Dual-Secret Rotation

**Behavior & Contract**
Generates a new HMAC-SHA256 signing secret while emitting both old and new `v1=` signatures in `X-Velo-Signature-256` for 24 hours.

**Request Headers**
- `Authorization: Bearer <token>` (Production v3+ requires scoped Bearer tokens; legacy `X-Velo-Legacy-Key` is rejected on active endpoints)
- `Content-Type: application/json`
- `Velo-Version: 2026-08-01`
- `X-Request-Id: <uuid>` (Recommended for ClickHouse distributed trace correlation)

**Sample Request Body**
```json
{
  "grace_period_hours": 24
}
```

**Sample Response (`200 OK`)**
```json
{
  "endpoint_id": "wh_ep_4410",
  "active_secrets": 2,
  "old_secret_expires_at": "2026-07-23T12:00:00Z"
}
```

**Operational Notes**
All requests to `/v3/webhooks/endpoints/{id}/rotate-secret` emit structured OpenTelemetry spans tagged with `service=webhook-dispatcher`, `env=production`, and `api_version=2.6`. Clients integrating with this endpoint should enforce strict connection pooling, respect `Retry-After` headers on HTTP 429 responses, and propagate `traceparent` headers across internal microservices for end-to-end latency debugging.
### `GET /v3/webhooks/endpoints/{id}/dlq` — Inspect 72-Hour Dead-Letter Queue Backlog

**Behavior & Contract**
Lists undelivered events parked after circuit breaker trips or 7 exhausted jittered backoff retries.

**Request Headers**
- `Authorization: Bearer <token>` (Production v3+ requires scoped Bearer tokens; legacy `X-Velo-Legacy-Key` is rejected on active endpoints)
- `Content-Type: application/json`
- `Velo-Version: 2026-08-01`
- `X-Request-Id: <uuid>` (Recommended for ClickHouse distributed trace correlation)

**Sample Request Body**
```json
{}
```

**Sample Response (`200 OK`)**
```json
{
  "endpoint_id": "wh_ep_4410",
  "circuit_state": "OPEN",
  "queued_count": 4120,
  "oldest_event_age_hours": 3.2
}
```

**Operational Notes**
All requests to `/v3/webhooks/endpoints/{id}/dlq` emit structured OpenTelemetry spans tagged with `service=webhook-dispatcher`, `env=production`, and `api_version=2.6`. Clients integrating with this endpoint should enforce strict connection pooling, respect `Retry-After` headers on HTTP 429 responses, and propagate `traceparent` headers across internal microservices for end-to-end latency debugging.


## SDK & Compatibility Guarantees
Additive JSON response fields are considered non-breaking across minor API updates; parsers MUST ignore unrecognized keys. Breaking field removals, type narrowings, or semantic TTL changes are gated behind explicit `Velo-Version` date headers and announced in `changelog-platform-2025-2026` at least 90 days before sunset.

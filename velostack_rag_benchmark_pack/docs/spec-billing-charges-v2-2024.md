---
doc_id: "spec-billing-charges-v2-2024"
title: "API Reference: Legacy Billing Endpoints (v2.0 — DEPRECATED)"
category: "service_specs"
service: "billing-engine"
doc_version: "2.0"
effective_date: "2024-04-20"
status: "deprecated"
environment: "production"
audience: "engineering"
---

# API Reference: Legacy Billing Endpoints (v2.0 — DEPRECATED)

## Service Specification Overview
- **Service:** `billing-engine`
- **API Version:** `2.0`
- **Environment:** `production`
- **Lifecycle Status:** `deprecated`
- **Effective Date:** `2024-04-20`

This specification documents the canonical HTTP/JSON contracts, authentication requirements, payload formats, and error semantics for `billing-engine`. Engineers integrating with `billing-engine` should pair this specification with the corresponding error reference and operational runbooks.

## Endpoints

### `POST /v2/charges` — Legacy Decimal Charge Endpoint (Sunset)

**Behavior & Contract**
Accepted floating-point major unit amounts (`19.99`) and 12-hour idempotency keys without body hashing. Deprecated after `pm-2025-11-ledger-rounding`.

**Request Headers**
- `Authorization: Bearer <token>` (Production v3+ requires scoped Bearer tokens; legacy `X-Velo-Legacy-Key` is rejected on active endpoints)
- `Content-Type: application/json`
- `Velo-Version: 2026-08-01`
- `X-Request-Id: <uuid>` (Recommended for ClickHouse distributed trace correlation)

**Sample Request Body**
```json
{
  "amount": 19.99,
  "currency": "USD"
}
```

**Sample Response (`200 OK`)**
```json
{
  "id": "ch_legacy_1",
  "status": "succeeded"
}
```

**Operational Notes**
All requests to `/v2/charges` emit structured OpenTelemetry spans tagged with `service=billing-engine`, `env=production`, and `api_version=2.0`. Clients integrating with this endpoint should enforce strict connection pooling, respect `Retry-After` headers on HTTP 429 responses, and propagate `traceparent` headers across internal microservices for end-to-end latency debugging.
### `POST /v2/fx-quotes` — Legacy 900s FX Lock (Sunset)

**Behavior & Contract**
Provided 15-minute (900-second) FX rate locks with `auto_requote=true`.

**Request Headers**
- `Authorization: Bearer <token>` (Production v3+ requires scoped Bearer tokens; legacy `X-Velo-Legacy-Key` is rejected on active endpoints)
- `Content-Type: application/json`
- `Velo-Version: 2026-08-01`
- `X-Request-Id: <uuid>` (Recommended for ClickHouse distributed trace correlation)

**Sample Request Body**
```json
{
  "from": "EUR",
  "to": "USD"
}
```

**Sample Response (`200 OK`)**
```json
{
  "quote_id": "q_2024",
  "expires_in": 900
}
```

**Operational Notes**
All requests to `/v2/fx-quotes` emit structured OpenTelemetry spans tagged with `service=billing-engine`, `env=production`, and `api_version=2.0`. Clients integrating with this endpoint should enforce strict connection pooling, respect `Retry-After` headers on HTTP 429 responses, and propagate `traceparent` headers across internal microservices for end-to-end latency debugging.


## SDK & Compatibility Guarantees
Additive JSON response fields are considered non-breaking across minor API updates; parsers MUST ignore unrecognized keys. Breaking field removals, type narrowings, or semantic TTL changes are gated behind explicit `Velo-Version` date headers and announced in `changelog-platform-2025-2026` at least 90 days before sunset.

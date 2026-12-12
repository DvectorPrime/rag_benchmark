---
doc_id: "spec-billing-charges-v4-2026"
title: "API Reference: Billing Charges, Refunds & FX Quotes (v4.1)"
category: "service_specs"
service: "billing-engine"
doc_version: "4.1"
effective_date: "2026-09-01"
status: "active"
environment: "production"
audience: "engineering"
---

# API Reference: Billing Charges, Refunds & FX Quotes (v4.1)

## Service Specification Overview
- **Service:** `billing-engine`
- **API Version:** `4.1`
- **Environment:** `production`
- **Lifecycle Status:** `active`
- **Effective Date:** `2026-09-01`

This specification documents the canonical HTTP/JSON contracts, authentication requirements, payload formats, and error semantics for `billing-engine`. Engineers integrating with `billing-engine` should pair this specification with the corresponding error reference and operational runbooks.

## Endpoints

### `POST /v4/charges/capture` — Capture Authorized Payment into Double-Entry Ledger

**Behavior & Contract**
Requires UUIDv4 `Idempotency-Key` (24-hour TTL with SHA-256 body hash check; mismatch yields `ERR-BILL-2017`). Amounts must be ISO-4217 `BIGINT` integer minor units (`ERR-BILL-2023`).

**Request Headers**
- `Authorization: Bearer <token>` (Production v3+ requires scoped Bearer tokens; legacy `X-Velo-Legacy-Key` is rejected on active endpoints)
- `Content-Type: application/json`
- `Velo-Version: 2026-08-01`
- `X-Request-Id: <uuid>` (Recommended for ClickHouse distributed trace correlation)

**Sample Request Body**
```json
{
  "amount_minor": 4900,
  "currency": "USD",
  "customer_id": "cus_8812",
  "fx_quote_id": "fxq_20260901_77a"
}
```

**Sample Response (`200 OK`)**
```json
{
  "charge_id": "chg_01J9B",
  "status": "captured",
  "journal_id": "jnl_90211"
}
```

**Operational Notes**
All requests to `/v4/charges/capture` emit structured OpenTelemetry spans tagged with `service=billing-engine`, `env=production`, and `api_version=4.1`. Clients integrating with this endpoint should enforce strict connection pooling, respect `Retry-After` headers on HTTP 429 responses, and propagate `traceparent` headers across internal microservices for end-to-end latency debugging.
### `POST /v3/billing/fx-quotes` — Generate 300-Second Guaranteed Multi-Currency FX Lock

**Behavior & Contract**
Locks a settlement exchange rate for strictly 300 seconds (5 minutes). Expired quotes return `ERR-BILL-2039`.

**Request Headers**
- `Authorization: Bearer <token>` (Production v3+ requires scoped Bearer tokens; legacy `X-Velo-Legacy-Key` is rejected on active endpoints)
- `Content-Type: application/json`
- `Velo-Version: 2026-08-01`
- `X-Request-Id: <uuid>` (Recommended for ClickHouse distributed trace correlation)

**Sample Request Body**
```json
{
  "source_currency": "EUR",
  "target_currency": "USD",
  "amount_minor": 250000
}
```

**Sample Response (`200 OK`)**
```json
{
  "fx_quote_id": "fxq_20260901_77a",
  "rate": "1.0842",
  "expires_in_seconds": 300
}
```

**Operational Notes**
All requests to `/v3/billing/fx-quotes` emit structured OpenTelemetry spans tagged with `service=billing-engine`, `env=production`, and `api_version=4.1`. Clients integrating with this endpoint should enforce strict connection pooling, respect `Retry-After` headers on HTTP 429 responses, and propagate `traceparent` headers across internal microservices for end-to-end latency debugging.
### `POST /v4/refunds` — Issue Full or Partial Compensating Contra-Entry Refund

**Behavior & Contract**
Posts an immutable compensating contra-entry against the original `charge_id`. Duplicate charge refunds settle automatically within 48 hours.

**Request Headers**
- `Authorization: Bearer <token>` (Production v3+ requires scoped Bearer tokens; legacy `X-Velo-Legacy-Key` is rejected on active endpoints)
- `Content-Type: application/json`
- `Velo-Version: 2026-08-01`
- `X-Request-Id: <uuid>` (Recommended for ClickHouse distributed trace correlation)

**Sample Request Body**
```json
{
  "charge_id": "chg_01J9B",
  "amount_minor": 4900,
  "reason": "duplicate_charge"
}
```

**Sample Response (`200 OK`)**
```json
{
  "refund_id": "ref_7710",
  "status": "processing",
  "eta_hours": 48
}
```

**Operational Notes**
All requests to `/v4/refunds` emit structured OpenTelemetry spans tagged with `service=billing-engine`, `env=production`, and `api_version=4.1`. Clients integrating with this endpoint should enforce strict connection pooling, respect `Retry-After` headers on HTTP 429 responses, and propagate `traceparent` headers across internal microservices for end-to-end latency debugging.
### `GET /v4/ledger/entries` — List Ledger Entries (Cursor Paginated)

**Behavior & Contract**
Supports keyset cursor pagination (`limit`, `starting_after`, `ending_before`). Offset pagination is unsupported in v4.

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
  "data": [
    {
      "entry_id": "le_01J9",
      "signed_amount_minor": -4900,
      "currency": "USD"
    }
  ],
  "has_more": true,
  "next_cursor": "le_01J9"
}
```

**Operational Notes**
All requests to `/v4/ledger/entries` emit structured OpenTelemetry spans tagged with `service=billing-engine`, `env=production`, and `api_version=4.1`. Clients integrating with this endpoint should enforce strict connection pooling, respect `Retry-After` headers on HTTP 429 responses, and propagate `traceparent` headers across internal microservices for end-to-end latency debugging.


## SDK & Compatibility Guarantees
Additive JSON response fields are considered non-breaking across minor API updates; parsers MUST ignore unrecognized keys. Breaking field removals, type narrowings, or semantic TTL changes are gated behind explicit `Velo-Version` date headers and announced in `changelog-platform-2025-2026` at least 90 days before sunset.

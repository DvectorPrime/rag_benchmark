---
doc_id: "spec-billing-staging-v4-2026"
title: "API Reference: Sandbox Billing Test Cards & Mock FX (Non-Production)"
category: "service_specs"
service: "billing-engine"
doc_version: "4.1"
effective_date: "2026-09-01"
status: "active"
environment: "staging"
audience: "engineering"
---

# API Reference: Sandbox Billing Test Cards & Mock FX (Non-Production)

## Service Specification Overview
- **Service:** `billing-engine`
- **API Version:** `4.1`
- **Environment:** `staging`
- **Lifecycle Status:** `active`
- **Effective Date:** `2026-09-01`

This specification documents the canonical HTTP/JSON contracts, authentication requirements, payload formats, and error semantics for `billing-engine`. Engineers integrating with `billing-engine` should pair this specification with the corresponding error reference and operational runbooks.

## Endpoints

### `POST /v4/sandbox/simulate-decline` — Simulate Card Network Soft/Hard Declines in Staging

**Behavior & Contract**
Triggers deterministic `ERR-BILL-2045` velocity blocks or `ERR-BILL-2017` idempotency conflicts in staging without real settlement.

**Request Headers**
- `Authorization: Bearer <token>` (Production v3+ requires scoped Bearer tokens; legacy `X-Velo-Legacy-Key` is rejected on active endpoints)
- `Content-Type: application/json`
- `Velo-Version: 2026-08-01`
- `X-Request-Id: <uuid>` (Recommended for ClickHouse distributed trace correlation)

**Sample Request Body**
```json
{
  "scenario": "velocity_cap_12"
}
```

**Sample Response (`200 OK`)**
```json
{
  "simulated": true,
  "error_code": "ERR-BILL-2045"
}
```

**Operational Notes**
All requests to `/v4/sandbox/simulate-decline` emit structured OpenTelemetry spans tagged with `service=billing-engine`, `env=staging`, and `api_version=4.1`. Clients integrating with this endpoint should enforce strict connection pooling, respect `Retry-After` headers on HTTP 429 responses, and propagate `traceparent` headers across internal microservices for end-to-end latency debugging.


## SDK & Compatibility Guarantees
Additive JSON response fields are considered non-breaking across minor API updates; parsers MUST ignore unrecognized keys. Breaking field removals, type narrowings, or semantic TTL changes are gated behind explicit `Velo-Version` date headers and announced in `changelog-platform-2025-2026` at least 90 days before sunset.

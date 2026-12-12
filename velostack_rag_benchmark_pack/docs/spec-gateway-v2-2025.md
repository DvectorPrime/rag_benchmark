---
doc_id: "spec-gateway-v2-2025"
title: "API Reference: Legacy Offset-Paginated REST Gateway (v2.4 — DEPRECATED)"
category: "service_specs"
service: "api-gateway"
doc_version: "2.4"
effective_date: "2025-01-15"
status: "deprecated"
environment: "production"
audience: "engineering"
---

# API Reference: Legacy Offset-Paginated REST Gateway (v2.4 — DEPRECATED)

## Service Specification Overview
- **Service:** `api-gateway`
- **API Version:** `2.4`
- **Environment:** `production`
- **Lifecycle Status:** `deprecated`
- **Effective Date:** `2025-01-15`

This specification documents the canonical HTTP/JSON contracts, authentication requirements, payload formats, and error semantics for `api-gateway`. Engineers integrating with `api-gateway` should pair this specification with the corresponding error reference and operational runbooks.

## Endpoints

### `GET /v2/invoices` — Legacy Offset-Paginated Invoice Listing (Sunset)

**Behavior & Contract**
Accepted `?page=1&offset=500` and `X-Velo-Legacy-Key`. Removed in SDK v3 migration.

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
  "page": 1,
  "total": 9000,
  "items": []
}
```

**Operational Notes**
All requests to `/v2/invoices` emit structured OpenTelemetry spans tagged with `service=api-gateway`, `env=production`, and `api_version=2.4`. Clients integrating with this endpoint should enforce strict connection pooling, respect `Retry-After` headers on HTTP 429 responses, and propagate `traceparent` headers across internal microservices for end-to-end latency debugging.


## SDK & Compatibility Guarantees
Additive JSON response fields are considered non-breaking across minor API updates; parsers MUST ignore unrecognized keys. Breaking field removals, type narrowings, or semantic TTL changes are gated behind explicit `Velo-Version` date headers and announced in `changelog-platform-2025-2026` at least 90 days before sunset.

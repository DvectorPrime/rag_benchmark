---
doc_id: "spec-gateway-graphql-v3-2026"
title: "API Reference: GraphQL Federation, Batching & Rate Headers (v3.5)"
category: "service_specs"
service: "api-gateway"
doc_version: "3.5"
effective_date: "2026-10-05"
status: "active"
environment: "production"
audience: "engineering"
---

# API Reference: GraphQL Federation, Batching & Rate Headers (v3.5)

## Service Specification Overview
- **Service:** `api-gateway`
- **API Version:** `3.5`
- **Environment:** `production`
- **Lifecycle Status:** `active`
- **Effective Date:** `2026-10-05`

This specification documents the canonical HTTP/JSON contracts, authentication requirements, payload formats, and error semantics for `api-gateway`. Engineers integrating with `api-gateway` should pair this specification with the corresponding error reference and operational runbooks.

## Endpoints

### `POST /v3/graphql` — Unified GraphQL Query Endpoint

**Behavior & Contract**
Enforces strict AST depth <= 8 and complexity <= 1,000 points (`ERR-GW-4037`), 15,000ms upstream gRPC deadline (`ERR-GW-4029`), and TLS 1.3 ingress.

**Request Headers**
- `Authorization: Bearer <token>` (Production v3+ requires scoped Bearer tokens; legacy `X-Velo-Legacy-Key` is rejected on active endpoints)
- `Content-Type: application/json`
- `Velo-Version: 2026-08-01`
- `X-Request-Id: <uuid>` (Recommended for ClickHouse distributed trace correlation)

**Sample Request Body**
```json
{
  "query": "query { org { invoices(first: 25) { edges { node { id amountMinor } } } } }"
}
```

**Sample Response (`200 OK`)**
```json
{
  "data": {
    "org": {
      "invoices": {
        "edges": []
      }
    }
  }
}
```

**Operational Notes**
All requests to `/v3/graphql` emit structured OpenTelemetry spans tagged with `service=api-gateway`, `env=production`, and `api_version=3.5`. Clients integrating with this endpoint should enforce strict connection pooling, respect `Retry-After` headers on HTTP 429 responses, and propagate `traceparent` headers across internal microservices for end-to-end latency debugging.
### `POST /v3/batch/requests` — Bulk Batched REST Execution (Up to 100 Ops)

**Behavior & Contract**
Consolidates high-volume client loops into a single rate-limited HTTP call to avoid `ERR-GW-4021` 10-second burst exhaustion.

**Request Headers**
- `Authorization: Bearer <token>` (Production v3+ requires scoped Bearer tokens; legacy `X-Velo-Legacy-Key` is rejected on active endpoints)
- `Content-Type: application/json`
- `Velo-Version: 2026-08-01`
- `X-Request-Id: <uuid>` (Recommended for ClickHouse distributed trace correlation)

**Sample Request Body**
```json
{
  "operations": [
    {
      "method": "GET",
      "path": "/v4/ledger/entries?limit=10"
    }
  ]
}
```

**Sample Response (`200 OK`)**
```json
{
  "results": [
    {
      "status": 200,
      "body": {}
    }
  ]
}
```

**Operational Notes**
All requests to `/v3/batch/requests` emit structured OpenTelemetry spans tagged with `service=api-gateway`, `env=production`, and `api_version=3.5`. Clients integrating with this endpoint should enforce strict connection pooling, respect `Retry-After` headers on HTTP 429 responses, and propagate `traceparent` headers across internal microservices for end-to-end latency debugging.


## SDK & Compatibility Guarantees
Additive JSON response fields are considered non-breaking across minor API updates; parsers MUST ignore unrecognized keys. Breaking field removals, type narrowings, or semantic TTL changes are gated behind explicit `Velo-Version` date headers and announced in `changelog-platform-2025-2026` at least 90 days before sunset.

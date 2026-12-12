---
doc_id: "spec-gateway-staging-v3-2026"
title: "API Reference: Sandbox Rate-Limit & Chaos Header Reference (Non-Production)"
category: "service_specs"
service: "api-gateway"
doc_version: "3.5"
effective_date: "2026-10-05"
status: "active"
environment: "staging"
audience: "engineering"
---

# API Reference: Sandbox Rate-Limit & Chaos Header Reference (Non-Production)

## Service Specification Overview
- **Service:** `api-gateway`
- **API Version:** `3.5`
- **Environment:** `staging`
- **Lifecycle Status:** `active`
- **Effective Date:** `2026-10-05`

This specification documents the canonical HTTP/JSON contracts, authentication requirements, payload formats, and error semantics for `api-gateway`. Engineers integrating with `api-gateway` should pair this specification with the corresponding error reference and operational runbooks.

## Endpoints

### `POST /v3/sandbox/chaos/latency` — Inject Synthetic Upstream gRPC Delays in Staging

**Behavior & Contract**
Allows QA to inject 16,000ms latency in staging to test client handling of `ERR-GW-4029` timeouts.

**Request Headers**
- `Authorization: Bearer <token>` (Production v3+ requires scoped Bearer tokens; legacy `X-Velo-Legacy-Key` is rejected on active endpoints)
- `Content-Type: application/json`
- `Velo-Version: 2026-08-01`
- `X-Request-Id: <uuid>` (Recommended for ClickHouse distributed trace correlation)

**Sample Request Body**
```json
{
  "inject_ms": 16000
}
```

**Sample Response (`200 OK`)**
```json
{
  "status": "injected",
  "env": "staging"
}
```

**Operational Notes**
All requests to `/v3/sandbox/chaos/latency` emit structured OpenTelemetry spans tagged with `service=api-gateway`, `env=staging`, and `api_version=3.5`. Clients integrating with this endpoint should enforce strict connection pooling, respect `Retry-After` headers on HTTP 429 responses, and propagate `traceparent` headers across internal microservices for end-to-end latency debugging.


## SDK & Compatibility Guarantees
Additive JSON response fields are considered non-breaking across minor API updates; parsers MUST ignore unrecognized keys. Breaking field removals, type narrowings, or semantic TTL changes are gated behind explicit `Velo-Version` date headers and announced in `changelog-platform-2025-2026` at least 90 days before sunset.

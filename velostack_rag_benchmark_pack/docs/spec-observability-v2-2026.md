---
doc_id: "spec-observability-v2-2026"
title: "API Reference: Observability Query & SLO Burn-Rate API (v2.1)"
category: "service_specs"
service: "observability-hub"
doc_version: "2.1"
effective_date: "2026-05-30"
status: "active"
environment: "production"
audience: "engineering"
---

# API Reference: Observability Query & SLO Burn-Rate API (v2.1)

## Service Specification Overview
- **Service:** `observability-hub`
- **API Version:** `2.1`
- **Environment:** `production`
- **Lifecycle Status:** `active`
- **Effective Date:** `2026-05-30`

This specification documents the canonical HTTP/JSON contracts, authentication requirements, payload formats, and error semantics for `observability-hub`. Engineers integrating with `observability-hub` should pair this specification with the corresponding error reference and operational runbooks.

## Endpoints

### `POST /v3/telemetry/traces/search` — Query Tail-Sampled ClickHouse Distributed Traces

**Behavior & Contract**
Queries 30-day hot NVMe traces (100% errors, 100% >2000ms outliers, 5% healthy 2xx) with inline PII scrubbing enforced.

**Request Headers**
- `Authorization: Bearer <token>` (Production v3+ requires scoped Bearer tokens; legacy `X-Velo-Legacy-Key` is rejected on active endpoints)
- `Content-Type: application/json`
- `Velo-Version: 2026-08-01`
- `X-Request-Id: <uuid>` (Recommended for ClickHouse distributed trace correlation)

**Sample Request Body**
```json
{
  "trace_id": "tr_88f10a",
  "service": "billing-engine"
}
```

**Sample Response (`200 OK`)**
```json
{
  "spans": 14,
  "duration_ms": 15004,
  "err_code": "ERR-GW-4029"
}
```

**Operational Notes**
All requests to `/v3/telemetry/traces/search` emit structured OpenTelemetry spans tagged with `service=observability-hub`, `env=production`, and `api_version=2.1`. Clients integrating with this endpoint should enforce strict connection pooling, respect `Retry-After` headers on HTTP 429 responses, and propagate `traceparent` headers across internal microservices for end-to-end latency debugging.
### `GET /v3/telemetry/slo/burn-rate` — Inspect Multi-Window 30-Day Error Budget Burn

**Behavior & Contract**
Returns current 1h/5m fast-burn (2% SEV-1 trigger) and 6h/30m medium-burn (5% SEV-2 trigger) ratios.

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
  "service": "api-gateway",
  "budget_remaining_pct": 88.4,
  "fast_burn_1h_pct": 0.02
}
```

**Operational Notes**
All requests to `/v3/telemetry/slo/burn-rate` emit structured OpenTelemetry spans tagged with `service=observability-hub`, `env=production`, and `api_version=2.1`. Clients integrating with this endpoint should enforce strict connection pooling, respect `Retry-After` headers on HTTP 429 responses, and propagate `traceparent` headers across internal microservices for end-to-end latency debugging.


## SDK & Compatibility Guarantees
Additive JSON response fields are considered non-breaking across minor API updates; parsers MUST ignore unrecognized keys. Breaking field removals, type narrowings, or semantic TTL changes are gated behind explicit `Velo-Version` date headers and announced in `changelog-platform-2025-2026` at least 90 days before sunset.

---
doc_id: "spec-data-pipeline-v2-2026"
title: "API Reference: Lakehouse Schema Registry & Warehouse Sync API (v2.3)"
category: "service_specs"
service: "data-pipeline"
doc_version: "2.3"
effective_date: "2026-06-18"
status: "active"
environment: "production"
audience: "engineering"
---

# API Reference: Lakehouse Schema Registry & Warehouse Sync API (v2.3)

## Service Specification Overview
- **Service:** `data-pipeline`
- **API Version:** `2.3`
- **Environment:** `production`
- **Lifecycle Status:** `active`
- **Effective Date:** `2026-06-18`

This specification documents the canonical HTTP/JSON contracts, authentication requirements, payload formats, and error semantics for `data-pipeline`. Engineers integrating with `data-pipeline` should pair this specification with the corresponding error reference and operational runbooks.

## Endpoints

### `POST /v3/pipeline/schemas/validate` — Pre-Flight BACKWARD_TRANSITIVE Schema Check

**Behavior & Contract**
Validates candidate Avro/Protobuf definitions before production deploys to prevent `ERR-PIPE-5024` compaction failures.

**Request Headers**
- `Authorization: Bearer <token>` (Production v3+ requires scoped Bearer tokens; legacy `X-Velo-Legacy-Key` is rejected on active endpoints)
- `Content-Type: application/json`
- `Velo-Version: 2026-08-01`
- `X-Request-Id: <uuid>` (Recommended for ClickHouse distributed trace correlation)

**Sample Request Body**
```json
{
  "subject": "billing.events.v2-value",
  "compatibility": "BACKWARD_TRANSITIVE"
}
```

**Sample Response (`200 OK`)**
```json
{
  "compatible": true,
  "breaking_changes": []
}
```

**Operational Notes**
All requests to `/v3/pipeline/schemas/validate` emit structured OpenTelemetry spans tagged with `service=data-pipeline`, `env=production`, and `api_version=2.3`. Clients integrating with this endpoint should enforce strict connection pooling, respect `Retry-After` headers on HTTP 429 responses, and propagate `traceparent` headers across internal microservices for end-to-end latency debugging.
### `GET /v3/pipeline/warehouse/sync-status` — Inspect 15-Minute Snowflake External Table Refresh Health

**Behavior & Contract**
Reports lag against Apache Iceberg S3 snapshots and detects `VELO_BI_SYNC_WH` cold-start timeouts (`ERR-PIPE-5031`).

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
  "warehouse": "VELO_BI_SYNC_WH",
  "last_refresh_lag_seconds": 142,
  "status": "healthy"
}
```

**Operational Notes**
All requests to `/v3/pipeline/warehouse/sync-status` emit structured OpenTelemetry spans tagged with `service=data-pipeline`, `env=production`, and `api_version=2.3`. Clients integrating with this endpoint should enforce strict connection pooling, respect `Retry-After` headers on HTTP 429 responses, and propagate `traceparent` headers across internal microservices for end-to-end latency debugging.


## SDK & Compatibility Guarantees
Additive JSON response fields are considered non-breaking across minor API updates; parsers MUST ignore unrecognized keys. Breaking field removals, type narrowings, or semantic TTL changes are gated behind explicit `Velo-Version` date headers and announced in `changelog-platform-2025-2026` at least 90 days before sunset.

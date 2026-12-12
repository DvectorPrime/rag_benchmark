---
doc_id: "spec-storage-vault-v1-2024"
title: "API Reference: Legacy Dublin S3 Vault API (v1.5 — DEPRECATED)"
category: "service_specs"
service: "storage-vault"
doc_version: "1.5"
effective_date: "2024-05-01"
status: "deprecated"
environment: "production"
audience: "engineering"
---

# API Reference: Legacy Dublin S3 Vault API (v1.5 — DEPRECATED)

## Service Specification Overview
- **Service:** `storage-vault`
- **API Version:** `1.5`
- **Environment:** `production`
- **Lifecycle Status:** `deprecated`
- **Effective Date:** `2024-05-01`

This specification documents the canonical HTTP/JSON contracts, authentication requirements, payload formats, and error semantics for `storage-vault`. Engineers integrating with `storage-vault` should pair this specification with the corresponding error reference and operational runbooks.

## Endpoints

### `POST /v1/files` — Legacy Single-PUT Upload to eu-west-1 (Sunset)

**Behavior & Contract**
Defaulted EU uploads to `eu-west-1` Dublin with 30-day deletion SLA and no BYOK KMS support.

**Request Headers**
- `Authorization: Bearer <token>` (Production v3+ requires scoped Bearer tokens; legacy `X-Velo-Legacy-Key` is rejected on active endpoints)
- `Content-Type: application/json`
- `Velo-Version: 2026-08-01`
- `X-Request-Id: <uuid>` (Recommended for ClickHouse distributed trace correlation)

**Sample Request Body**
```json
{
  "filename": "doc.pdf"
}
```

**Sample Response (`200 OK`)**
```json
{
  "region": "eu-west-1",
  "max_size_mb": 100
}
```

**Operational Notes**
All requests to `/v1/files` emit structured OpenTelemetry spans tagged with `service=storage-vault`, `env=production`, and `api_version=1.5`. Clients integrating with this endpoint should enforce strict connection pooling, respect `Retry-After` headers on HTTP 429 responses, and propagate `traceparent` headers across internal microservices for end-to-end latency debugging.


## SDK & Compatibility Guarantees
Additive JSON response fields are considered non-breaking across minor API updates; parsers MUST ignore unrecognized keys. Breaking field removals, type narrowings, or semantic TTL changes are gated behind explicit `Velo-Version` date headers and announced in `changelog-platform-2025-2026` at least 90 days before sunset.

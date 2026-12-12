---
doc_id: "spec-storage-vault-v2-2026"
title: "API Reference: Storage Vault Objects, Multipart & Privacy Erasure (v2.9)"
category: "service_specs"
service: "storage-vault"
doc_version: "2.9"
effective_date: "2026-09-12"
status: "active"
environment: "production"
audience: "engineering"
---

# API Reference: Storage Vault Objects, Multipart & Privacy Erasure (v2.9)

## Service Specification Overview
- **Service:** `storage-vault`
- **API Version:** `2.9`
- **Environment:** `production`
- **Lifecycle Status:** `active`
- **Effective Date:** `2026-09-12`

This specification documents the canonical HTTP/JSON contracts, authentication requirements, payload formats, and error semantics for `storage-vault`. Engineers integrating with `storage-vault` should pair this specification with the corresponding error reference and operational runbooks.

## Endpoints

### `POST /v3/vault/uploads/multipart` — Initiate AES-256-GCM Multipart Object Upload

**Behavior & Contract**
Supports objects up to 5TB across at most 10,000 parts (`ERR-STOR-6023`). Use >= 64MB part sizes above 50GB.

**Request Headers**
- `Authorization: Bearer <token>` (Production v3+ requires scoped Bearer tokens; legacy `X-Velo-Legacy-Key` is rejected on active endpoints)
- `Content-Type: application/json`
- `Velo-Version: 2026-08-01`
- `X-Request-Id: <uuid>` (Recommended for ClickHouse distributed trace correlation)

**Sample Request Body**
```json
{
  "bucket": "invoices-eu",
  "filename": "q3_archive.parquet",
  "part_size_mb": 64
}
```

**Sample Response (`200 OK`)**
```json
{
  "upload_id": "mpu_8841",
  "region": "eu-central-1",
  "encryption": "AES-256-GCM"
}
```

**Operational Notes**
All requests to `/v3/vault/uploads/multipart` emit structured OpenTelemetry spans tagged with `service=storage-vault`, `env=production`, and `api_version=2.9`. Clients integrating with this endpoint should enforce strict connection pooling, respect `Retry-After` headers on HTTP 429 responses, and propagate `traceparent` headers across internal microservices for end-to-end latency debugging.
### `POST /v3/privacy/erasure-requests` — Submit GDPR Article 17 Right to Erasure

**Behavior & Contract**
Queues live database/Iceberg purge within 14 calendar days and KMS DEK crypto-shredding of cold backups within 30 calendar days (`sec-data-residency-gdpr-2026`).

**Request Headers**
- `Authorization: Bearer <token>` (Production v3+ requires scoped Bearer tokens; legacy `X-Velo-Legacy-Key` is rejected on active endpoints)
- `Content-Type: application/json`
- `Velo-Version: 2026-08-01`
- `X-Request-Id: <uuid>` (Recommended for ClickHouse distributed trace correlation)

**Sample Request Body**
```json
{
  "subject_id": "usr_eu_9912",
  "regulation": "GDPR_ART_17"
}
```

**Sample Response (`200 OK`)**
```json
{
  "erasure_id": "ers_2026_441",
  "live_purge_sla_days": 14,
  "backup_shred_sla_days": 30
}
```

**Operational Notes**
All requests to `/v3/privacy/erasure-requests` emit structured OpenTelemetry spans tagged with `service=storage-vault`, `env=production`, and `api_version=2.9`. Clients integrating with this endpoint should enforce strict connection pooling, respect `Retry-After` headers on HTTP 429 responses, and propagate `traceparent` headers across internal microservices for end-to-end latency debugging.
### `POST /v3/exports/bulk` — Trigger Post-Cancellation or Audit Bulk Data Export

**Behavior & Contract**
Exports tenant ledger and vault archives to signed Parquet/JSON bundles within the 30-day offboarding portability window.

**Request Headers**
- `Authorization: Bearer <token>` (Production v3+ requires scoped Bearer tokens; legacy `X-Velo-Legacy-Key` is rejected on active endpoints)
- `Content-Type: application/json`
- `Velo-Version: 2026-08-01`
- `X-Request-Id: <uuid>` (Recommended for ClickHouse distributed trace correlation)

**Sample Request Body**
```json
{
  "format": "parquet",
  "include_ledger": true
}
```

**Sample Response (`200 OK`)**
```json
{
  "export_job_id": "exp_9102",
  "status": "queued"
}
```

**Operational Notes**
All requests to `/v3/exports/bulk` emit structured OpenTelemetry spans tagged with `service=storage-vault`, `env=production`, and `api_version=2.9`. Clients integrating with this endpoint should enforce strict connection pooling, respect `Retry-After` headers on HTTP 429 responses, and propagate `traceparent` headers across internal microservices for end-to-end latency debugging.


## SDK & Compatibility Guarantees
Additive JSON response fields are considered non-breaking across minor API updates; parsers MUST ignore unrecognized keys. Breaking field removals, type narrowings, or semantic TTL changes are gated behind explicit `Velo-Version` date headers and announced in `changelog-platform-2025-2026` at least 90 days before sunset.

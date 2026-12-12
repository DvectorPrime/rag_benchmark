---
doc_id: "spec-compute-mesh-v3-2026"
title: "API Reference: Compute Mesh Health, Readiness & SPIFFE Status (v3.0)"
category: "service_specs"
service: "compute-mesh"
doc_version: "3.0"
effective_date: "2026-08-29"
status: "active"
environment: "production"
audience: "engineering"
---

# API Reference: Compute Mesh Health, Readiness & SPIFFE Status (v3.0)

## Service Specification Overview
- **Service:** `compute-mesh`
- **API Version:** `3.0`
- **Environment:** `production`
- **Lifecycle Status:** `active`
- **Effective Date:** `2026-08-29`

This specification documents the canonical HTTP/JSON contracts, authentication requirements, payload formats, and error semantics for `compute-mesh`. Engineers integrating with `compute-mesh` should pair this specification with the corresponding error reference and operational runbooks.

## Endpoints

### `GET /healthz/ready` — Envoy Pod Readiness & Graceful Drain Probe

**Behavior & Contract**
Returns HTTP 200 during normal serving; immediately flips to HTTP 503 upon SIGTERM to halt new ingress while preserving 90 seconds for in-flight gRPC streams.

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
  "status": "ready",
  "cgroup_version": 2,
  "spiffe_svid_ttl_seconds": 9412
}
```

**Operational Notes**
All requests to `/healthz/ready` emit structured OpenTelemetry spans tagged with `service=compute-mesh`, `env=production`, and `api_version=3.0`. Clients integrating with this endpoint should enforce strict connection pooling, respect `Retry-After` headers on HTTP 429 responses, and propagate `traceparent` headers across internal microservices for end-to-end latency debugging.
### `GET /v3/mesh/regions` — Active-Active Regional Routing & RPO/RTO Telemetry

**Behavior & Contract**
Exposes live GeoDNS weights and intra-region WAL streaming lag across `us-east-1`, `eu-central-1`, and `ap-southeast-1`.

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
  "regions": [
    "us-east-1",
    "eu-central-1",
    "ap-southeast-1"
  ],
  "rpo_target_seconds": 5,
  "rto_target_minutes": 4
}
```

**Operational Notes**
All requests to `/v3/mesh/regions` emit structured OpenTelemetry spans tagged with `service=compute-mesh`, `env=production`, and `api_version=3.0`. Clients integrating with this endpoint should enforce strict connection pooling, respect `Retry-After` headers on HTTP 429 responses, and propagate `traceparent` headers across internal microservices for end-to-end latency debugging.


## SDK & Compatibility Guarantees
Additive JSON response fields are considered non-breaking across minor API updates; parsers MUST ignore unrecognized keys. Breaking field removals, type narrowings, or semantic TTL changes are gated behind explicit `Velo-Version` date headers and announced in `changelog-platform-2025-2026` at least 90 days before sunset.

---
doc_id: "spec-auth-oauth-v1-2024"
title: "API Reference: Legacy Auth & Static Keys API (v1.8 — DEPRECATED)"
category: "service_specs"
service: "auth-service"
doc_version: "1.8"
effective_date: "2024-03-10"
status: "deprecated"
environment: "production"
audience: "engineering"
---

# API Reference: Legacy Auth & Static Keys API (v1.8 — DEPRECATED)

## Service Specification Overview
- **Service:** `auth-service`
- **API Version:** `1.8`
- **Environment:** `production`
- **Lifecycle Status:** `deprecated`
- **Effective Date:** `2024-03-10`

This specification documents the canonical HTTP/JSON contracts, authentication requirements, payload formats, and error semantics for `auth-service`. Engineers integrating with `auth-service` should pair this specification with the corresponding error reference and operational runbooks.

## Endpoints

### `POST /v1/login` — Legacy Static Refresh Login (Sunset)

**Behavior & Contract**
Issued 24-hour RS256 access tokens and 90-day static non-rotating refresh tokens. Replaced by `/v3/oauth/token`.

**Request Headers**
- `Authorization: Bearer <token>` (Production v3+ requires scoped Bearer tokens; legacy `X-Velo-Legacy-Key` is rejected on active endpoints)
- `Content-Type: application/json`
- `Velo-Version: 2026-08-01`
- `X-Request-Id: <uuid>` (Recommended for ClickHouse distributed trace correlation)

**Sample Request Body**
```json
{
  "email": "dev@example.com",
  "password": "redacted"
}
```

**Sample Response (`200 OK`)**
```json
{
  "token": "eyJhbGciOiJSUzI1NiJ9...",
  "expires_in": 86400
}
```

**Operational Notes**
All requests to `/v1/login` emit structured OpenTelemetry spans tagged with `service=auth-service`, `env=production`, and `api_version=1.8`. Clients integrating with this endpoint should enforce strict connection pooling, respect `Retry-After` headers on HTTP 429 responses, and propagate `traceparent` headers across internal microservices for end-to-end latency debugging.
### `GET /v1/keys.json` — Legacy RS256 Public Keys (Sunset)

**Behavior & Contract**
Served with `Cache-Control: max-age=3600` during legacy 24-hour RSA rotations.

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
  "keys": [
    {
      "kty": "RSA",
      "kid": "rsa-2024-01"
    }
  ]
}
```

**Operational Notes**
All requests to `/v1/keys.json` emit structured OpenTelemetry spans tagged with `service=auth-service`, `env=production`, and `api_version=1.8`. Clients integrating with this endpoint should enforce strict connection pooling, respect `Retry-After` headers on HTTP 429 responses, and propagate `traceparent` headers across internal microservices for end-to-end latency debugging.


## SDK & Compatibility Guarantees
Additive JSON response fields are considered non-breaking across minor API updates; parsers MUST ignore unrecognized keys. Breaking field removals, type narrowings, or semantic TTL changes are gated behind explicit `Velo-Version` date headers and announced in `changelog-platform-2025-2026` at least 90 days before sunset.

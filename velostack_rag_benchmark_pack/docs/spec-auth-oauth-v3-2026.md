---
doc_id: "spec-auth-oauth-v3-2026"
title: "API Reference: OAuth2, Token Exchange & JWKS Endpoints (v3.2)"
category: "service_specs"
service: "auth-service"
doc_version: "3.2"
effective_date: "2026-08-15"
status: "active"
environment: "production"
audience: "engineering"
---

# API Reference: OAuth2, Token Exchange & JWKS Endpoints (v3.2)

## Service Specification Overview
- **Service:** `auth-service`
- **API Version:** `3.2`
- **Environment:** `production`
- **Lifecycle Status:** `active`
- **Effective Date:** `2026-08-15`

This specification documents the canonical HTTP/JSON contracts, authentication requirements, payload formats, and error semantics for `auth-service`. Engineers integrating with `auth-service` should pair this specification with the corresponding error reference and operational runbooks.

## Endpoints

### `POST /v3/oauth/authorize` — Initiate PKCE S256 Authorization Flow

**Behavior & Contract**
Starts interactive authorization requiring `code_challenge_method=S256` (plain is rejected with `ERR-AUTH-1041`). Authorization codes live 180 seconds and are single-use.

**Request Headers**
- `Authorization: Bearer <token>` (Production v3+ requires scoped Bearer tokens; legacy `X-Velo-Legacy-Key` is rejected on active endpoints)
- `Content-Type: application/json`
- `Velo-Version: 2026-08-01`
- `X-Request-Id: <uuid>` (Recommended for ClickHouse distributed trace correlation)

**Sample Request Body**
```json
{
  "client_id": "cli_992a",
  "redirect_uri": "https://app.merchant.io/cb",
  "code_challenge": "E9Melhoa2OwvFrEMTJguCHaoeK1t8URWbuGJSstw-cM",
  "code_challenge_method": "S256",
  "state": "st_81a2"
}
```

**Sample Response (`200 OK`)**
```json
{
  "code": "ac_01J8Z9...",
  "state": "st_81a2",
  "expires_in": 180
}
```

**Operational Notes**
All requests to `/v3/oauth/authorize` emit structured OpenTelemetry spans tagged with `service=auth-service`, `env=production`, and `api_version=3.2`. Clients integrating with this endpoint should enforce strict connection pooling, respect `Retry-After` headers on HTTP 429 responses, and propagate `traceparent` headers across internal microservices for end-to-end latency debugging.
### `POST /v3/oauth/token` — Exchange Code or Rotate Refresh Token

**Behavior & Contract**
Issues 15-minute Ed25519 JWT access tokens and rotating opaque refresh tokens (14-day sliding TTL, 30-day absolute cap). Reusing an already consumed refresh token outside the 5-second grace window revokes the full `token_family_id` (`ERR-AUTH-1014`).

**Request Headers**
- `Authorization: Bearer <token>` (Production v3+ requires scoped Bearer tokens; legacy `X-Velo-Legacy-Key` is rejected on active endpoints)
- `Content-Type: application/json`
- `Velo-Version: 2026-08-01`
- `X-Request-Id: <uuid>` (Recommended for ClickHouse distributed trace correlation)

**Sample Request Body**
```json
{
  "grant_type": "refresh_token",
  "refresh_token": "rt_opaque_..."
}
```

**Sample Response (`200 OK`)**
```json
{
  "access_token": "eyJhbGciOiJFZERTQSIs...",
  "token_type": "Bearer",
  "expires_in": 900,
  "refresh_token": "rt_rotated_..."
}
```

**Operational Notes**
All requests to `/v3/oauth/token` emit structured OpenTelemetry spans tagged with `service=auth-service`, `env=production`, and `api_version=3.2`. Clients integrating with this endpoint should enforce strict connection pooling, respect `Retry-After` headers on HTTP 429 responses, and propagate `traceparent` headers across internal microservices for end-to-end latency debugging.
### `GET /.well-known/jwks.json` — Public Ed25519 Signing Keyset

**Behavior & Contract**
Returns active and staged public Ed25519 keys during 72-hour overlap windows. Always served with `Cache-Control: public, max-age=300`.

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
      "kty": "OKP",
      "crv": "Ed25519",
      "kid": "ed25519-2026-09-b",
      "use": "sig",
      "x": "11qYAYKxCrfVS_7TyWQHOg7hcvPapiMlrwIaaPcHURo"
    }
  ]
}
```

**Operational Notes**
All requests to `/.well-known/jwks.json` emit structured OpenTelemetry spans tagged with `service=auth-service`, `env=production`, and `api_version=3.2`. Clients integrating with this endpoint should enforce strict connection pooling, respect `Retry-After` headers on HTTP 429 responses, and propagate `traceparent` headers across internal microservices for end-to-end latency debugging.
### `POST /v3/auth/tokens/revoke` — Immediate Session Family or API Key Revocation

**Behavior & Contract**
Revokes an active `token_family_id` or scoped `vs_live_` API key across all regional edge POPs within 5 seconds.

**Request Headers**
- `Authorization: Bearer <token>` (Production v3+ requires scoped Bearer tokens; legacy `X-Velo-Legacy-Key` is rejected on active endpoints)
- `Content-Type: application/json`
- `Velo-Version: 2026-08-01`
- `X-Request-Id: <uuid>` (Recommended for ClickHouse distributed trace correlation)

**Sample Request Body**
```json
{
  "token_prefix": "vs_live_99a1",
  "reason": "suspected_leak"
}
```

**Sample Response (`200 OK`)**
```json
{
  "revoked": true,
  "revoked_at": "2026-08-15T12:00:00Z"
}
```

**Operational Notes**
All requests to `/v3/auth/tokens/revoke` emit structured OpenTelemetry spans tagged with `service=auth-service`, `env=production`, and `api_version=3.2`. Clients integrating with this endpoint should enforce strict connection pooling, respect `Retry-After` headers on HTTP 429 responses, and propagate `traceparent` headers across internal microservices for end-to-end latency debugging.
### `GET /v3/auth/sso/saml/metadata` — Enterprise SAML 2.0 Service Provider Metadata

**Behavior & Contract**
Exposes regional ACS endpoint URLs (`https://auth.velostack.io/sso/saml/<org_slug>/acs`) and SHA-256 verification parameters.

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
  "entity_id": "https://auth.velostack.io/sso/saml/acme/acs",
  "signing_alg": "rsa-sha256",
  "max_clock_skew_seconds": 120
}
```

**Operational Notes**
All requests to `/v3/auth/sso/saml/metadata` emit structured OpenTelemetry spans tagged with `service=auth-service`, `env=production`, and `api_version=3.2`. Clients integrating with this endpoint should enforce strict connection pooling, respect `Retry-After` headers on HTTP 429 responses, and propagate `traceparent` headers across internal microservices for end-to-end latency debugging.


## SDK & Compatibility Guarantees
Additive JSON response fields are considered non-breaking across minor API updates; parsers MUST ignore unrecognized keys. Breaking field removals, type narrowings, or semantic TTL changes are gated behind explicit `Velo-Version` date headers and announced in `changelog-platform-2025-2026` at least 90 days before sunset.

---
doc_id: "err-auth-gateway-2026"
title: "Authentication Gateway Error Reference & Remediation Guide (v3.2)"
category: "api_errors"
service: "auth-service"
doc_version: "3.2"
effective_date: "2026-08-15"
status: "active"
environment: "production"
audience: "engineering"
supersedes: "err-auth-gateway-2024"
---

# Authentication Gateway Error Reference & Remediation Guide (v3.2)

## Overview
This document is the authoritative production error catalog for the **VeloStack Authentication Gateway (`auth-service`)** running API v3. It supersedes the 2024 v1.8 error reference (`err-auth-gateway-2024`). All authentication endpoints enforce Ed25519 JWT access tokens with a **15-minute (900s) TTL**, rotating opaque refresh tokens, and strict `Authorization: Bearer` headers.

## Error Code Quick Matrix

| Error Code | HTTP Status | Primary Cause | Immediate Action |
| :--- | :--- | :--- | :--- |
| `ERR-AUTH-1001` | 401 | Malformed JWS compact format | Inspect proxy header truncation |
| `ERR-AUTH-1008` | 401 | Access token expired (>900s + 30s skew) | Trigger silent refresh |
| `ERR-AUTH-1014` | 401 | Refresh token reuse detected | Audit family revocation & re-auth |
| `ERR-AUTH-1019` | 401 | Unknown `kid` / stale JWKS cache loop | Purge JWKS cache & check 72h overlap |
| `ERR-AUTH-1025` | 401 | Removed `X-Velo-Legacy-Key` header | Migrate to scoped Bearer token |
| `ERR-AUTH-1034` | 403 | SAML 2.0 audience/clock mismatch | Align IdP Entity ID & cert |
| `ERR-AUTH-1041` | 400 | PKCE `S256` verifier mismatch/expiry | Key verifier by OAuth `state` |

## Detailed Error Specifications

### ERR-AUTH-1001 — Malformed Bearer Token Structure

- **HTTP Status:** `401`
- **Retryable:** `No`
- **Alert Severity:** `Low`
- **Component:** `edge-jwt-verifier`

**Summary & Root Cause**
The Authorization header was present but did not match the expected three-segment compact JWS serialization (`header.payload.signature`) or contained non-Base64URL characters. Commonly triggered when proxies truncate headers beyond 4KB or SDK consumers interpolate literal `undefined` strings.

**Diagnostic Payload Example**
```json
{
  "error": {
    "code": "ERR-AUTH-1001",
    "request_id": "req_9a81f2",
    "detail": "Compact JWS must contain exactly two period delimiters."
  }
}
```

**Investigation Steps**
1. Inspect edge ingress logs in ClickHouse using `request_id`.
2. Confirm whether an upstream reverse proxy (NGINX/Cloudflare) strips or rewrites the `Authorization` header.
3. Check SDK initialization code to ensure token refresh completed prior to dispatching concurrent requests.

**Remediation & Prevention**
Upgrade clients to VeloStack SDK v3.x which validates JWT shape locally before issuing network calls. Never log raw bearer strings; log only the `kid` header claim and token SHA-256 prefix.

### ERR-AUTH-1008 — Access Token Expired Beyond Grace Window

- **HTTP Status:** `401`
- **Retryable:** `Yes (after refresh)`
- **Alert Severity:** `Low`
- **Component:** `edge-jwt-verifier`

**Summary & Root Cause**
VeloStack v3 access tokens carry a strict 15-minute (900-second) TTL signed with Ed25519. The edge verifier permits a maximum 30-second clock-skew leeway on the `exp` claim. Any token presented more than 930 seconds after issuance is rejected.

**Diagnostic Payload Example**
```json
{
  "error": {
    "code": "ERR-AUTH-1008",
    "expired_at": "2026-08-15T14:15:00Z",
    "server_time": "2026-08-15T14:17:42Z"
  }
}
```

**Investigation Steps**
1. Compare client host NTP offset against `server_time` returned in the error payload.
2. Verify whether the background refresh timer in the client SDK is paused (common in mobile backgrounded tabs or frozen serverless containers).

**Remediation & Prevention**
Trigger a silent refresh using `/v3/oauth/token` with `grant_type=refresh_token` when less than 120 seconds remain on `exp`. For serverless lambdas, avoid caching access tokens across cold freezes without checking `exp - now() > 60`.

### ERR-AUTH-1014 — Refresh Token Reuse Detected — Family Revoked

- **HTTP Status:** `401`
- **Retryable:** `No (re-authenticate)`
- **Alert Severity:** `High`
- **Component:** `session-ledger`

**Summary & Root Cause**
VeloStack enforces strict single-use rotating refresh tokens. When a previously rotated opaque refresh token is presented a second time outside the 5-second concurrent-tab deduplication window, the session ledger assumes token theft and immediately revokes the entire `token_family_id` across all devices.

**Diagnostic Payload Example**
```json
{
  "error": {
    "code": "ERR-AUTH-1014",
    "token_family_id": "fam_01J5X9K",
    "action_taken": "family_revoked"
  }
}
```

**Investigation Steps**
1. Query `veloctl auth audit --family fam_01J5X9K` to inspect source IPs, ASN changes, and User-Agent strings between the original rotation and the duplicate submission.
2. Determine if a buggy client microservice failed to persist the newly rotated refresh token before two parallel workers refreshed simultaneously.

**Remediation & Prevention**
Force interactive re-authentication for the user. If caused by a multi-instance backend daemon sharing one refresh token, migrate that daemon to OAuth2 Client Credentials (`grant_type=client_credentials`) or serialize refreshes through a distributed Redis mutex.

### ERR-AUTH-1019 — Unknown Signing Key ID (JWKS Stale Cache Loop)

- **HTTP Status:** `401`
- **Retryable:** `Yes (after JWKS reload)`
- **Alert Severity:** `High`
- **Component:** `jwks-distributor`

**Summary & Root Cause**
The JWT header references a `kid` not found in the local verifier's cached `.well-known/jwks.json` keyset. During planned or emergency signing key rotations, clients or edge nodes that ignore the `Cache-Control: public, max-age=300` directive retain stale keys and reject freshly minted tokens, trapping users in an infinite 401 login-refresh loop.

**Diagnostic Payload Example**
```json
{
  "error": {
    "code": "ERR-AUTH-1019",
    "unknown_kid": "ed25519-2026-08-b",
    "jwks_etag": "W/\"994a2c\""
  }
}
```

**Investigation Steps**
1. Curl `https://auth.velostack.io/.well-known/jwks.json` directly from the affected region and confirm `unknown_kid` is published.
2. Inspect CDN `Age` and `X-Cache` headers to verify edge nodes did not override the 300-second TTL.
3. Check whether the dual-key 72-hour overlap window was bypassed during rotation.

**Remediation & Prevention**
Verify that SDK v3.1+ is configured with unknown-`kid` cache-busting (max 1 forced JWKS refetch per 30 seconds). If the CDN served stale keys, execute `veloctl cache purge --path /.well-known/jwks.json --confirm-prod-token <tok>` immediately and consult `rb-auth-key-rotation-2026`.

### ERR-AUTH-1025 — Deprecated Legacy API Key Header Rejected

- **HTTP Status:** `401`
- **Retryable:** `No`
- **Alert Severity:** `Medium`
- **Component:** `api-key-guard`

**Summary & Root Cause**
The request supplied the removed `X-Velo-Legacy-Key` header, which reached hard end-of-life on June 1, 2026. All API key traffic must now use `Authorization: Bearer vs_live_...` with scoped permissions.

**Diagnostic Payload Example**
```json
{
  "error": {
    "code": "ERR-AUTH-1025",
    "deprecated_header": "X-Velo-Legacy-Key",
    "migration_doc": "guide-sdk-migration-v2-to-v3-2026"
  }
}
```

**Investigation Steps**
1. Filter gateway access logs by `err_code=ERR-AUTH-1025` grouped by `client_sdk_version` and `org_id`.
2. Identify legacy cron jobs or third-party integrations still pinned to SDK v2.x.

**Remediation & Prevention**
Provision a scoped API token via the VeloStack Console or `veloctl auth token create --scopes billing:read,webhooks:write` and pass it in the standard `Authorization: Bearer` header.

### ERR-AUTH-1034 — SAML 2.0 Assertion Audience or Clock Mismatch

- **HTTP Status:** `403`
- **Retryable:** `No`
- **Alert Severity:** `Medium`
- **Component:** `enterprise-sso-broker`

**Summary & Root Cause**
An Enterprise IdP (Okta, Entra ID, PingFederate) posted a SAMLResponse whose `<Audience>` URI did not match `https://auth.velostack.io/sso/saml/<org_slug>/acs` or whose `NotOnOrAfter` timestamp drifted by more than 120 seconds.

**Diagnostic Payload Example**
```json
{
  "error": {
    "code": "ERR-AUTH-1034",
    "expected_audience": "https://auth.velostack.io/sso/saml/acme/acs",
    "received_audience": "https://velostack.io/saml"
  }
}
```

**Investigation Steps**
1. Capture the Base64-encoded SAMLResponse via browser HAR trace (redact session cookies).
2. Validate XML signature against the IdP's uploaded X.509 certificate fingerprint and inspect `<Conditions>` timestamps.

**Remediation & Prevention**
Update the Entity ID / Audience Restriction in the customer's IdP to the exact regional ACS URL shown in Admin > SSO Settings. Ensure SHA-256 signing is selected rather than SHA-1.

### ERR-AUTH-1041 — OAuth2 PKCE Code Verifier Expired or Mismatched

- **HTTP Status:** `400`
- **Retryable:** `Yes (restart auth flow)`
- **Alert Severity:** `Low`
- **Component:** `oauth-code-exchange`

**Summary & Root Cause**
The `code_verifier` submitted to `/v3/oauth/token` did not produce the `S256` `code_challenge` recorded during `/v3/oauth/authorize`, or the authorization code exceeded its 180-second single-use lifetime.

**Diagnostic Payload Example**
```json
{
  "error": {
    "code": "ERR-AUTH-1041",
    "challenge_method": "S256",
    "code_ttl_seconds": 180
  }
}
```

**Investigation Steps**
1. Check if users open multiple login tabs causing sessionStorage to overwrite the PKCE verifier.
2. Confirm the client uses `plain` nowhere—VeloStack v3 rejects `code_challenge_method=plain` unconditionally.

**Remediation & Prevention**
Key PKCE verifiers by the OAuth `state` parameter in browser storage rather than a single global key so concurrent login tabs never collide.


## Global Authentication Diagnostics
When triaging spikes in 401/403 rates exceeding **0.5% of total ingress traffic** over a 5-minute rolling window, correlate `err_code` in ClickHouse with deployment annotations and recent signing-key rotations. Never disable signature verification in staging or production as a temporary workaround. For multi-region JWKS propagation issues, escalate immediately to the Identity On-Call rotation via PagerDuty policy `pd-identity-primary`.

---
doc_id: "err-auth-gateway-2024"
title: "Authentication Gateway Error Reference (Legacy v1.8 — DEPRECATED)"
category: "api_errors"
service: "auth-service"
doc_version: "1.8"
effective_date: "2024-03-10"
status: "deprecated"
environment: "production"
audience: "engineering"
---

# Authentication Gateway Error Reference (Legacy v1.8 — DEPRECATED)

> **DEPRECATION NOTICE:** This v1.8 reference reflects the legacy 2024 authentication stack and has been superseded by `err-auth-gateway-2026` (v3.2). Retained solely for historical audit and legacy incident analysis.

## Legacy Architecture Summary (2024)
In the 2024 v1.x authentication gateway, access tokens were signed with RS256 and issued with a **24-hour (86,400-second) TTL**. Refresh tokens were static and non-rotating for up to 90 days. Clients were permitted to authenticate using either `Authorization: Bearer` or the legacy custom header `X-Velo-Legacy-Key`.

## Legacy Error Codes

### ERR-AUTH-1008 — Access Token Expired (2024 Behavior)
- **HTTP Status:** `401`
- **Root Cause:** RS256 access tokens expired after **24 hours** with a 300-second grace window. Clients rarely needed background refresh timers during normal business sessions.
- **Legacy Remediation:** Re-issue a token from `/v1/login` using the static refresh token.

### ERR-AUTH-1019 — Unknown Signing Key ID (2024 Behavior)
- **HTTP Status:** `401`
- **Root Cause:** During 2024 key rotations, VeloStack maintained a **24-hour dual-key overlap window** and served `/v1/keys.json` with `Cache-Control: max-age=3600` (1 hour).
- **Legacy Remediation:** Instruct customers to restart their application servers to clear in-memory key caches or run `redis-cli FLUSHDB` on the auth cache tier.

### ERR-AUTH-1025 — Missing Legacy Header Fallback (2024 Behavior)
- **HTTP Status:** `401`
- **Root Cause:** In v1.8, `X-Velo-Legacy-Key` was the recommended header for server-to-server integrations and bypassed OAuth scope enforcement.
- **Legacy Remediation:** Copy the organization master key from Settings > Legacy Keys into `X-Velo-Legacy-Key`.

### ERR-AUTH-1034 — SAML SHA-1 Compatibility Mode (2024 Behavior)
- **HTTP Status:** `403`
- **Root Cause:** SAML assertions with up to 600 seconds of clock drift were rejected; SHA-1 signatures remained supported for legacy ADFS deployments.

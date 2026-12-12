---
doc_id: "err-auth-staging-2026"
title: "Staging & Sandbox Auth Error Guide (v3.2 — Non-Production)"
category: "api_errors"
service: "auth-service"
doc_version: "3.2"
effective_date: "2026-08-15"
status: "active"
environment: "staging"
audience: "engineering"
---

# Staging & Sandbox Auth Error Guide (v3.2 — Non-Production)

## Scope
This guide applies **only to `staging` and `sandbox` environments** (`auth.staging.velostack.io`). Do NOT apply these settings to production traffic.

## Sandbox Key & Token Relaxations
To speed up automated CI/CD integration tests in staging:
- **Sandbox Access Token TTL:** Set to **60 minutes (3,600 seconds)** by default (compared to 15 minutes in production).
- **JWKS Overlap Window in Staging:** Shortened to **2 hours** with `Cache-Control: max-age=30` so QA can test rapid key rotation pipelines daily.
- **Test Key Prefix:** Sandbox API keys use `vs_test_...` and are strictly blocked at the production API gateway with `ERR-AUTH-1001`.
- **Rate Limits in Staging:** Capped globally at 120 req/min per sandbox org regardless of production tier.

## Common Sandbox Failures
- **`ERR-AUTH-1019` in Staging:** Usually occurs when a developer points a production SDK instance at `auth.staging.velostack.io` without updating the `jwks_uri` override.
- **`ERR-AUTH-1014` in Staging:** Refresh token family revocation is enabled in staging just like production, though automated E2E harnesses can pass `X-Velo-Test-Reuse-Bypass: true` on non-production tenants only.

---
doc_id: "pm-2026-03-jwks-outage"
title: "Postmortem PM-2026-03: 42-Minute Authentication Refresh Loop Outage"
category: "postmortems_guides"
service: "auth-service"
doc_version: "1.0"
effective_date: "2026-03-28"
status: "active"
environment: "production"
audience: "engineering"
---

# Postmortem PM-2026-03: 42-Minute Authentication Refresh Loop Outage

- **Incident Date:** March 19, 2026 (14:08 – 14:50 UTC)
- **Severity:** SEV-1
- **Duration:** 42 minutes
- **Customer Impact:** ~38% of active API and dashboard sessions across `us-east-1` and `eu-central-1` entered an infinite 401 login-refresh loop (`ERR-AUTH-1019`).

## Root Cause Analysis
During an emergency Ed25519 key rotation, an engineer promoted the new signing key `ed25519-2026-03-b` only 3 minutes after staging it, violating the propagation buffer. Simultaneously, a legacy CDN edge page rule on `/.well-known/jwks.json` overrode the origin header and cached the old keyset for **3,600 seconds (1 hour)** instead of 300 seconds.

As freshly minted tokens signed by `ed25519-2026-03-b` hit edge verifiers and SDK v2.4 clients still holding the cached JWKS, verification failed with `ERR-AUTH-1019`. SDK v2.4 responded to every 401 by immediately calling `/v3/oauth/token` to mint another token signed by the exact same uncached key—amplifying auth QPS by 9x in an infinite refresh loop.

## Resolution & Permanent Corrective Actions
1. At 14:39 UTC, Identity On-Call purged the CDN cache and rolled back the active signer to `ed25519-2026-01-a`; error rates normalized by 14:50 UTC.
2. **Action Item 1 (Completed Apr 2026):** Hard-enforced `Cache-Control: public, max-age=300` at Terraform CDN config and added CI check prohibiting overrides on `/.well-known/*`.
3. **Action Item 2 (Completed May 2026):** Codified the mandatory **72-hour dual-key overlap window** and 15-minute pre-promotion soak in `rb-auth-key-rotation-2026` and `veloctl secrets jwks promote`.
4. **Action Item 3 (Completed Jun 2026):** Released SDK v3.1 with automatic unknown-`kid` cache-busting (rate-limited to 1 forced JWKS reload per 30 seconds).

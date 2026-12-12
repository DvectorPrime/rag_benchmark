---
doc_id: "arch-auth-session-design-2026"
title: "Architecture Design: Stateless JWT & Rotating Refresh Token Sessions (v2.6)"
category: "architecture"
service: "auth-service"
doc_version: "2.6"
effective_date: "2026-07-30"
status: "active"
environment: "production"
audience: "engineering"
---

# Architecture Design: Stateless JWT & Rotating Refresh Token Sessions (v2.6)

## Design Goals
Deliver sub-2ms edge authentication without a central database lookup on every API request, while preserving instant revocation capability against stolen credentials.

## Token Lifetimes & Cryptography
1. **Access Tokens (Stateless Ed25519 JWT):**
   - Signed with **Ed25519** (`alg: EdDSA`) rotated quarterly (`rb-auth-key-rotation-2026`).
   - Strict **15-minute (900-second) TTL** (`exp - iat = 900`), with a 30-second clock-skew tolerance at the edge verifier.
   - Verified completely locally at `api-gateway` Envoy filters using cached `/.well-known/jwks.json` (`Cache-Control: public, max-age=300`).
2. **Refresh Tokens (Stateful Opaque Rotating):**
   - 256-bit cryptographically random opaque strings persisted solely as **SHA-256 hashes** in Redis + PostgreSQL (`session_tokens` table).
   - **Sliding Inactivity TTL:** **14 days** (each successful refresh extends expiry by 14 days).
   - **Absolute Session Cap:** **30 days** hard maximum from initial interactive login, regardless of activity—requiring fresh FIDO2/SSO authentication after 30 days.

## Reuse Detection & Family Revocation
Every login initiates a `token_family_id`. On each refresh:
- The submitted token is marked `used_at = NOW()` and a new child token is issued in the same family.
- A **5-second concurrent-tab grace window** returns the cached child token if two browser tabs race simultaneously from the same IP/User-Agent.
- If a previously consumed refresh token is replayed **after the 5-second grace window**, `auth-service` flags suspected token theft, emits `ERR-AUTH-1014`, immediately revokes the **entire `token_family_id`** (invalidating both attacker and victim sessions), and sends a security alert email to the user.

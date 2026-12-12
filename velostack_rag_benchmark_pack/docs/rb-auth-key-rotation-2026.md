---
doc_id: "rb-auth-key-rotation-2026"
title: "Runbook: Zero-Downtime JWT Signing Key Rotation (v3.0)"
category: "runbooks"
service: "auth-service"
doc_version: "3.0"
effective_date: "2026-09-10"
status: "active"
environment: "production"
audience: "engineering"
supersedes: "rb-auth-key-rotation-2024"
---

# Runbook: Zero-Downtime JWT Signing Key Rotation (v3.0)

## Purpose & Scope
This runbook defines the mandatory production procedure for rotating Ed25519 JWT signing keys in `auth-service` across `us-east-1` and `eu-central-1`. Following the March 2026 JWKS caching outage (`pm-2026-03-jwks-outage`), **all rotations MUST maintain a strict 72-hour dual-key overlap window** and enforce `Cache-Control: public, max-age=300` on `/.well-known/jwks.json`.

> **CRITICAL PROHIBITION:** Never execute `redis-cli FLUSHDB` or remove the outgoing public key before the 72-hour soak expires. That legacy 2024 step causes immediate session invalidation and cascading 401 storms.

## Prerequisites
1. Active Teleport JIT elevation with role `prod-identity-operator` (max 4-hour lease; requires peer approval in `#sec-approvals`).
2. Confirmation that both regional `auth-service` deployments are running version `>= 3.2.4` and ClickHouse error rate is `< 0.1%`.
3. Valid production confirmation token generated via `veloctl auth confirm-token --reason "quarterly-jwks-rotation"`.

## Phase 1: Stage New Key Pair (T+0h)
Generate the candidate Ed25519 key inside HashiCorp Vault Transit Engine and publish its public component to JWKS **without** switching the active signer yet.

```bash
veloctl secrets jwks stage --algorithm Ed25519 --region all --confirm-prod-token "$PROD_TOK"
```

### Verification Checkpoints (Phase 1)
- Curl both regional origins and edge CDN POPs:
  ```bash
  curl -i https://auth.velostack.io/.well-known/jwks.json
  ```
- Confirm response headers include `Cache-Control: public, max-age=300` and `Age <= 300`.
- Confirm **both** the current `kid` (e.g., `ed25519-2026-06-a`) and the staged `kid` (e.g., `ed25519-2026-09-b`) appear in the `keys` array.
- Wait a minimum of **15 minutes** (3x CDN TTL) before promoting the new key to active signer so every regional edge node and SDK client caches the incoming public key.

## Phase 2: Promote Active Signer (T+15m)
Flip the active signing pointer so newly issued 15-minute access tokens are signed with the new `kid`, while the old public key remains published for verification of in-flight tokens and delayed caches.

```bash
veloctl secrets jwks promote --kid ed25519-2026-09-b --overlap-hours 72 --confirm-prod-token "$PROD_TOK"
```

### Monitoring During Promotion
Watch the `Identity / JWKS Health` Grafana dashboard for 30 minutes:
- `auth_err_1019_total` (`ERR-AUTH-1019` unknown `kid` rate) must remain `< 0.05%`.
- `auth_refresh_loop_detected` (clients issuing > 3 `/v3/oauth/token` refreshes per minute for the same user) must stay at `0`.

## Phase 3: Emergency Mitigation for Infinite 401 Refresh Loops
If users get kicked back to login repeatedly or clients report an infinite 401 refresh loop immediately after promotion:
1. Check whether an edge CDN rule overrode `max-age=300` by inspecting `X-Cache` and `Age` headers from 3 geographic probes.
2. Execute an immediate edge purge of the keyset endpoint:
   ```bash
   veloctl cache purge --path /.well-known/jwks.json --confirm-prod-token "$PROD_TOK"
   ```
3. If `ERR-AUTH-1019` exceeds `1.0%` for more than 2 minutes despite purging, **roll back the active signer** to the previous `kid`:
   ```bash
   veloctl secrets jwks rollback --to-previous --confirm-prod-token "$PROD_TOK"
   ```
4. Page `pd-identity-primary` as a SEV-1 incident if rollback does not recover 401 rates within 3 minutes.

## Phase 4: Retire Outgoing Public Key (T+72h)
Only after 72 full hours have elapsed AND ClickHouse confirms `0` successful verifications referencing the outgoing `kid` over the past 24 hours:
```bash
veloctl secrets jwks retire --kid ed25519-2026-06-a --confirm-prod-token "$PROD_TOK"
```
Log the rotation audit ID in Jira under project `SEC-ROTATE` for SOC 2 Type II evidence.

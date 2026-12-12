---
doc_id: "rb-auth-key-rotation-staging-2026"
title: "Runbook: Staging & QA Key Rotation Drill (Non-Production)"
category: "runbooks"
service: "auth-service"
doc_version: "3.0"
effective_date: "2026-09-10"
status: "active"
environment: "staging"
audience: "engineering"
---

# Runbook: Staging & QA Key Rotation Drill (Non-Production)

## Scope
Applies strictly to **staging (`auth.staging.velostack.io`)** for automated weekly chaos drills. Do NOT apply these short soak times in production.

## Staging Fast-Track Rotation
- **Dual-key overlap window in staging:** **2 hours** (accelerated from production's 72 hours).
- **JWKS CDN TTL in staging:** `Cache-Control: public, max-age=30`.
- **Approval Gate:** No Teleport peer approval or `--confirm-prod-token` is required; engineers with `staging-dev` role may run:
  ```bash
  veloctl secrets jwks stage --env staging --algorithm Ed25519
  veloctl secrets jwks promote --env staging --overlap-hours 2
  ```
- After 2 hours, the nightly QA cron automatically retires expired staging keys.

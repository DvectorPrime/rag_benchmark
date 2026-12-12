---
doc_id: "rb-auth-key-rotation-2024"
title: "Runbook: RSA Key Rotation Procedure (Legacy v1.2 — DEPRECATED)"
category: "runbooks"
service: "auth-service"
doc_version: "1.2"
effective_date: "2024-02-14"
status: "deprecated"
environment: "production"
audience: "engineering"
---

# Runbook: RSA Key Rotation Procedure (Legacy v1.2 — DEPRECATED)

> **DEPRECATION NOTICE:** Superseded by `rb-auth-key-rotation-2026` (v3.0). Do NOT run these commands in production.

## Legacy 2024 Procedure
1. SSH into `bastion-auth-01` using static corporate SSH keys and elevate via 24-hour `sudo`.
2. Generate a new RS256 2048-bit keypair on disk and upload to S3 `velo-keys-legacy`.
3. Maintain a **24-hour overlap window** between old and new RSA keys.
4. Set `/v1/keys.json` CDN cache TTL to `3600` seconds (1 hour).
5. If clients experience 401 errors, run `redis-cli -h auth-redis-01 FLUSHDB` to wipe stale token verification caches and notify support to ask customers to log back in.

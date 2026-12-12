---
doc_id: "rb-cdn-cache-poisoning-2026"
title: "Runbook: Edge CDN Cache Poisoning & Emergency Purge (v1.9)"
category: "runbooks"
service: "api-gateway"
doc_version: "1.9"
effective_date: "2026-05-14"
status: "active"
environment: "production"
audience: "engineering"
---

# Runbook: Edge CDN Cache Poisoning & Emergency Purge (v1.9)

## Overview
Covers rapid containment when an unkeyed HTTP header (`X-Forwarded-Host`, `X-Original-URL`) or misconfigured `Vary` header causes public CDN edge POPs to cache an error page, malicious redirect, or stale keyset (`/.well-known/jwks.json`).

## Containment Steps
1. **Isolate Origin Shield:** Confirm whether the poisoned response originates from edge transformation rules or upstream `api-gateway` by curling origin directly with `--resolve`.
2. **Validate `Vary` Headers:** Public endpoints cached at edge MUST explicitly restrict cache keys and never reflect `X-Forwarded-Host` into `Location` or `<link>` headers. Authenticated `/v3/*` routes must emit `Cache-Control: private, no-store`.
3. **Execute Targeted Purge:**
   ```bash
   veloctl cache purge --path <affected-path> --confirm-prod-token "$PROD_TOK"
   ```
   Avoid wildcard `/*` global purges unless a root layout asset is compromised, as full cold-origin thundering herds can increase origin load by 18x.
4. **Revoke Compromised Signed URLs:** If pre-signed `storage-vault` URLs leaked publicly, rotate the edge URL signing salt via `veloctl cache rotate-url-salt --confirm-prod-token "$PROD_TOK"`.

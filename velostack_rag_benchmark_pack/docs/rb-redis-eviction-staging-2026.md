---
doc_id: "rb-redis-eviction-staging-2026"
title: "Runbook: Staging Cache Reset & Local Dev Rate-Limit Bypass (Non-Production)"
category: "runbooks"
service: "api-gateway"
doc_version: "2.1"
effective_date: "2026-06-25"
status: "active"
environment: "staging"
audience: "engineering"
---

# Runbook: Staging Cache Reset & Local Dev Rate-Limit Bypass (Non-Production)

## Scope
Strictly for `staging` and `dev` environments. In staging, Redis runs as a single non-clustered node (`redis-staging-01`) with `volatile-lru` policy.
- Staging gateways run with `VELO_RL_FAIL_MODE=open` across all endpoints including login routes so load-testing suites do not lock out QA runners.
- Engineers may safely flush staging Redis (`veloctl cache flush-staging`) during schema migrations. Never run flush commands against production clusters.

---
doc_id: "guide-cli-veloctl-reference-2026"
title: "Operations Manual: veloctl Production CLI Reference (v2.9)"
category: "postmortems_guides"
service: "compute-mesh"
doc_version: "2.9"
effective_date: "2026-10-08"
status: "active"
environment: "production"
audience: "engineering"
---

# Operations Manual: veloctl Production CLI Reference (v2.9)

## Safety Guard: `--confirm-prod-token`
Every mutating production command in `veloctl` refuses execution unless passed a short-lived (10-minute) confirmation token minted via Teleport identity:
```bash
export PROD_TOK=$(veloctl auth confirm-token --reason "INC-4921 mitigation")
```

## Command Reference Matrix

### 1. Auth & Secrets (`veloctl auth`, `veloctl secrets`)
- `veloctl auth audit --family <family_id>` — Inspect IP/ASN history for `ERR-AUTH-1014` reuse revocations.
- `veloctl auth token create --scopes <csv>` — Provision scoped `vs_live_` API tokens.
- `veloctl secrets jwks stage --algorithm Ed25519 --region all --confirm-prod-token "$PROD_TOK"` — Publish new public signing key.
- `veloctl secrets jwks promote --kid <kid> --overlap-hours 72 --confirm-prod-token "$PROD_TOK"` — Switch active signer with 72h soak.
- `veloctl secrets jwks rollback --to-previous --confirm-prod-token "$PROD_TOK"` — Emergency revert of active signer.
- `veloctl secrets jwks retire --kid <kid> --confirm-prod-token "$PROD_TOK"` — Remove retired key post-72h soak.
- `veloctl secrets revoke --prefix <key_prefix> --confirm-prod-token "$PROD_TOK"` — Revoke leaked key within 15-minute SLA.
- `veloctl secrets kms-health --org <org_id>` — Verify Enterprise BYOK AWS KMS permissions (`ERR-STOR-6015`).

### 2. Webhook Dead-Letter Queue (`veloctl dlq`)
- `veloctl dlq status --endpoint <ep_id>` — Inspect circuit breaker state and queued backlog depth.
- `veloctl dlq top-offenders --window 15m --limit 10` — Identify flapping or failing merchant endpoints.
- `veloctl dlq quarantine --endpoint <ep_id> --reason <str> --confirm-prod-token "$PROD_TOK"` — Force-open circuit breaker to protect workers.
- `veloctl dlq replay --endpoint <ep_id> --batch-size 250 --rate-limit 50/s --confirm-prod-token "$PROD_TOK"` — Throttled backlog replay.
- `veloctl dlq export-s3 --endpoint <ep_id>` — Archive DLQ payloads before 72h expiry.

### 3. Database Failover & Ledger (`veloctl failover`, `veloctl ledger`)
- `veloctl failover pg-status --cluster <name>` — Check Patroni leader and WAL lag in MB (`<= 50MB` safe gate).
- `veloctl failover pgbouncer-pause --cluster <name> --max-wait 10s --confirm-prod-token "$PROD_TOK"` — Graceful connection pool pause.
- `veloctl failover pgbouncer-resume --cluster <name> --confirm-prod-token "$PROD_TOK"` — Resume client traffic post-promotion.
- `veloctl failover fence-node --node <host> --confirm-prod-token "$PROD_TOK"` — Network-isolate failed or compromised node while preserving forensic state.
- `veloctl ledger balance --account <id> --include-pending` — Inspect ledger balances in minor units.
- `veloctl ledger recon-diff --window <iso> --acquirer all --format table` — Generate reconciliation variance report.
- `veloctl ledger adjust --diff-file <path> --dry-run` — Validate zero-sum compensating contra-entries.
- `veloctl ledger verify-head --cluster <name>` — Verify post-failover ledger monotonicity.

### 4. Edge Cache & Mesh (`veloctl cache`, `veloctl mesh`)
- `veloctl cache purge --path <path> --confirm-prod-token "$PROD_TOK"` — Targeted CDN edge purge (e.g., `/.well-known/jwks.json`).
- `veloctl cache rotate-url-salt --confirm-prod-token "$PROD_TOK"` — Invalidate leaked pre-signed object URLs.
- `veloctl mesh env set --service <svc> --var <KEY=VAL> --confirm-prod-token "$PROD_TOK"` — Live config update (e.g., `VELO_RL_FAIL_MODE=open`).

---
doc_id: "rb-webhook-storm-mitigation-2026"
title: "Runbook: Webhook Retry Storm Mitigation & DLQ Replay (v2.4)"
category: "runbooks"
service: "webhook-dispatcher"
doc_version: "2.4"
effective_date: "2026-07-11"
status: "active"
environment: "production"
audience: "engineering"
---

# Runbook: Webhook Retry Storm Mitigation & DLQ Replay (v2.4)

## Incident Signature
A webhook retry storm occurs when one or more high-volume merchant endpoints experience prolonged HTTP 5xx outages or 10-second timeouts, causing delivery queues to back up and risking worker saturation if isolation fails. Following the June 2026 incident (`pm-2026-06-webhook-storm`), `webhook-dispatcher` enforces per-tenant queues, jittered exponential backoff, and automatic circuit breakers (`ERR-WH-3022`).

## Standard Exponential Backoff Schedule
Failed deliveries are automatically retried across **7 attempts** with **+/- 20% randomized jitter** to prevent synchronized thundering herds:
1. Attempt 1: `10 seconds`
2. Attempt 2: `30 seconds`
3. Attempt 3: `2 minutes`
4. Attempt 4: `10 minutes`
5. Attempt 5: `30 minutes`
6. Attempt 6: `2 hours`
7. Attempt 7: `6 hours`

If an endpoint accumulates **15 consecutive 5xx responses or 10-second timeouts**, its per-tenant circuit breaker trips (`ERR-WH-3022`), bypassing live worker pools and routing new events straight into the tenant's **72-hour Dead-Letter Queue (DLQ)**.

## Mitigation Procedure for Active Storms

### Step 1: Identify Noisy-Neighbor Endpoints
```bash
veloctl dlq top-offenders --window 15m --limit 10
```
Look for endpoints whose `inflight_ratio > 0.85` or `timeout_rate > 50%`.

### Step 2: Quarantine Flapping Endpoints (If Breaker Has Not Tripped)
Some degraded merchant endpoints flap between 200 and 503 every few requests, resetting the 15-consecutive-failure counter while still burning worker threads. Manually quarantine the tenant endpoint to route all traffic straight to DLQ:
```bash
veloctl dlq quarantine --endpoint wh_ep_4410 --reason "flapping-503-storm" --confirm-prod-token "$PROD_TOK"
```
Notify the customer via automated status webhook alert email and log a support ticket.

### Step 3: Safe Throttled DLQ Replay After Merchant Recovery
Once the merchant confirms their endpoint is healthy (and a 3-request probe returns 2xx under 500ms), **never unpause raw backlog at unlimited speed**—doing so will immediately knock the merchant offline again. Replay using bounded batching and rate limits:
```bash
veloctl dlq replay --endpoint wh_ep_4410 --batch-size 250 --rate-limit 50/s --confirm-prod-token "$PROD_TOK"
```
- Start at `--rate-limit 50/s` with `--batch-size 250`.
- Monitor merchant HTTP 2xx success rate for 5 minutes. If 2xx stays `>= 99.5%` and p95 latency `< 400ms`, optionally step up to `150/s`.
- Unquarantine the endpoint once DLQ depth drops below 500 messages.

## Retention Warning
DLQ events expire permanently after **72 hours**. For Enterprise customers suffering outages longer than 48 hours, snapshot their DLQ partition to S3 (`veloctl dlq export-s3 --endpoint <id>`) so Support can offer manual JSON reconciliation.

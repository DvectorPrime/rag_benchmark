---
doc_id: "rb-redis-cluster-eviction-2026"
title: "Runbook: Redis Cluster Eviction Storms & Rate-Limiter Failover (v2.1)"
category: "runbooks"
service: "api-gateway"
doc_version: "2.1"
effective_date: "2026-06-25"
status: "active"
environment: "production"
audience: "engineering"
---

# Runbook: Redis Cluster Eviction Storms & Rate-Limiter Failover (v2.1)

## Context
The API Gateway's L2 distributed sliding-window rate limiter and auth session cache share dedicated Redis 7.2 Cluster shards configured with `maxmemory-policy allkeys-lfu`. Under hot-key abuse or memory fragmentation spikes (`mem_fragmentation_ratio > 1.5`), Redis latency can jump from `< 1ms` to `> 50ms`, threatening gateway p99 SLAs.

## Immediate Triage Commands
1. Check per-shard memory, evicted keys/sec, and fragmentation:
   ```bash
   redis-cli --cluster call redis-rl-01.internal:6379 INFO memory | grep -E "used_memory_human|mem_fragmentation_ratio"
   redis-cli --cluster call redis-rl-01.internal:6379 INFO stats | grep evicted_keys
   ```
2. Sample hot keys without blocking the event loop:
   ```bash
   redis-cli -h redis-rl-03.internal --hotkeys
   ```

## Rate-Limiter Fail-Open vs Fail-Closed Toggle
If the Redis rate-limiter cluster becomes unreachable or p99 exceeds `25ms` for 60 consecutive seconds, the API Gateway evaluates the environment variable **`VELO_RL_FAIL_MODE`**:
- **`VELO_RL_FAIL_MODE=open` (Production Default for Public API):** Allows requests through using the gateway's local L1 in-memory token bucket (1-second sync fallback) rather than dropping paying customer traffic. Logs `rl_degraded_fail_open=true` metrics.
- **`VELO_RL_FAIL_MODE=closed` (Mandatory for Auth Login & Password Reset Routes):** Rejects requests with `503` when Redis is unreachable to prevent credential-stuffing attacks during a cache outage.

To switch the public gateway tier explicitly during emergency maintenance:
```bash
veloctl mesh env set --service api-gateway --var VELO_RL_FAIL_MODE=open --confirm-prod-token "$PROD_TOK"
```

## Remediation Steps
1. **Fragmentation > 1.5:** Enable active defragmentation temporarily (`CONFIG SET activedefrag yes`) during off-peak hours; monitor CPU stays below 70%.
2. **Hot-Key DDoS / Runaway Tenant:** Push an edge WAF rate rule at Cloudflare/Envoy for the offending `org_id` or IP CIDR before scaling Redis.
3. **Capacity Exhaustion:** Add 3 new shard primaries via Terraform and run online slot rebalancing (`redis-cli --cluster rebalance --pipeline 100`).

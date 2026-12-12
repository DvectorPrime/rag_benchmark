---
doc_id: "pm-2026-08-redis-fragmentation"
title: "Postmortem PM-2026-08: Redis Rate-Limiter Fragmentation & Gateway Latency Spike"
category: "postmortems_guides"
service: "api-gateway"
doc_version: "1.0"
effective_date: "2026-08-09"
status: "active"
environment: "production"
audience: "engineering"
---

# Postmortem PM-2026-08: Redis Rate-Limiter Fragmentation & Gateway Latency Spike

- **Incident Date:** August 4, 2026 (17:20 – 17:44 UTC)
- **Severity:** SEV-2
- **Duration:** 24 minutes

## Summary
A misconfigured client crawler sent 1.4 million unique randomized query keys within 10 minutes, driving `mem_fragmentation_ratio` on `redis-rl-02` to `2.18` and triggering `allkeys-lfu` eviction stalls (p99 `68ms`). The gateway's `VELO_RL_FAIL_MODE=open` safeguard prevented public API downtime by falling back cleanly to L1 local token buckets, while auth login routes remained safely protected in fail-closed mode. Active defragmentation (`activedefrag yes`) and key-normalization at Envoy resolved the issue.

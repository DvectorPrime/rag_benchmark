---
doc_id: "arch-rate-limiter-distributed-2026"
title: "Architecture Design: Hybrid L1/L2 Distributed Rate Limiter (v2.5)"
category: "architecture"
service: "api-gateway"
doc_version: "2.5"
effective_date: "2026-07-04"
status: "active"
environment: "production"
audience: "engineering"
---

# Architecture Design: Hybrid L1/L2 Distributed Rate Limiter (v2.5)

## Two-Tier Architecture
Pure Redis rate limiting adds a network hop to every single API call and fails catastrophically under Redis eviction storms. VeloStack uses a two-tier hybrid design capable of **250,000 req/s per region** at **`< 1.8ms` p99 overhead**:
1. **L1 Local In-Memory Token Bucket (Envoy WASM Filter):** Each gateway replica tracks local burst allowances and batches counter increments asynchronously to Redis every **1 second** (or immediately when a tenant crosses 80% of quota).
2. **L2 Centralized Sliding-Window Counter (Redis 7.2 Lua Script):** Enforces globally consistent per-minute quotas across all gateway pods atomically via `EVALSHA` Lua scripts, preventing cross-pod burst circumvention.

## Failure Modes
When L2 Redis fails health checks, the gateway inspects `VELO_RL_FAIL_MODE`:
- Public REST/GraphQL endpoints default to **`open`** (falling back to conservative local L1 buckets).
- High-risk auth endpoints (`/v3/oauth/token`, `/v3/password/reset`) strictly enforce **`closed`** (HTTP 503) to block brute-force attacks.

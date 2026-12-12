---
doc_id: "err-api-gateway-2026"
title: "API Gateway & Edge Routing Error Reference (v3.5)"
category: "api_errors"
service: "api-gateway"
doc_version: "3.5"
effective_date: "2026-10-05"
status: "active"
environment: "production"
audience: "engineering"
---

# API Gateway & Edge Routing Error Reference (v3.5)

## Overview
The **API Gateway (`api-gateway`)** terminates TLS, validates API versions, enforces distributed rate limits, and routes traffic across regional Envoy service meshes.

## Core Gateway Guardrails
- **Upstream gRPC Deadline:** `15,000ms` (`ERR-GW-4029`)
- **GraphQL Limits:** Maximum depth `8`, maximum AST complexity `1,000` (`ERR-GW-4037`)
- **Rate Limiter Failover Toggle:** Controlled via `VELO_RL_FAIL_MODE` (`open` or `closed`, see `rb-redis-cluster-eviction-2026`).

## Detailed Error Specifications

### ERR-GW-4012 — Invalid API Version Header

- **HTTP Status:** `400`
- **Retryable:** `No`
- **Alert Severity:** `Low`
- **Component:** `version-router`

**Summary & Root Cause**
The `Velo-Version` date header referenced an unrecognized or sunset API version prior to `2025-01-01`.

**Diagnostic Payload Example**
```json
{
  "error": {
    "code": "ERR-GW-4012",
    "received_version": "2023-06-01",
    "supported_min": "2025-01-01"
  }
}
```

**Investigation Steps**
Verify pinned version overrides in client HTTP headers and organization console defaults.

**Remediation & Prevention**
Upgrade integration to `Velo-Version: 2026-08-01` following `guide-sdk-migration-v2-to-v3-2026`.

### ERR-GW-4021 — Token-Bucket Burst Quota Exhausted

- **HTTP Status:** `429`
- **Retryable:** `Yes (respect Retry-After)`
- **Alert Severity:** `Medium`
- **Component:** `distributed-rate-limiter`

**Summary & Root Cause**
The caller exceeded either their per-minute sustained rate limit or the short-term 10-second burst ceiling enforced by the hybrid L1/L2 Redis Lua sliding-window rate limiter. Common when batch jobs fire unthrottled parallel loops against Tier-2 write endpoints.

**Diagnostic Payload Example**
```json
{
  "error": {
    "code": "ERR-GW-4021",
    "tier": "growth",
    "limit_rpm": 600,
    "burst_10s": 150,
    "retry_after_seconds": 8
  }
}
```

**Investigation Steps**
1. Inspect response headers `X-RateLimit-Limit`, `X-RateLimit-Remaining`, `X-RateLimit-Reset`, and `Retry-After`.
2. Check ClickHouse gateway metrics for sudden concurrency spikes from a single API key prefix.

**Remediation & Prevention**
Honor the `Retry-After` header with jittered exponential backoff. Consolidate single-record POST loops into batch endpoints (`/v3/batch/*`) or upgrade plan tier (see `pol-api-rate-limits-pricing-2026`).

### ERR-GW-4029 — Upstream gRPC Deadline Exceeded

- **HTTP Status:** `504`
- **Retryable:** `Yes (if idempotent)`
- **Alert Severity:** `High`
- **Component:** `envoy-mesh-ingress`

**Summary & Root Cause**
The API Gateway enforces a hard **15,000ms (15-second)** upstream gRPC deadline on synchronous REST-to-gRPC translations. When a downstream microservice stalls on database lock contention or cold connection pools, Envoy cancels the RPC and returns `ERR-GW-4029`.

**Diagnostic Payload Example**
```json
{
  "error": {
    "code": "ERR-GW-4029",
    "upstream_service": "billing-engine",
    "deadline_ms": 15000,
    "trace_id": "tr_88f10a"
  }
}
```

**Investigation Steps**
1. Open `trace_id` in ClickHouse/Jaeger (100% of error traces are retained by tail-based sampling).
2. Identify the slowest span (DB query, external acquirer call, or thread-pool queue wait).

**Remediation & Prevention**
Retry idempotent GETs or POSTs carrying an `Idempotency-Key`. On the backend, investigate slow SQL plans or PgBouncer saturation.

### ERR-GW-4037 — GraphQL Query Depth or Complexity Exceeded

- **HTTP Status:** `400`
- **Retryable:** `No`
- **Alert Severity:** `Low`
- **Component:** `graphql-shield`

**Summary & Root Cause**
To prevent nested N+1 denial-of-service queries, the GraphQL gateway rejects any query exceeding **depth 8** or a calculated AST complexity score of **1,000 points**.

**Diagnostic Payload Example**
```json
{
  "error": {
    "code": "ERR-GW-4037",
    "measured_depth": 11,
    "max_depth": 8,
    "complexity_score": 1420
  }
}
```

**Investigation Steps**
Inspect the GraphQL query AST for cyclic relationships (e.g., `org -> invoices -> customer -> org`).

**Remediation & Prevention**
Flatten nested queries, supply explicit `first: 50` cursor pagination limits on every connection field, or split into two targeted queries.

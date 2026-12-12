---
doc_id: "guide-webhooks-local-testing-2026"
title: "Integration Guide: Local Webhook Tunneling, Signing & Replay Testing"
category: "sdk_guides"
service: "webhook-dispatcher"
doc_version: "3.1"
effective_date: "2026-09-15"
status: "active"
environment: "production"
audience: "developers"
---

# Integration Guide: Local Webhook Tunneling, Signing & Replay Testing

## Overview & Compatibility
- **Target Service:** `webhook-dispatcher`
- **API Version Target:** `Velo-Version: 2026-08-01` (v3/v4 active contracts)
- **Authentication:** Scoped `Authorization: Bearer vs_live_...` (production) or `vs_test_...` (staging)

Using `veloctl` sandbox utilities and staging endpoints (`spec-webhooks-staging-v2-2026`) to test `X-Velo-Signature-256` dual-secret rotation (24h overlap), `thin_payload_mode=true`, 300s replay rejection (`ERR-WH-3014`), and 3-failure staging circuit breaker drills.

## Production Best Practices & Checklist

### 1. Authentication, Headers & Transport Security
Always terminate public API connections over **TLS 1.3** (`sec-encryption-standards-2026`). Pass a unique correlation header `X-Request-Id` on every outbound call so VeloStack Support and on-call engineers can retrieve full tail-sampled ClickHouse traces (`arch-observability-telemetry-stack-2026`) immediately when diagnosing transient latency or `ERR-GW-4029` timeouts.

### 2. Idempotency & Retry Discipline
- Never retry non-idempotent `POST` mutations without attaching a client-generated UUIDv4 `Idempotency-Key`.
- Keep the exact request payload byte-identical across retries for the same key; altering any body field within the 24-hour TTL triggers HTTP `409` (`ERR-BILL-2017`).
- When encountering HTTP `429` (`ERR-GW-4021`), parse the `Retry-After` response header and add randomized +/-20% jitter before retrying to prevent synchronized client thundering herds.
- Do not retry deterministic `400`, `401` (except single silent token refresh on `ERR-AUTH-1008` or bounded 30s JWKS reload on `ERR-AUTH-1019`), `403`, or `422` validation errors.

### 3. Observability & Error Handling Pattern
Log structured fields `{"err_code", "http_status", "request_id", "latency_ms"}` while redacting raw Bearer tokens, refresh tokens, webhook secrets, and customer PII. Monitor client-side 4xx/5xx ratios alongside your plan's sustained RPM and 10-second burst ceilings (`pol-api-rate-limits-pricing-2026`).

### 4. Staging Validation Before Production Cutover
Validate all integration flows against `staging` (`vs_test_*` keys) first. Remember that staging uses relaxed parameters (60-minute access tokens, 2-hour JWKS rotation drills, 3-failure webhook circuit breaker drills, and 120 req/min sandbox rate caps) compared to production's stricter limits.

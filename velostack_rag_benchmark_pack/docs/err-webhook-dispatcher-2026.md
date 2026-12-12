---
doc_id: "err-webhook-dispatcher-2026"
title: "Webhook Dispatcher Error & Delivery Reference (v2.6)"
category: "api_errors"
service: "webhook-dispatcher"
doc_version: "2.6"
effective_date: "2026-07-22"
status: "active"
environment: "production"
audience: "engineering"
---

# Webhook Dispatcher Error & Delivery Reference (v2.6)

## Overview
The **Webhook Dispatcher (`webhook-dispatcher`)** delivers signed asynchronous event notifications from VeloStack services to customer HTTPS endpoints with at-least-once semantics, isolated per-tenant queues, and automatic circuit breaking.

## Delivery Timeout & Signature Rules
- **Per-attempt HTTP timeout:** `10 seconds` (endpoints should acknowledge `2xx` immediately and process asynchronously).
- **Signature header:** `X-Velo-Signature-256: t=<unix_timestamp>,v1=<hex_hmac_sha256>`
- **Replay tolerance:** `300 seconds` maximum timestamp drift.
- **Circuit breaker threshold:** `15 consecutive failures` opens the breaker (`ERR-WH-3022`) and routes traffic to the 72-hour DLQ.

## Detailed Error Specifications

### ERR-WH-3005 — Webhook Payload Exceeds 512KB Limit

- **HTTP Status:** `413`
- **Retryable:** `No`
- **Alert Severity:** `Low`
- **Component:** `webhook-serializer`

**Summary & Root Cause**
An event envelope exceeded the maximum serialized payload budget of 512KB (commonly caused by attaching unbounded line-item arrays on bulk invoice events).

**Diagnostic Payload Example**
```json
{
  "error": {
    "code": "ERR-WH-3005",
    "event_id": "evt_01J8A",
    "size_bytes": 612400,
    "max_bytes": 524288
  }
}
```

**Investigation Steps**
Inspect event type and check whether `thin_payload_mode` is enabled for the merchant endpoint.

**Remediation & Prevention**
Enable `thin_payload_mode=true` on the webhook subscription so VeloStack emits only resource IDs and the consumer fetches full objects via REST.

### ERR-WH-3014 — HMAC-SHA256 Signature Verification Failed or Timestamp Drift

- **HTTP Status:** `401`
- **Retryable:** `No`
- **Alert Severity:** `Medium`
- **Component:** `merchant-webhook-verifier`

**Summary & Root Cause**
Every outbound webhook carries header `X-Velo-Signature-256: t=<unix_timestamp>,v1=<hex_hmac>`. Verification fails when the receiver parses the JSON body before computing HMAC (altering whitespace/key order), uses an outdated signing secret, or experiences timestamp drift exceeding **300 seconds**.

**Diagnostic Payload Example**
```json
{
  "error": {
    "code": "ERR-WH-3014",
    "header": "X-Velo-Signature-256",
    "max_drift_seconds": 300
  }
}
```

**Investigation Steps**
1. Verify the receiver computes HMAC-SHA256 over the exact raw UTF-8 string `f"{timestamp}.{raw_body}"`.
2. Confirm whether a webhook secret rotation is in progress (both `v1` active and previous signatures are valid during the 24-hour grace period).

**Remediation & Prevention**
Read the raw request bytes prior to JSON middleware parsing (e.g., `express.raw({type: 'application/json'})` or FastAPI `await request.body()`). Compare digests using constant-time `hmac.compare_digest`.

### ERR-WH-3022 — Tenant Webhook Circuit Breaker Tripped

- **HTTP Status:** `503`
- **Retryable:** `Paused (manual or auto probe)`
- **Alert Severity:** `High`
- **Component:** `dispatcher-circuit-breaker`

**Summary & Root Cause**
Introduced after the June 2026 webhook retry storm (`pm-2026-06-webhook-storm`), the per-tenant circuit breaker opens automatically after **15 consecutive 5xx responses or 10-second delivery timeouts** from a merchant endpoint. While open, new events bypass live worker threads and route directly to the tenant's Dead-Letter Queue (DLQ) for up to 72 hours.

**Diagnostic Payload Example**
```json
{
  "error": {
    "code": "ERR-WH-3022",
    "endpoint_id": "wh_ep_4410",
    "consecutive_failures": 15,
    "state": "OPEN",
    "half_open_probe_in_seconds": 300
  }
}
```

**Investigation Steps**
1. Run `veloctl dlq status --endpoint wh_ep_4410` to inspect failure codes and queued depth.
2. Confirm the merchant's receiver is healthy before closing the breaker.

**Remediation & Prevention**
Wait for the automatic 300-second half-open health probe (3 consecutive 2xx responses close the circuit), or once the merchant confirms recovery, replay backlog safely via `veloctl dlq replay --endpoint wh_ep_4410 --batch-size 250 --rate-limit 50/s`.

### ERR-WH-3029 — Destination TLS Handshake Rejected (Unsupported Protocol)

- **HTTP Status:** `525`
- **Retryable:** `No`
- **Alert Severity:** `Medium`
- **Component:** `egress-tls-dialer`

**Summary & Root Cause**
The merchant webhook endpoint only negotiated TLS 1.0 or TLS 1.1, or presented an expired/self-signed certificate. VeloStack blocks TLS 1.0 and TLS 1.1 unconditionally; TLS 1.3 is preferred and TLS 1.2 is permitted on legacy webhook egress only through December 31, 2026.

**Diagnostic Payload Example**
```json
{
  "error": {
    "code": "ERR-WH-3029",
    "negotiated_version": "TLSv1.1",
    "minimum_required": "TLSv1.2"
  }
}
```

**Investigation Steps**
Run `openssl s_client -connect merchant.example.com:443 -tls1_2` from an egress bastion to inspect supported cipher suites and certificate chain.

**Remediation & Prevention**
Notify the merchant to upgrade their reverse proxy to TLS 1.3 (or TLS 1.2 temporarily) with a valid publicly trusted CA certificate.


## Operational Cross-References
For retry storm mitigation, exponential backoff schedules, and safe DLQ replay throttling, consult `rb-webhook-storm-mitigation-2026` and `pm-2026-06-webhook-storm`.

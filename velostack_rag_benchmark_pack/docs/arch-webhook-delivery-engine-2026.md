---
doc_id: "arch-webhook-delivery-engine-2026"
title: "Architecture Design: Transactional Outbox & Isolated Webhook Dispatcher (v2.4)"
category: "architecture"
service: "webhook-dispatcher"
doc_version: "2.4"
effective_date: "2026-08-14"
status: "active"
environment: "production"
audience: "engineering"
---

# Architecture Design: Transactional Outbox & Isolated Webhook Dispatcher (v2.4)

## End-to-End Event Flow
1. **Transactional Outbox:** Source microservices (`billing-engine`, `auth-service`) write domain state and an outbox row into `domain_events_outbox` inside the **same PostgreSQL ACID transaction**, eliminating dual-write race conditions.
2. **CDC Ingestion:** Debezium tails PostgreSQL WAL logical replication slots and publishes events to Kafka topic `webhooks.outbound.v2` in `< 150ms` p95.
3. **Per-Tenant Queue Isolation:** Go dispatcher workers shard delivery queues by `tenant_endpoint_id` with bounded semaphore concurrency (max 25 in-flight HTTP calls per endpoint). This prevents a single slow or flapping merchant from starving global worker pools (learned from `pm-2026-06-webhook-storm`).

## Payload Signing Contract
Every outbound HTTPS POST includes:
- `X-Velo-Event-Id`: Unique idempotency ID (`evt_...`) so consumers can deduplicate at-least-once deliveries.
- `X-Velo-Signature-256: t=<unix_seconds>,v1=<hex_hmac_sha256>` computed as `HMAC-SHA256(secret, f"{t}.{raw_json_body}")`.
- During a 24-hour webhook secret rotation grace period, the header carries both `v1=<new_hex>,v1=<old_hex>`.

## Circuit Breaker & DLQ Architecture
Each `tenant_endpoint_id` maintains a Redis-backed circuit breaker state (`CLOSED`, `OPEN`, `HALF_OPEN`). Fifteen consecutive 5xx responses or 10-second timeouts transition the endpoint to `OPEN` (`ERR-WH-3022`), diverting events into a 72-hour Kafka-backed DLQ and probing every 300 seconds.

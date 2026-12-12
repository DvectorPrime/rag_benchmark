---
doc_id: "hb-kafka-capacity-planning-2026"
title: "Handbook: Kafka Topic Partitioning, Retention & Scaling Standards"
category: "handbooks"
service: "data-pipeline"
doc_version: "1.0"
effective_date: "2026-08-25"
status: "active"
environment: "production"
audience: "engineering"
---

# Handbook: Kafka Topic Partitioning, Retention & Scaling Standards

## Topic Naming & Compatibility
Production topics follow `<domain>.<entity>.v<major>` (e.g., `billing.events.v2`, `webhooks.outbound.v2`) and enforce Confluent Schema Registry `BACKWARD_TRANSITIVE` compatibility (`ERR-PIPE-5024`).

## Partitioning & Consumer Sizing
- High-throughput topics default to **32 partitions** (supporting up to 32 active worker pods in a consumer group; over-provisioning pods beyond partition count wastes compute without increasing parallelism).
- Set `max.poll.records=100`, `max.poll.interval.ms=300000`, and `CooperativeStickyAssignor` on every streaming worker to prevent `ERR-PIPE-5012` rebalance storms.
- Retention defaults to **7 days** on operational event topics and **72 hours** on webhook DLQ partitions.

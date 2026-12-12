---
doc_id: "hb-developer-local-setup-2026"
title: "Handbook: Local Engineering Environment & Staging Sandbox Guide"
category: "handbooks"
service: "api-gateway"
doc_version: "1.0"
effective_date: "2026-09-12"
status: "active"
environment: "production"
audience: "engineering"
---

# Handbook: Local Engineering Environment & Staging Sandbox Guide

## Getting Started Locally
New backend engineers run `docker compose up` from the monorepo root to spin up local PostgreSQL 16, Redis 7.2, Redpanda (Kafka-compatible), and ClickHouse containers seeded with synthetic non-PII fixtures.
- Local and staging tokens use the `vs_test_` prefix and 60-minute access token TTLs (`err-auth-staging-2026`); `vs_test_` keys are rejected outright by production `api-gateway`.
- Never copy production database dumps or real customer emails/IBANs onto developer laptops or staging buckets (`pol-fair-use-abuse-2026`).
- Before pushing commits, run `pre-commit install` to activate local TruffleHog secret scanning and SQL migration linting.

---
doc_id: "slo-report-q1-2026"
title: "Quarterly Reliability & SLO Performance Report — Q1 2026"
category: "postmortems_guides"
service: "observability-hub"
doc_version: "1.0"
effective_date: "2026-04-05"
status: "active"
environment: "production"
audience: "engineering"
---

# Quarterly Reliability & SLO Performance Report — Q1 2026

## Executive Reliability Summary (Jan – Mar 2026)
- **api-gateway:** `99.994%` availability (p99 latency `41ms`, error budget consumed `12%`).
- **auth-service:** `99.967%` availability — **SLO missed** solely due to the 42-minute March 19 JWKS cache loop outage (`pm-2026-03-jwks-outage`).
- **billing-engine:** `99.998%` availability (0 reconciliation variances exceeding $100).
- **webhook-dispatcher:** `99.991%` availability (p95 delivery `290ms`).
- **SLA Credits Issued (Q1 2026):** 14 Enterprise accounts received 10% credits for March auth-service impact.

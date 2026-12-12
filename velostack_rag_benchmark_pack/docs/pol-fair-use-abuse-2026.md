---
doc_id: "pol-fair-use-abuse-2026"
title: "Acceptable Use, Sandbox Quotas & Anti-Abuse Policy (v1.8)"
category: "billing_sla"
service: "api-gateway"
doc_version: "1.8"
effective_date: "2026-07-10"
status: "active"
environment: "production"
audience: "customers"
---

# Acceptable Use, Sandbox Quotas & Anti-Abuse Policy (v1.8)

## Prohibited Workloads
Customers may not use VeloStack `compute-mesh` or `webhook-dispatcher` for cryptocurrency mining, unsolicited bulk phishing relays, unauthorized port scanning, or load-testing third-party domains without written consent.

## Sandbox & Free Trial Limits
- Free developer sandboxes expire after **90 days of inactivity**.
- Sandbox webhook deliveries are capped at **500 events/hour** and restricted to non-production test data (never upload real PII or live credit card PANs into `staging`/`sandbox`).

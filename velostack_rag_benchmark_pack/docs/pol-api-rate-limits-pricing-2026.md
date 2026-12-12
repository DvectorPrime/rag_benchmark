---
doc_id: "pol-api-rate-limits-pricing-2026"
title: "API Pricing Plans, Monthly Quotas & Rate Limits (v4.0 — 2026)"
category: "billing_sla"
service: "api-gateway"
doc_version: "4.0"
effective_date: "2026-10-01"
status: "active"
environment: "production"
audience: "customers"
supersedes: "pol-api-rate-limits-pricing-2025"
---

# API Pricing Plans, Monthly Quotas & Rate Limits (v4.0 — 2026)

## Effective Date
Effective **October 1, 2026** for all new subscriptions and renewals. Supersedes `pol-api-rate-limits-pricing-2025` (v3.0).

## Subscription Tier Comparison

| Plan Tier | Monthly Price | Included API Calls / Month | Sustained Rate Limit | 10-Second Burst Cap | Overage Fee (per 1,000 calls) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Starter** | **$49 / month** | `100,000` | `60 req/min` | `20 req` | Hard-capped (no overage; upgrade required) |
| **Growth** | **$299 / month** | `2,000,000` | `600 req/min` | `150 req` | **$0.40 per 1,000 calls** |
| **Scale** | **$1,200 / month** | `15,000,000` | `3,000 req/min` | `750 req` | **$0.25 per 1,000 calls** |
| **Enterprise** | **Custom Annual** | `Custom (50M+)` | `10,000+ req/min` | `2,500+ req` | Negotiated volume tiers |

## Annual Prepay Discount & Add-Ons
- Paying annually upfront grants a **15% discount** on Starter, Growth, and Scale plans.
- Dedicated EU/UK sovereign cluster add-on (`eu-west-2`): `$1,500/month` (Enterprise only).
- BYOK AWS KMS Vault add-on: Included at no extra charge on Enterprise; unavailable on Starter/Growth/Scale.
- Exceeding the sustained rate limit or 10-second burst cap returns HTTP `429` with `ERR-GW-4021` and a `Retry-After` header.

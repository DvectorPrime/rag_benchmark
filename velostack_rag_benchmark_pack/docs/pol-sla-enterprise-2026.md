---
doc_id: "pol-sla-enterprise-2026"
title: "Enterprise Tier Service Level Agreement (SLA v3.2)"
category: "billing_sla"
service: "api-gateway"
doc_version: "3.2"
effective_date: "2026-09-01"
status: "active"
environment: "production"
audience: "enterprise-customers"
supersedes: "pol-sla-enterprise-2024"
---

# Enterprise Tier Service Level Agreement (SLA v3.2)

## Scope
Applies exclusively to customers on a signed **Enterprise Plan** (`pol-api-rate-limits-pricing-2026`). For Growth and Starter tiers, see `pol-sla-growth-starter-2026`. This agreement supersedes `pol-sla-enterprise-2024` (v1.9).

## Monthly Uptime Commitment
VeloStack guarantees a **99.99% Monthly Uptime Percentage** (maximum 4 minutes 23 seconds of qualifying downtime per 30-day month) across core production APIs (`api-gateway`, `auth-service`, `billing-engine`, and `webhook-dispatcher`).

## Service Credit Tiers (Enterprise)

| Monthly Uptime Percentage | Service Credit (% of Monthly Recurring Fee) |
| :--- | :--- |
| `99.90% – 99.989%` | **10% service credit** |
| `99.00% – 99.899%` | **25% service credit** |
| `< 99.00%` | **50% service credit** (maximum monthly cap) |

## Claim Procedure & Exclusions
- **Credit Claim Window:** Enterprise customers must submit a written credit request to `sla-claims@velostack.io` (including timestamps and failing `request_id` logs) within **30 calendar days** from the end of the affected billing month.
- **Scheduled Maintenance Exclusion:** Planned maintenance windows are excluded from downtime calculations **only if VeloStack provides at least 7 calendar days advance written notice** and schedules maintenance outside 08:00–20:00 regional peak hours.
- **Other Exclusions:** Downtime caused by customer BYOK KMS revocation (`ERR-STOR-6015`), customer-side rate-limit exhaustion (`ERR-GW-4021`), or force majeure upstream internet backbone failures are excluded.
- Credits apply automatically to the next invoice and are not redeemable for cash.

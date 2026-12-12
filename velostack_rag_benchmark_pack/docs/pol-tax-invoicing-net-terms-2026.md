---
doc_id: "pol-tax-invoicing-net-terms-2026"
title: "Enterprise Invoicing, Net Payment Terms, Tax & Delinquency Policy (v2.2)"
category: "billing_sla"
service: "billing-engine"
doc_version: "2.2"
effective_date: "2026-05-15"
status: "active"
environment: "production"
audience: "support-and-finance"
---

# Enterprise Invoicing, Net Payment Terms, Tax & Delinquency Policy (v2.2)

## Net Payment Terms Eligibility
Self-serve Starter, Growth, and Scale plans require a valid credit card or SEPA Direct Debit mandate on file. Bank-transfer (ACH/Wire/SEPA) invoice terms are available under strict annual contract value (ACV) thresholds:
- **Net-30 Payment Terms:** Available for annual contracts with **`ACV >= $15,000/year`** (standard sales operations approval).
- **Net-60 Payment Terms:** Available **ONLY** for annual contracts with **`ACV >= $50,000/year`** AND requires explicit **VP Finance written sign-off**.
- Net-90 terms are not offered under any standard commercial agreement.

## Tax & EU VAT Reverse Charge
- **European Union B2B Customers:** Supplying a valid VIES-verified EU VAT ID triggers the **EU VAT Reverse Charge mechanism** (`0%` VAT charged on VeloStack Ireland Ltd invoices). Without a valid VAT ID, local member-state VAT (17%–27%) is collected.
- **US Sales Tax:** Calculated dynamically by billing zip code via Avalara for states taxing SaaS infrastructure.

## Late Payment Grace Period & Suspension Timeline
1. **Day 1 – Day 10 Past Due (Grace Period):** Automated email reminders sent on Day 1, Day 5, and Day 9; zero service disruption.
2. **Day 11 – Day 29 Past Due (Soft-Throttle):** API rate limits are throttled by **50%** and dashboard write actions display an overdue banner (`billing_status=past_due`).
3. **Day 30 Past Due (Account Suspension):** API keys are suspended (`HTTP 402`) and webhook delivery pauses. Data is retained safely for **60 additional days** before scheduled deletion notice.

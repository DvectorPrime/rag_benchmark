---
doc_id: "pol-refund-dispute-2026"
title: "Customer Refund, Proration & Chargeback Dispute Policy (v3.0)"
category: "billing_sla"
service: "billing-engine"
doc_version: "3.0"
effective_date: "2026-08-01"
status: "active"
environment: "production"
audience: "support-and-finance"
supersedes: "pol-refund-dispute-2024"
---

# Customer Refund, Proration & Chargeback Dispute Policy (v3.0)

## Effective Date & Scope
Effective **August 1, 2026**, this policy governs all self-serve and Enterprise subscription refunds, billing credits, and payment disputes. It supersedes `pol-refund-dispute-2024` (v1.4).

## Annual & Monthly Plan Refund Rules
1. **Self-Serve Annual Plan Full Refund:** Customers on annual prepaid plans qualify for a **100% full refund within 14 calendar days** of initial purchase or renewal **ONLY IF** cumulative API usage during the billing period is strictly **under 10,000 API calls**.
2. **After 14 Days (or >= 10,000 API Calls):** Cash refunds are not issued. Eligible downgrades or mid-cycle cancellations receive **prorated account credits** applied toward future invoices (valid for 12 months).
3. **Monthly Plans:** Monthly subscriptions are non-refundable once the cycle starts, except for verified billing errors or duplicate charges.
4. **Duplicate Charges:** Verified duplicate charges caused by payment gateway retries or client idempotency failures are **auto-refunded within 48 hours** back to the original payment method at zero fee.

## Chargebacks & Dispute Fees
- Customers are strongly encouraged to open a Billing Support ticket prior to initiating a bank chargeback.
- If a customer files a chargeback **without first submitting a support ticket** and VeloStack wins or settles the dispute, a **$25 chargeback processing fee** is passed on to the merchant account (increased from $15 in 2024).
- Accounts with an unresolved fraudulent chargeback are automatically soft-suspended until Finance Ops clears the balance.

## Escalation Matrix
- Refunds `<= $500`: Tier-1 Billing Support may approve directly in Billing Admin.
- Refunds `$501 – $5,000`: Requires Billing Operations Manager approval.
- Refunds `> $5,000` or contract buyouts: Requires VP Finance sign-off.

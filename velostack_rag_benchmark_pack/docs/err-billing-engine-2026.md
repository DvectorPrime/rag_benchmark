---
doc_id: "err-billing-engine-2026"
title: "Billing Engine & Ledger Error Reference (v4.1)"
category: "api_errors"
service: "billing-engine"
doc_version: "4.1"
effective_date: "2026-09-01"
status: "active"
environment: "production"
audience: "engineering"
supersedes: "err-billing-engine-2024"
---

# Billing Engine & Ledger Error Reference (v4.1)

## Overview
This guide documents all production error codes emitted by `billing-engine` (API v4.1), including double-entry ledger rejections, idempotency enforcement, multi-currency FX quote locks, and acquirer velocity protections. This document replaces `err-billing-engine-2024` (v2.0).

## Key 2026 Behavioral Defaults
- **Idempotency Key TTL:** **24 hours** with strict SHA-256 body fingerprinting (`ERR-BILL-2017`).
- **FX Quote Lock Window:** **300 seconds (5 minutes)** (`ERR-BILL-2039`).
- **Monetary Precision:** Mandatory ISO-4217 integer minor units (`ERR-BILL-2023`).
- **Card Network Retry Guard:** Proactive block at 12 retries in 30 days (`ERR-BILL-2045`).

## Detailed Error Catalog

### ERR-BILL-2004 — Insufficient Ledger Account Balance for Settlement

- **HTTP Status:** `402`
- **Retryable:** `No`
- **Alert Severity:** `Medium`
- **Component:** `ledger-core`

**Summary & Root Cause**
A debit posting attempted to move funds out of a merchant reserve or prepaid credit balance that would result in a negative balance below the configured floor (`min_balance_minor_units=0`).

**Diagnostic Payload Example**
```json
{
  "error": {
    "code": "ERR-BILL-2004",
    "account_id": "acct_8821",
    "available_minor": 4200,
    "requested_minor": 9900,
    "currency": "USD"
  }
}
```

**Investigation Steps**
1. Query `veloctl ledger balance --account acct_8821 --include-pending` to check whether pending payout holds are locking available funds.
2. Confirm whether the merchant switched from auto-top-up to manual invoicing.

**Remediation & Prevention**
Prompt the merchant to settle open invoices or top up prepaid credits. Do not manually override ledger floor constraints without Finance Ops approval.

### ERR-BILL-2017 — Idempotency Key Payload Fingerprint Mismatch

- **HTTP Status:** `409`
- **Retryable:** `No (new key required)`
- **Alert Severity:** `Medium`
- **Component:** `idempotency-guard`

**Summary & Root Cause**
A client reused an `Idempotency-Key` UUIDv4 within its **24-hour TTL window**, but the canonical SHA-256 hash of the new request body differed from the original recorded payload. This prevents accidental double-charging or silent parameter mutation during retries.

**Diagnostic Payload Example**
```json
{
  "error": {
    "code": "ERR-BILL-2017",
    "idempotency_key": "8f3c2a10-9c4b-4d1e-a122-09f87c1123aa",
    "ttl_remaining_seconds": 61420
  }
}
```

**Investigation Steps**
1. Check whether the client generated the `Idempotency-Key` deterministically from a non-unique value (e.g., `customer_id + date` instead of `order_id + attempt`).
2. Verify whether middleware injected dynamic timestamps into the JSON body before signing retries.

**Remediation & Prevention**
Generate a fresh UUIDv4 per distinct mutation intent. When retrying the same operation after a 5xx or network timeout, resend the byte-identical payload with the original `Idempotency-Key`.

### ERR-BILL-2023 — Zero-Decimal Currency Fractional Minor Unit Violation

- **HTTP Status:** `400`
- **Retryable:** `No`
- **Alert Severity:** `Low`
- **Component:** `currency-normalizer`

**Summary & Root Cause**
Following the November 2025 JPY rounding postmortem (`pm-2025-11-ledger-rounding`), all monetary amounts must be passed as integer minor units. Zero-decimal currencies (`JPY`, `KRW`, `VND`) reject decimal values or pre-multiplied x100 integers when `currency_exponent_check=strict`.

**Diagnostic Payload Example**
```json
{
  "error": {
    "code": "ERR-BILL-2023",
    "currency": "JPY",
    "received_amount": "1500.50"
  }
}
```

**Investigation Steps**
1. Inspect client serializer to confirm it consults ISO-4217 minor unit exponents before encoding amounts.
2. Check if upstream ERP connectors hardcode `amount * 100` across all currencies.

**Remediation & Prevention**
Use VeloStack SDK v3 `Money.from_major(value, currency)` helper, which enforces ISO-4217 exponents (0 for JPY/KRW, 2 for USD/EUR/NGN, 3 for KWD/BHD).

### ERR-BILL-2028 — SEPA Direct Debit Mandate Micro-Deposit Expired

- **HTTP Status:** `422`
- **Retryable:** `Yes (re-initiate mandate)`
- **Alert Severity:** `Low`
- **Component:** `eu-clearing-adapter`

**Summary & Root Cause**
The customer failed to verify the two SEPA micro-deposit amounts within the 7-business-day verification window, causing the mandate state to transition to `expired`.

**Diagnostic Payload Example**
```json
{
  "error": {
    "code": "ERR-BILL-2028",
    "mandate_id": "mnd_eu_9914",
    "expired_after_business_days": 7
  }
}
```

**Investigation Steps**
1. Verify mandate status in the EU clearing ledger (`eu-central-1`).
2. Confirm whether IBAN belonged to a savings account that blocks direct debits.

**Remediation & Prevention**
Create a new mandate session or guide the customer to Instant SEPA Open Banking verification.

### ERR-BILL-2039 — Multi-Currency FX Quote Lock Expired

- **HTTP Status:** `410`
- **Retryable:** `Yes (fetch fresh quote)`
- **Alert Severity:** `Medium`
- **Component:** `fx-quoting-engine`

**Summary & Root Cause**
Guaranteed foreign-exchange rate locks issued by `/v3/billing/fx-quotes` expire strictly after **300 seconds (5 minutes)** to limit treasury volatility exposure. Submitting a capture or settlement referencing an expired `fx_quote_id` raises `ERR-BILL-2039`.

**Diagnostic Payload Example**
```json
{
  "error": {
    "code": "ERR-BILL-2039",
    "fx_quote_id": "fxq_20260901_77a",
    "lock_duration_seconds": 300
  }
}
```

**Investigation Steps**
1. Measure checkout funnel latency between quote generation and capture submission.
2. Check whether async webhook processing delayed capture beyond 5 minutes.

**Remediation & Prevention**
Request the FX quote immediately prior to payment confirmation rather than at cart creation. On `ERR-BILL-2039`, fetch a fresh quote, surface any rate delta > 0.5% to the payer, and retry capture.

### ERR-BILL-2045 — Card Network Soft-Decline Velocity Cap Triggered

- **HTTP Status:** `429`
- **Retryable:** `Yes (with smart backoff)`
- **Alert Severity:** `Medium`
- **Component:** `card-acquirer-router`

**Summary & Root Cause**
Visa and Mastercard enforce strict retry caps (maximum 15 re-attempts per card PAN within a rolling 30-day window). VeloStack proactively blocks further attempts with `ERR-BILL-2045` at attempt 12 to prevent network penalty fees ($0.10–$0.50 per excessive retry).

**Diagnostic Payload Example**
```json
{
  "error": {
    "code": "ERR-BILL-2045",
    "attempts_last_30d": 12,
    "network": "visa",
    "next_allowed_retry_at": "2026-09-10T00:00:00Z"
  }
}
```

**Investigation Steps**
1. Check whether the merchant's custom dunning job is retrying hard declines (`stolen_card`, `do_not_honor`) in a tight loop.
2. Review acquirer response codes in the Billing Dashboard.

**Remediation & Prevention**
Enable VeloStack Smart Dunning, which halts retries on hard declines immediately and spaces soft-decline retries across optimal payday windows.


## Reconciliation Escalation
Any 5xx error during `/v4/charges/capture` where the downstream acquirer state is uncertain must NEVER be retried without the original `Idempotency-Key`. If settlement totals diverge from the internal ledger by more than $100 or 0.05%, follow `rb-billing-reconciliation-2026`.

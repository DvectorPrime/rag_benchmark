---
doc_id: "pm-2025-11-ledger-rounding"
title: "Postmortem PM-2025-11: JPY Zero-Decimal Currency Ledger Reconciliation Variance"
category: "postmortems_guides"
service: "billing-engine"
doc_version: "1.0"
effective_date: "2025-11-22"
status: "active"
environment: "production"
audience: "engineering"
---

# Postmortem PM-2025-11: JPY Zero-Decimal Currency Ledger Reconciliation Variance

- **Incident Date:** November 18, 2025
- **Severity:** SEV-2
- **Financial Impact:** Temporary **$14,200 USD equivalent** reconciliation variance across 412 Japanese Yen (`JPY`) merchant settlements (zero customer fund loss after contra-entry adjustment).

## Root Cause Analysis
A newly deployed settlement adapter divided all incoming acquirer integer amounts by `100.0` using IEEE-754 `float64` before converting to USD reporting totals—ignoring that `JPY` is a **zero-decimal currency** (ISO-4217 exponent `0`). Because floating-point precision drifted across batched line items, the nightly reconciliation job flagged a $14,200 mismatch.

## Permanent Corrective Actions
1. Eliminated all `float64` arithmetic in `billing-engine` in favor of `BIGINT` integer minor units (`arch-billing-double-entry-ledger-2026`).
2. Enforced strict ISO-4217 exponent validation raising `ERR-BILL-2023` on invalid decimal formatting.
3. Lowered automated reconciliation audit thresholds to `> $100` OR `> 0.05%` (`rb-billing-reconciliation-2026`).

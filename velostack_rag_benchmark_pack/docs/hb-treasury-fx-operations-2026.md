---
doc_id: "hb-treasury-fx-operations-2026"
title: "Handbook: Multi-Currency Treasury, FX Quoting & Settlement Operations"
category: "handbooks"
service: "billing-engine"
doc_version: "1.0"
effective_date: "2026-07-02"
status: "active"
environment: "production"
audience: "engineering"
---

# Handbook: Multi-Currency Treasury, FX Quoting & Settlement Operations

## Supported Currencies & Minor-Unit Precision
`billing-engine` settles 19 currencies across Stripe, Adyen, and SEPA clearing rails, storing all figures as `BIGINT` integer minor units (`ERR-BILL-2023`):
- **0-Decimal Currencies (exponent 0):** `JPY`, `KRW`, `VND`.
- **2-Decimal Currencies (exponent 2):** `USD`, `EUR`, `GBP`, `CAD`, `AUD`, `NGN`, `ZAR`, `BRL`, `SGD`.
- **3-Decimal Currencies (exponent 3):** `KWD`, `BHD`, `OMR`.

## FX Lock Risk Governance
Guaranteed FX quotes expire strictly after **300 seconds (5 minutes)** (`ERR-BILL-2039`) to cap treasury mark-to-market exposure during central-bank announcements (`inc-2025-12-fx-volatility-spike`). Automated 6-hour reconciliation flags variances exceeding `$100` or `0.05%` (`rb-billing-reconciliation-2026`), and compensating journal adjustments above `$5,000` require joint VP Engineering and VP Finance approval.

---
doc_id: "err-billing-engine-2024"
title: "Billing Engine Error Reference (Legacy v2.0 — DEPRECATED)"
category: "api_errors"
service: "billing-engine"
doc_version: "2.0"
effective_date: "2024-04-20"
status: "deprecated"
environment: "production"
audience: "engineering"
---

# Billing Engine Error Reference (Legacy v2.0 — DEPRECATED)

> **DEPRECATION NOTICE:** Superseded by `err-billing-engine-2026` (v4.1). Do not use these legacy TTLs or behaviors for 2026 integrations.

## Legacy 2024 Billing Parameters
- **Idempotency Key TTL (2024):** Keys expired after **12 hours** and were compared by key string alone without payload body hashing.
- **FX Quote Lock Window (2024):** Multi-currency FX quotes remained locked for **900 seconds (15 minutes)** across all currencies.
- **Decimal Amounts (2024):** Floating-point major unit decimals (e.g., `19.99`) were accepted on legacy v2 endpoints prior to the November 2025 JPY rounding incident.

### ERR-BILL-2017 (Legacy 2024)
In v2.0, `ERR-BILL-2017` only fired when two identical idempotency keys arrived simultaneously in flight (concurrent lock contention). Reusing a key after completion returned the cached response even if the amount changed.

### ERR-BILL-2039 (Legacy 2024)
In v2.0, FX quote expiration occurred after **900 seconds**, and expired quotes could be automatically re-quoted silently when `auto_requote=true` was passed. That flag was removed in v4.0 due to regulatory disclosure rules.

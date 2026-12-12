---
doc_id: "arch-billing-double-entry-ledger-2026"
title: "Architecture Design: Immutable Double-Entry Billing Ledger (v3.0)"
category: "architecture"
service: "billing-engine"
doc_version: "3.0"
effective_date: "2026-06-12"
status: "active"
environment: "production"
audience: "engineering"
---

# Architecture Design: Immutable Double-Entry Billing Ledger (v3.0)

## Invariants & Data Model
Every financial movement in VeloStack (`charge`, `refund`, `payout`, `fee`, `sla_credit`) is recorded as a balanced double-entry transaction in PostgreSQL:
- **Append-Only Enforcement:** Database triggers and RBAC revoke `UPDATE` and `DELETE` privileges on `ledger_entries` even for the application role. Corrections require compensating contra-entries (`rb-billing-reconciliation-2026`).
- **Integer Minor Units Only:** All monetary amounts are stored as `BIGINT` minor units (e.g., US cents, NGN kobo, JPY yen with exponent 0) to completely eliminate IEEE-754 floating-point drift (`pm-2025-11-ledger-rounding`).
- **Zero-Sum Constraint:** A PostgreSQL `DEFERRABLE INITIALLY DEFERRED` constraint trigger asserts `SUM(signed_amount_minor) == 0` per `journal_id` and `currency` before commit.

## Idempotency Engine
All mutating billing endpoints require a UUIDv4 `Idempotency-Key` header:
- Keys are stored in `idempotency_keys` with a **24-hour TTL** alongside the canonical **SHA-256 hash** of the request payload.
- Replaying the identical key + identical body returns the cached HTTP response without re-executing ledger postings.
- Replaying the same key with a modified payload immediately rejects with HTTP `409` (`ERR-BILL-2017`).
- Every 6 hours, the automated reconciliation worker compares settled ledger balances against Stripe/Adyen files, escalating variances `> $100` or `> 0.05%`.

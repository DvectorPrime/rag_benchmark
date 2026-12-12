---
doc_id: "rb-billing-reconciliation-2026"
title: "Runbook: End-of-Day Billing & Acquirer Ledger Reconciliation (v3.1)"
category: "runbooks"
service: "billing-engine"
doc_version: "3.1"
effective_date: "2026-10-01"
status: "active"
environment: "production"
audience: "engineering"
---

# Runbook: End-of-Day Billing & Acquirer Ledger Reconciliation (v3.1)

## Automated Reconciliation Schedule & Audit Triggers
The billing reconciliation engine runs automatically **every 6 hours** (00:00, 06:00, 12:00, 18:00 UTC), comparing VeloStack's immutable double-entry ledger against external settlement files from Stripe, Adyen, and SEPA clearing banks.

An automated **Finance-Engineering Audit** and SEV-2 alert are triggered whenever the net variance exceeds **EITHER**:
- **Absolute Dollar Threshold:** **`> $100.00`** (10,000 minor units USD equivalent), **OR**
- **Relative Volume Threshold:** **`> 0.05%`** of gross settled volume for the reconciliation window.

Variances below both thresholds are logged as `minor_timing_drift` and re-evaluated on the next 6-hour sweep (typically resolving when in-flight midnight settlements clear).

## Investigation Workflow
1. Pull the detailed variance diff report:
   ```bash
   veloctl ledger recon-diff --window 2026-10-01T00:00Z --acquirer all --format table
   ```
2. Categorize each unmatched transaction ID into one of four buckets:
   - `MISSING_IN_LEDGER`: Acquirer captured funds, but our webhook or capture callback timed out (`ERR-GW-4029`).
   - `MISSING_IN_ACQUIRER`: Internal ledger posted capture, but acquirer rolled back or rejected.
   - `FX_ROUNDING_DELTA`: Zero-decimal currency (`JPY`, `KRW`) or expired FX quote mismatch (`ERR-BILL-2023` / `ERR-BILL-2039`).
   - `DUPLICATE_CAPTURE`: Client retried without preserving `Idempotency-Key`.

## Shadow-Ledger Dry Run & Posting Adjustments
Never execute direct `UPDATE` or `DELETE` SQL queries on `ledger_entries`—the table is strictly append-only. All corrections must be posted as compensating contra-entries:
1. Run a shadow-ledger dry run first:
   ```bash
   veloctl ledger adjust --diff-file recon_20261001.json --dry-run
   ```
2. Verify the dry run reduces net variance to `$0.00` and preserves double-entry sum-to-zero invariants (`SUM(debits) == SUM(credits)`).
3. Obtain dual approval:
   - Adjustments `<= $5,000`: Billing On-Call Lead + Accounting Manager.
   - Adjustments `> $5,000`: VP Engineering + VP Finance written sign-off in `#fin-ledger-approvals`.
4. Commit the compensating journal entries with `--confirm-prod-token` and archive the signed PDF diff for annual SOX/SOC 2 auditors.

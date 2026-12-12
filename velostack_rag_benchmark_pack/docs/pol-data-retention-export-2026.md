---
doc_id: "pol-data-retention-export-2026"
title: "Customer Data Retention, Offboarding & Portability Policy (v2.0)"
category: "billing_sla"
service: "storage-vault"
doc_version: "2.0"
effective_date: "2026-06-01"
status: "active"
environment: "production"
audience: "customers"
---

# Customer Data Retention, Offboarding & Portability Policy (v2.0)

## Active Account Retention Windows
- **Transaction & Ledger Records:** Retained for the life of the active account plus **7 years** (statutory financial compliance).
- **API Request Logs & Traces (ClickHouse):** **30 days hot queryable**, **365 days cold S3 archive** (6 years for HIPAA BAA accounts).
- **Webhook Delivery Attempt Logs:** **14 days** detailed payload inspection; **72 hours** DLQ replay retention (`rb-webhook-storm-mitigation-2026`).

## Post-Cancellation Export Window
Upon voluntary account cancellation, organizations have **30 calendar days** to export all JSON/Parquet archives via `/v3/exports/bulk` or `veloctl data export`. After Day 30, live database records are queued for deletion and cryptographic shredding completes within 30 days thereafter.

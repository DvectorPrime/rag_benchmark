---
doc_id: "sec-data-residency-gdpr-2026"
title: "Data Residency, Regional Sovereignty & GDPR Erasure Policy (v3.3)"
category: "security_policies"
service: "storage-vault"
doc_version: "3.3"
effective_date: "2026-07-01"
status: "active"
environment: "production"
audience: "engineering"
supersedes: "sec-data-residency-gdpr-2024"
---

# Data Residency, Regional Sovereignty & GDPR Erasure Policy (v3.3)

## Regional Storage Boundaries
Customer payloads, database shards, and object vault buckets are strictly pinned at tenant onboarding to one of three sovereign regions. Cross-region replication of unencrypted PII is blocked at the VPC routing and IAM policy layer:
- **European Union (EU):** `eu-central-1` (**Frankfurt, Germany**) — primary EU sovereign region (replaces legacy `eu-west-1` Dublin used in 2024).
- **United States (US):** `us-east-1` (**Northern Virginia**) with DR replica in `us-west-2` (Oregon).
- **Asia-Pacific (APAC):** `ap-southeast-1` (**Singapore**).

## Telemetry & Observability PII Scrubbing
OpenTelemetry collectors run an inline PII redaction processor before shipping logs or traces to ClickHouse. Email addresses, PANs, IBANs, and `Authorization` headers are scrubbed at the regional collector edge so EU personal data never crosses into US observability clusters.

## GDPR Article 17 — Right to Erasure SLAs (2026)
When an EU data subject or customer tenant submits a verified Right to Erasure request via `/v3/privacy/erasure-requests` or `privacy@velostack.io`:
1. **Primary Live Systems & Indexes:** All personal data in active PostgreSQL shards, Redis caches, ClickHouse hot logs, and Apache Iceberg lakehouse tables MUST be purged within **14 calendar days** (tightened from 30 days in our 2024 policy).
2. **Immutable Cold Backups & Snapshots:** Because WAL archives and disaster-recovery snapshots cannot be mutated in place, VeloStack employs **per-tenant cryptographic shredding (crypto-shredding)**—destroying the tenant's dedicated KMS Data Encryption Key (DEK) wrapper within **30 calendar days**, rendering all historical cold-backup copies permanently unreadable.
3. **Statutory Financial Retention Exception:** Double-entry billing ledger records required under EU/local tax law are pseudonymized (replacing customer PII with salted irreversible hashes) while retaining invoice totals and tax IDs for 7 years.

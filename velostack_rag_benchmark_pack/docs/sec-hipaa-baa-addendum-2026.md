---
doc_id: "sec-hipaa-baa-addendum-2026"
title: "Healthcare & HIPAA BAA Compliance Addendum (v1.3)"
category: "security_policies"
service: "storage-vault"
doc_version: "1.3"
effective_date: "2026-04-10"
status: "active"
environment: "production"
audience: "engineering"
---

# Healthcare & HIPAA BAA Compliance Addendum (v1.3)

## Scope
Applies exclusively to Enterprise customers who have executed a signed **Business Associate Agreement (BAA)** for handling Protected Health Information (PHI) in US regions (`us-east-1` / `us-west-2`).

## Additional HIPAA Controls
- Dedicated single-tenant PostgreSQL shards with BYOK KMS mandatory (`sec-encryption-standards-2026`).
- Audit logs of every PHI read/write event are retained in immutable ClickHouse cold S3 archives for **6 years** (2,190 days), overriding standard 365-day retention.
- Breach notification for unsecured PHI follows HHS OCR requirements (written notice to Covered Entity within **24 hours** of confirmed breach discovery, consistent with Enterprise SLA).
- **Non-Eligible Services:** `webhook-dispatcher` must run in `thin_payload_mode=true` for HIPAA tenants so zero PHI traverses third-party webhook payloads.

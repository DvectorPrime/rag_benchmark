---
doc_id: "err-storage-vault-2026"
title: "Storage Vault & KMS Error Reference (v2.9)"
category: "api_errors"
service: "storage-vault"
doc_version: "2.9"
effective_date: "2026-09-12"
status: "active"
environment: "production"
audience: "engineering"
---

# Storage Vault & KMS Error Reference (v2.9)

## Overview
Documents encryption, BYOK KMS envelope handling, regional object storage, and multipart upload errors for `storage-vault`.

## Detailed Error Specifications

### ERR-STOR-6015 — KMS Envelope Decryption Key Version Mismatch

- **HTTP Status:** `500`
- **Retryable:** `No`
- **Alert Severity:** `Critical`
- **Component:** `vault-crypto-engine`

**Summary & Root Cause**
The Storage Vault attempted to unwrap a Data Encryption Key (DEK) using a Customer-Managed Key (CMK) ARN whose permissions were revoked by an Enterprise BYOK customer or whose key alias pointed to a scheduled-for-deletion key version.

**Diagnostic Payload Example**
```json
{
  "error": {
    "code": "ERR-STOR-6015",
    "org_id": "org_ent_771",
    "cmk_arn": "arn:aws:kms:eu-central-1:123456789012:key/ab91-...",
    "kms_code": "AccessDeniedException"
  }
}
```

**Investigation Steps**
1. Verify whether the customer intentionally revoked BYOK access (kill-switch) or performed an unannounced AWS IAM policy edit.
2. Check `veloctl secrets kms-health --org org_ent_771`.

**Remediation & Prevention**
Do NOT retry in a tight loop (triggers AWS KMS throttling). Mark the tenant's BYOK vault as `SUSPENDED_BYOK`, page the Enterprise TAM, and restore once the customer grants `kms:Decrypt` and `kms:GenerateDataKey` back to the VeloStack regional IAM role.

### ERR-STOR-6023 — Multipart Upload Part Limit Exceeded

- **HTTP Status:** `400`
- **Retryable:** `No`
- **Alert Severity:** `Low`
- **Component:** `object-ingest-proxy`

**Summary & Root Cause**
The client attempted to upload an object using more than **10,000 multipart parts** (e.g., uploading a 60GB archive in 5MB chunks). Maximum single object size is 5TB, requiring larger part sizes above 50GB.

**Diagnostic Payload Example**
```json
{
  "error": {
    "code": "ERR-STOR-6023",
    "part_number": 10001,
    "max_parts": 10000
  }
}
```

**Investigation Steps**
Inspect client upload chunk size configuration.

**Remediation & Prevention**
Increase multipart chunk size to at least `64MB` for files exceeding 50GB so total part count remains well below 10,000.

---
doc_id: "arch-storage-vault-byok-2026"
title: "Architecture Design: Storage Vault Envelope Encryption & BYOK KMS (v2.4)"
category: "architecture"
service: "storage-vault"
doc_version: "2.4"
effective_date: "2026-07-19"
status: "active"
environment: "production"
audience: "engineering"
---

# Architecture Design: Storage Vault Envelope Encryption & BYOK KMS (v2.4)

## Two-Layer Envelope Hierarchy
Every uploaded object and database backup is encrypted using a unique **AES-256-GCM Data Encryption Key (DEK)** generated via AWS KMS `GenerateDataKey`. The plaintext DEK never touches disk; only the KMS-encrypted ciphertext DEK is stored alongside the object metadata.

## Enterprise BYOK Architecture
Enterprise tenants may register their own AWS KMS CMK ARN in their pinned sovereign region:
- VeloStack caches unwrapped DEKs in encrypted worker RAM for at most **5 minutes** (`dek_cache_ttl=300s`) to balance KMS API cost against rapid kill-switch responsiveness.
- If a customer revokes our IAM key policy, all new object reads fail within 5 minutes with `ERR-STOR-6015`, placing the tenant vault in `SUSPENDED_BYOK` without corrupting underlying ciphertext.
- Multipart uploads support objects up to **5TB** across a maximum of **10,000 parts** (`ERR-STOR-6023`).

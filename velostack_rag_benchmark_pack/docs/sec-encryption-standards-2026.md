---
doc_id: "sec-encryption-standards-2026"
title: "Cryptographic & Encryption Standards Policy (v3.0)"
category: "security_policies"
service: "storage-vault"
doc_version: "3.0"
effective_date: "2026-03-20"
status: "active"
environment: "production"
audience: "engineering"
---

# Cryptographic & Encryption Standards Policy (v3.0)

## Data at Rest
- All databases, S3 object buckets, Iceberg tables, and EBS volumes are encrypted using **AES-256-GCM** envelope encryption.
- Each tenant's data encryption key (DEK) is wrapped by a regional AWS KMS key, enabling instant **cryptographic shredding** for GDPR erasure (`sec-data-residency-gdpr-2026`).
- **Enterprise BYOK (Bring Your Own Key):** Enterprise customers can supply their own AWS KMS Customer-Managed Key (CMK) ARN. Revoking VeloStack's `kms:Decrypt` permission immediately halts data reads (`ERR-STOR-6015`).

## Data in Transit (TLS Rules)
- **Public API Ingress (`api.velostack.io`, `auth.velostack.io`):** **TLS 1.3 mandatory** across all production ingress endpoints. TLS 1.0, TLS 1.1, and TLS 1.2 are rejected at the public API edge.
- **Outbound Webhook Egress Exception:** While TLS 1.3 is strongly preferred, **TLS 1.2 is temporarily permitted ONLY on legacy outbound webhook egress** (`webhook-dispatcher`) through **December 31, 2026** to give legacy enterprise merchants migration runway. TLS 1.0 and TLS 1.1 are blocked unconditionally (`ERR-WH-3029`).
- **East-West Service Mesh:** Mutual TLS (mTLS) using SPIFFE/SPIRE short-lived X.509 SVIDs (4-hour TTL).

## Password & Token Hashing
- Interactive user passwords MUST be hashed with **Argon2id** using minimum parameters: **`m=65536` (64 MiB memory), `t=3` iterations, `p=4` parallelism**, and a unique 16-byte cryptographic random salt per user.
- Opaque API tokens (`vs_live_*`) and rotating refresh tokens are never stored in plaintext; only their **SHA-256** digest is persisted in Redis/PostgreSQL.

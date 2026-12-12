---
doc_id: "sec-secrets-management-2026"
title: "Secrets Management, Rotation Cadence & Leak Response Policy (v3.1)"
category: "security_policies"
service: "storage-vault"
doc_version: "3.1"
effective_date: "2026-08-12"
status: "active"
environment: "production"
audience: "engineering"
---

# Secrets Management, Rotation Cadence & Leak Response Policy (v3.1)

## Core Architecture
All production credentials are issued and managed through **HashiCorp Vault** with dynamic short-lived leases wherever supported. Hardcoding secrets in source repositories, Docker images, or Terraform state files is a policy violation enforced by mandatory **TruffleHog** pre-commit hooks and GitHub Actions CI scanners.

## Mandatory Rotation Cadences
- **Database Root & Admin Credentials:** Rotated every **30 days** automatically via Vault Database Secrets Engine.
- **Service-to-Service API Keys & Webhook Signing Secrets:** Rotated every **90 days** (with 24-hour dual-secret grace overlap for webhook secrets).
- **JWT Signing Keys (`auth-service`):** Rotated every **90 days** following `rb-auth-key-rotation-2026` (72-hour dual-key overlap).
- **Workload mTLS X.509 SVIDs (SPIFFE/SPIRE):** Auto-rotated every **2 hours** (4-hour TTL).

## Leaked Secret Revocation SLA
If TruffleHog, GitHub Secret Scanning, or a customer reports a leaked production credential (`vs_live_*`, AWS key, or Vault token):
- **Revocation SLA:** The exposed key MUST be revoked within **15 minutes** of detection (`veloctl secrets revoke --prefix <key_prefix> --confirm-prod-token "$PROD_TOK"`).
- Audit the last 30 days of ClickHouse access logs for the revoked key prefix to determine if unauthorized reads/writes occurred; if PII was accessed, trigger `sec-incident-breach-notification-2026`.

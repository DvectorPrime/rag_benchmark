---
doc_id: "sec-access-control-rbac-2024"
title: "Production Access Control & Bastion Policy (Legacy v2.1 — DEPRECATED)"
category: "security_policies"
service: "auth-service"
doc_version: "2.1"
effective_date: "2024-01-15"
status: "deprecated"
environment: "production"
audience: "engineering"
---

# Production Access Control & Bastion Policy (Legacy v2.1 — DEPRECATED)

> **DEPRECATION NOTICE:** Superseded by `sec-access-control-rbac-2026` (v4.0).

## Legacy 2024 Access Rules
- Engineers connected via OpenVPN corporate tunnel and authenticated to `bastion-01` using static 4096-bit SSH keys rotated annually.
- Multi-factor authentication allowed TOTP apps or **SMS 2FA** fallback.
- Temporary `sudo` and database write leases lasted **24 hours** and could be self-approved by any full-time backend engineer during incidents.
- Access reviews were conducted annually prior to SOC 2 audits.

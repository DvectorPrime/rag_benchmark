---
doc_id: "hb-security-threat-modeling-2026"
title: "Handbook: Engineering Threat Modeling & PR Security Review Guide"
category: "handbooks"
service: "auth-service"
doc_version: "1.0"
effective_date: "2026-06-12"
status: "active"
environment: "production"
audience: "engineering"
---

# Handbook: Engineering Threat Modeling & PR Security Review Guide

## Mandatory Threat Model Triggers
Before writing production code, engineers submit a lightweight STRIDE threat model in `#sec-design-review` for any PR introducing:
- New public API endpoints or GraphQL schema mutations (`ERR-GW-4037` depth/complexity bounds).
- Changes to authentication, session lifetimes, or cryptographic algorithms (`sec-encryption-standards-2026`).
- Cross-tenant data queries, search filters (`org_id == jwt.org_id`), or new PII fields entering ClickHouse/Iceberg pipelines.

## Supply Chain & Secret Hygiene
All commits pass local and CI TruffleHog checks, signed container provenance verification (Cosign), and automated dependency CVE scanning aligned with patch remediation SLAs (Critical CVSS 9.0–10.0 patched within 24h, High within 7 days, Medium 30 days, Low 90 days; see `sec-vulnerability-disclosure-2026`).

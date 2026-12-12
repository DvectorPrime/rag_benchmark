---
doc_id: "sec-uk-apac-residency-addendum-2026"
title: "UK GDPR & APAC PDPA Regional Compliance Addendum (v1.4)"
category: "security_policies"
service: "storage-vault"
doc_version: "1.4"
effective_date: "2026-07-01"
status: "active"
environment: "production"
audience: "engineering"
---

# UK GDPR & APAC PDPA Regional Compliance Addendum (v1.4)

## Regional Mapping
- **United Kingdom Tenants:** Hosted in `eu-central-1` (Frankfurt) under EU-UK adequacy decisions; optional dedicated UK sovereign cluster (`eu-west-2` London) is available as an Enterprise add-on ($1,500/month minimum commitment).
- **Singapore & APAC Tenants:** Pinned to `ap-southeast-1` (Singapore) in compliance with Singapore PDPA and Australian Privacy Principles.
- **Erasure Timelines:** UK GDPR mirrors EU GDPR (**14 calendar days** live systems, **30 calendar days** cold-backup crypto-shredding). Singapore PDPA data access and correction requests are completed within **21 calendar days**.

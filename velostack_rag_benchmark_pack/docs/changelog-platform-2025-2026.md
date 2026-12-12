---
doc_id: "changelog-platform-2025-2026"
title: "VeloStack Platform Changelog & Breaking Changes Log (2025–2026)"
category: "postmortems_guides"
service: "observability-hub"
doc_version: "1.0"
effective_date: "2026-10-15"
status: "active"
environment: "production"
audience: "engineering"
---

# VeloStack Platform Changelog & Breaking Changes Log (2025–2026)

## Q4 2026
- **2026-10-01:** Pricing v4.0 (`pol-api-rate-limits-pricing-2026`) takes effect: Starter $49/mo (100k calls), Growth $299/mo (2M calls, $0.40/1k overage), Scale $1,200/mo (15M calls, $0.25/1k overage).
- **2026-10-08:** `veloctl` v2.9 adds `veloctl secrets kms-health` and strict `--confirm-prod-token` validation across all mutating subcommands.

## Q3 2026
- **2026-09-01:** Enterprise SLA v3.2 upgraded uptime guarantee from 99.95% to **99.99%**, expanded credit claim window to 30 days, and raised maximum credit cap to 50%.
- **2026-08-01:** Refund Policy v3.0 tightened annual full-refund window from 30 days to **14 days** (< 10,000 API calls) and updated chargeback fee to $25.
- **2026-07-01:** EU sovereign primary region completed migration from `eu-west-1` (Dublin) to `eu-central-1` (Frankfurt); GDPR live erasure SLA shortened to **14 calendar days** with 30-day crypto-shredding.

## Q2 2026
- **2026-06-14:** Deployed per-tenant webhook queues, 15-failure circuit breaker (`ERR-WH-3022`), and +/-20% jittered backoff following `pm-2026-06-webhook-storm`.
- **2026-06-01:** Hard sunset of legacy `X-Velo-Legacy-Key` header (`ERR-AUTH-1025`).

## Q1 2026 & Late 2025
- **2026-03-28:** Enforced 72-hour dual-key JWKS overlap and `max-age=300` CDN rule after `pm-2026-03-jwks-outage`.
- **2025-12-01:** Completed migration from static SSH bastions to Teleport JIT 4-hour leases and mandatory hardware FIDO2 WebAuthn MFA.
- **2025-11-22:** Enforced integer minor units (`ERR-BILL-2023`) and 300s FX quote locks (`ERR-BILL-2039`) following the JPY rounding incident.

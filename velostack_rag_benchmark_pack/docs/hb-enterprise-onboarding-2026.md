---
doc_id: "hb-enterprise-onboarding-2026"
title: "Handbook: Enterprise Customer Technical Onboarding & TAM Checklist"
category: "handbooks"
service: "billing-engine"
doc_version: "1.0"
effective_date: "2026-09-05"
status: "active"
environment: "production"
audience: "engineering"
---

# Handbook: Enterprise Customer Technical Onboarding & TAM Checklist

## Kickoff Milestones (Days 1–14)
1. **Sovereign Region Pinning:** Confirm primary tenant region (`us-east-1`, `eu-central-1`, or `ap-southeast-1`) and whether the dedicated UK cluster add-on (`eu-west-2`, $1,500/mo) or HIPAA BAA (6-year audit retention, `thin_payload_mode=true`) applies.
2. **Enterprise SSO & Security Setup:** Configure SAML 2.0 (`https://auth.velostack.io/sso/saml/<org_slug>/acs`, SHA-256) and verify FIDO2/IdP policies. If BYOK KMS is requested (included at no charge on Enterprise), validate CMK IAM role grants via `veloctl secrets kms-health`.
3. **Commercial & Billing Setup:** Confirm Net-30 terms (`ACV >= $15,000/yr`) or VP-Finance-approved Net-60 terms (`ACV >= $50,000/yr`), validate EU VAT ID for reverse charge, and register `sla-claims@velostack.io` contacts (99.99% Enterprise SLA, 30-day claim window).
4. **Integration Readiness:** Confirm SDK v3.1+ adoption, UUIDv4 `Idempotency-Key` middleware, raw-body `X-Velo-Signature-256` verification, and TLS 1.3 ingress compatibility.

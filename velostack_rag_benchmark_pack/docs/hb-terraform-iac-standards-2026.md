---
doc_id: "hb-terraform-iac-standards-2026"
title: "Handbook: Infrastructure-as-Code & Terraform Module Governance (2026)"
category: "handbooks"
service: "compute-mesh"
doc_version: "1.0"
effective_date: "2026-05-10"
status: "active"
environment: "production"
audience: "engineering"
---

# Handbook: Infrastructure-as-Code & Terraform Module Governance (2026)

## State Isolation & Drift Detection
Terraform state files are stored in encrypted regional S3 buckets (AES-256-GCM) with DynamoDB state locking. Never store plaintext secrets or API keys inside `.tfvars` or outputs (enforced by TruffleHog CI checks; see `sec-secrets-management-2026`).

## Regional Sovereign Guardrails
Every Terraform workspace enforces Open Policy Agent (OPA) compliance policies at `terraform plan`:
- EU resources MUST deploy exclusively to `eu-central-1` (Frankfurt), rejecting accidental `us-east-1` or legacy `eu-west-1` S3 replication rules.
- Public CDN Terraform rules are forbidden from overriding `Cache-Control: public, max-age=300` on `/.well-known/jwks.json` (`pm-2026-03-jwks-outage`).
- All EKS node groups must specify Linux 6.6 AMIs with unified cgroup v2 and IMDSv2 hop-limit 1.

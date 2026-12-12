---
doc_id: "sec-access-control-rbac-2026"
title: "Production Access Control, Zero-Trust & JIT Elevation Policy (v4.0)"
category: "security_policies"
service: "auth-service"
doc_version: "4.0"
effective_date: "2026-09-01"
status: "active"
environment: "production"
audience: "engineering"
supersedes: "sec-access-control-rbac-2024"
---

# Production Access Control, Zero-Trust & JIT Elevation Policy (v4.0)

## Policy Statement
VeloStack enforces **Zero-Trust, Least-Privilege, Just-In-Time (JIT)** access to all production infrastructure, Kubernetes clusters, and customer databases. Standing privileged access (`prod-admin`, `prod-db-write`) is strictly prohibited. This policy supersedes `sec-access-control-rbac-2024` (v2.1).

## Authentication Requirements for Staff
- **Hardware MFA Mandatory:** Every engineer and operations staff member must authenticate using **hardware FIDO2 WebAuthn keys** (e.g., YubiKey 5 Series or TouchID Platform Authenticator backed by MDM). **SMS OTP and voice-call 2FA are strictly banned** across all corporate and cloud accounts.
- **No Static SSH Keys or Legacy VPN:** Direct SSH bastion access via static `~/.ssh/id_rsa` keys was decommissioned in Q4 2025. All shell, Kubernetes (`kubectl`), and database sessions route exclusively through **Teleport** using short-lived certificates bound to Okta SSO identity.

## Just-In-Time (JIT) Elevation Rules
1. **Maximum Lease Duration:** Every elevated Teleport production role carries a hard maximum lease of **4 hours** (`max_session_ttl: 4h`), after which certificates automatically expire and active sessions terminate.
2. **Peer Approval Matrix:**
   - `prod-read-only` (logs, metrics, non-PII dashboards): Auto-approved for on-call engineers with an active PagerDuty incident ID.
   - `prod-ops-write` (deployments, `veloctl` failover/purge, `prod-identity-operator`): Requires **1 peer approval** from a senior engineer in `#sec-approvals`.
   - `prod-db-write` (production database console or ledger adjustments): Requires **2 approvals** (1 Staff Engineer + 1 Engineering Manager or Security On-Call) and automatically records full SQL session transcripts to immutable WORM S3 audit storage.

## Access Recertification & Offboarding
- **Quarterly Access Reviews:** All role mappings and GitHub/AWS permissions undergo mandatory quarterly recertification by department heads.
- **Offboarding SLA:** Upon involuntary termination, Okta SCIM revokes SSO, Teleport certificates, and active API tokens within **15 minutes**.

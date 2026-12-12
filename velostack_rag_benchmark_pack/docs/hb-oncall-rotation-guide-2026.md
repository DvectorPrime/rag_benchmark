---
doc_id: "hb-oncall-rotation-guide-2026"
title: "Handbook: Production On-Call Rotation, Handoffs & Escalation (2026)"
category: "handbooks"
service: "observability-hub"
doc_version: "1.0"
effective_date: "2026-08-01"
status: "active"
environment: "production"
audience: "engineering"
---

# Handbook: Production On-Call Rotation, Handoffs & Escalation (2026)

## Rotation Structure & Compensation
VeloStack operates follow-the-sun primary and secondary on-call rotations across three engineering hubs (US East, Central Europe, and Singapore). Each shift runs 7 consecutive days starting Tuesday at 15:00 UTC. Engineers receive dedicated recovery comp time whenever paged outside 08:00–20:00 local hours.

## PagerDuty Escalation Policy & Expectations
- **SEV-1 Acknowledgment:** Primary on-call MUST acknowledge within **15 minutes** (auto-escalates to Secondary at 10 minutes and Engineering Manager at 15 minutes; see `rb-observability-alert-fatigue-2026`).
- **SEV-2 Acknowledgment:** Primary acknowledges within **30 minutes**.
- **Incident Commander (IC) Role:** For every SEV-1, the senior responder assumes IC in `#inc-war-room`, delegates Communications Lead (Status Page updates every 30 minutes), and delegates Operations Lead (running `veloctl` mitigations via Teleport JIT).

## Mandatory Pre-Shift Readiness Checklist
1. Verify hardware FIDO2 YubiKey works with Okta SSO and Teleport (`tsh login --proxy=teleport.velostack.io`).
2. Confirm `veloctl` CLI is updated to `>= v2.9` (`veloctl version`).
3. Review open SEV-2/SEV-3 handoff notes from the outgoing primary, including any quarantined webhook endpoints (`veloctl dlq top-offenders`) or active SLO burn warnings.
4. Confirm PagerDuty push override is enabled on mobile Focus/Do-Not-Disturb settings.

## Healthy On-Call Metrics
Teams track weekly page load; any rotation exceeding **4 off-hours pages per week** for two consecutive weeks triggers a mandatory reliability sprint where feature work pauses until noisy monitors are tuned or root causes fixed.

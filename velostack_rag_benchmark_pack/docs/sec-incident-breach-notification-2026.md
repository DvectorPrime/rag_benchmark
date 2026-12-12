---
doc_id: "sec-incident-breach-notification-2026"
title: "Security Incident & Legal Data Breach Notification Policy (v2.7)"
category: "security_policies"
service: "observability-hub"
doc_version: "2.7"
effective_date: "2026-09-25"
status: "active"
environment: "production"
audience: "engineering"
---

# Security Incident & Legal Data Breach Notification Policy (v2.7)

## Breach Classification
A **Confirmed Data Breach** occurs when unauthorized access, exfiltration, or exposure of customer Personal Identifiable Information (PII), payment credentials, or private tenant data is verified by Security Engineering—triggering an automatic **SEV-1** declaration.

## Mandatory External Notification Timelines
1. **Enterprise Customers:** VeloStack notifies affected Enterprise accounts (via designated security contact and TAM) within **24 hours** of confirming unauthorized access to their tenant data—even if forensic root-cause analysis is still underway.
2. **EU Supervisory Authorities (GDPR Article 33):** Legal & DPO submit formal regulatory notification within **72 hours** of becoming aware of a personal data breach affecting EU residents.
3. **Standard / Growth / Starter Customers:** Notified via email and status portal within **48 hours** of confirmed impact.

## Forensics & Chain of Custody
- Never terminate or wipe a compromised Kubernetes node or EC2 instance before Security Engineering snapshots volatile memory and EBS volumes (`veloctl failover fence-node` isolates network traffic while preserving forensic state).
- All evidence artifacts are hashed with SHA-256 and stored in the isolated `velo-forensics-worm` AWS account with Object Lock enabled.

---
doc_id: "rb-kubernetes-node-drain-2026"
title: "Runbook: Safe Production Kubernetes Node Drain & Graceful Shutdown (v2.2)"
category: "runbooks"
service: "compute-mesh"
doc_version: "2.2"
effective_date: "2026-04-28"
status: "active"
environment: "production"
audience: "engineering"
---

# Runbook: Safe Production Kubernetes Node Drain & Graceful Shutdown (v2.2)

## Overview
Draining production nodes in `compute-mesh` without dropping active payment or streaming gRPC connections requires honoring PodDisruptionBudgets (PDBs) and the mandatory **90-second graceful SIGTERM shutdown window**.

## Pre-Drain Checklist
- Confirm cluster autoscaler has spare capacity (`>= 15%` allocatable CPU/RAM headroom in the same AZ).
- Verify all critical services (`auth-service`, `billing-engine`, `api-gateway`) have `PodDisruptionBudget` `minAvailable >= 75%`.

## Execution Steps
1. Cordon the target node so no new pods schedule onto it:
   ```bash
   kubectl cordon ip-10-42-18-91.ec2.internal
   ```
2. Drain with PDB respect and 120s timeout (exceeding the 90s application SIGTERM grace period):
   ```bash
   kubectl drain ip-10-42-18-91.ec2.internal --ignore-daemonsets --delete-emptydir-data --grace-period=90 --timeout=180s
   ```
3. During SIGTERM, Envoy sidecars immediately return `503` on `/healthz/ready` (stopping new ingress within 5s) while allowing in-flight gRPC streams up to **90 seconds** to finish cleanly.
4. If a stateful pod blocks drain due to local NVMe scratch volumes, coordinate with Data Platform On-Call before force-evicting.

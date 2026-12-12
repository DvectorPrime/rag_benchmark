---
doc_id: "hb-kubernetes-autoscaling-tuning-2026"
title: "Handbook: EKS Karpenter Autoscaling, PDBs & Memory Tuning"
category: "handbooks"
service: "compute-mesh"
doc_version: "1.0"
effective_date: "2026-07-28"
status: "active"
environment: "production"
audience: "engineering"
---

# Handbook: EKS Karpenter Autoscaling, PDBs & Memory Tuning

## Horizontal & Node Autoscaling
- Stateless API tiers scale via KEDA/HPA targeting `60%` CPU utilization or `> 1,500` active Envoy requests per pod, scaling out within 45 seconds using Karpenter warm spot/on-demand pools.
- Stateful payment and ledger services run strictly on On-Demand instances with Guaranteed QoS (`requests.memory == limits.memory`) on cgroup v2 nodes (`arch-compute-mesh-isolation-2026`).
- Python/C++ workers enforce `MALLOC_ARENA_MAX=2` and streaming I/O to eliminate exit-code-137 `ERR-MESH-7018` kernel OOMKills.

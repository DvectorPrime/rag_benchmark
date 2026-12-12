---
doc_id: "arch-compute-mesh-isolation-2026"
title: "Architecture Design: Kubernetes Compute Mesh, cgroup v2 & SPIFFE mTLS (v2.3)"
category: "architecture"
service: "compute-mesh"
doc_version: "2.3"
effective_date: "2026-08-18"
status: "active"
environment: "production"
audience: "engineering"
---

# Architecture Design: Kubernetes Compute Mesh, cgroup v2 & SPIFFE mTLS (v2.3)

## Workload Isolation & Memory Governance
Production microservices run on Amazon EKS 1.31 nodes with Linux kernel 6.6 and **cgroup v2** unified hierarchies enabled:
- All pods set `requests.memory == limits.memory` (Guaranteed QoS class) for latency-sensitive payment and auth services.
- Exceeding `memory.max` triggers kernel OOMKill (`ERR-MESH-7018`, exit code 137). Python and C++ worker images ship with `MALLOC_ARENA_MAX=2` by default to curb glibc arena fragmentation.
- Graceful pod termination enforces `terminationGracePeriodSeconds: 100` with an explicit 90-second in-flight gRPC drain hook (`rb-kubernetes-node-drain-2026`).

## Zero-Trust Service Identity
Every service account receives a cryptographic SPIFFE ID (`spiffe://prod.velostack.io/ns/<ns>/sa/<sa>`) backed by **SPIRE** short-lived X.509 SVIDs (4-hour TTL, auto-rotated at 2 hours). Envoy sidecars enforce strict mTLS authorization policies—flat IP allowlisting is forbidden.

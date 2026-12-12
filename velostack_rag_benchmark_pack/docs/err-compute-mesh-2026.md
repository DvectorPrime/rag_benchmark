---
doc_id: "err-compute-mesh-2026"
title: "Compute Mesh & Workload Runtime Error Reference (v3.0)"
category: "api_errors"
service: "compute-mesh"
doc_version: "3.0"
effective_date: "2026-08-29"
status: "active"
environment: "production"
audience: "engineering"
---

# Compute Mesh & Workload Runtime Error Reference (v3.0)

## Overview
Error catalog for Kubernetes runtime scheduling, cgroup v2 memory enforcement, and SPIFFE/SPIRE east-west mTLS failures in `compute-mesh`.

## Detailed Error Specifications

### ERR-MESH-7018 — Worker Container OOMKilled (Exit Code 137 on cgroup v2)

- **HTTP Status:** `503`
- **Retryable:** `Yes (rescheduled)`
- **Alert Severity:** `High`
- **Component:** `compute-mesh-kubelet`

**Summary & Root Cause**
A worker pod exceeded its cgroup v2 `memory.max` limit and was terminated by the Linux kernel OOM killer with **exit code 137 (128 + SIGKILL)**. Frequently occurs on Python/JVM workers when RSS spikes during large Parquet or PDF streaming without explicit `GOMEMLIMIT` / `MALLOC_ARENA_MAX=2` bounds.

**Diagnostic Payload Example**
```json
{
  "error": {
    "code": "ERR-MESH-7018",
    "pod": "pdf-renderer-6f9c8-x2k",
    "exit_code": 137,
    "memory_limit_mi": 2048,
    "cgroup_version": 2
  }
}
```

**Investigation Steps**
1. Run `kubectl describe pod <pod>` and confirm `Last State: Terminated / Reason: OOMKilled / Exit Code: 137`.
2. Pull the last 5 minutes of `container_memory_working_set_bytes` and heap profiles from ClickHouse.

**Remediation & Prevention**
Set `MALLOC_ARENA_MAX=2` for glibc/Python containers, stream payloads rather than buffering entire blobs in RAM, and right-size `resources.limits.memory` to 1.4x peak p99 working set.

### ERR-MESH-7026 — mTLS SPIFFE Leaf Certificate Expired

- **HTTP Status:** `503`
- **Retryable:** `Yes (after SPIRE reload)`
- **Alert Severity:** `Critical`
- **Component:** `spire-workload-agent`

**Summary & Root Cause**
East-west service-to-service mTLS connections failed because a workload pod's short-lived X.509 SVID (default 4-hour TTL, rotated at 50% lifetime) failed to renew from the node's SPIRE Agent socket.

**Diagnostic Payload Example**
```json
{
  "error": {
    "code": "ERR-MESH-7026",
    "spiffe_id": "spiffe://prod.velostack.io/ns/billing/sa/ledger",
    "expired_seconds_ago": 412
  }
}
```

**Investigation Steps**
Check SPIRE Agent DaemonSet logs on the host node and verify connectivity to the regional SPIRE Server.

**Remediation & Prevention**
Restart the unhealthy SPIRE Agent pod on the node (`kubectl delete pod -n spire <agent-pod>`) and verify SDS secret push succeeds in Envoy `/certs`.

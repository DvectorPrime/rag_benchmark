---
doc_id: "ops-digest-2025-12"
title: "Monthly Platform Operations & Capacity Digest — December 2025"
category: "ops_digests"
service: "observability-hub"
doc_version: "1.0"
effective_date: "2025-12-28"
status: "deprecated"
environment: "production"
audience: "engineering"
---

# Monthly Platform Operations & Capacity Digest — December 2025

## Reporting Window & Lifecycle
- **Period:** December 2025 (`2025-12`)
- **Document Status:** `deprecated`
- **Peak Regional Gateway Throughput:** `215,000 req/s`
- **Global API Gateway p99 Latency:** `38 ms`

## Operational Highlights & Major Engineering Changes
Decommissioned legacy SSH bastions in favor of Teleport 4-hour JIT leases and hardware FIDO2 MFA; shortened FX locks to 300s after GBP/EUR volatility.

## Service-by-Service Capacity Telemetry

| Service | Peak CPU Utilization | Memory Working Set (p99) | Error Budget Burn (30d) | Notable Maintenance / Tuning |
| :--- | :--- | :--- | :--- | :--- |
| `api-gateway` | 54% | 1.42 GiB / pod | 4.1% | Tuned Envoy L1 token-bucket sync batching and connection keepalives |
| `auth-service` | 48% | 1.18 GiB / pod | 2.3% | Verified Ed25519/JWKS edge cache freshness and rotating session family pruning |
| `billing-engine` | 51% | 2.64 GiB / pod | 1.8% | Audited 6-hour Stripe/Adyen ledger reconciliation loops and idempotency index bloat |
| `webhook-dispatcher` | 57% | 1.35 GiB / pod | 3.4% | Reviewed DLQ replay queue depth and merchant endpoint timeout histograms |
| `data-pipeline` | 63% | 3.80 GiB / pod | 2.9% | Monitored `billing.events.v2` consumer lag across 32 partitions and Iceberg compaction |
| `storage-vault` | 42% | 1.10 GiB / pod | 1.1% | Verified KMS envelope DEK cache hit rate (`> 94%`) and multipart cleanup jobs |
| `compute-mesh` | 59% | 68% node allocatable | 1.5% | Completed rolling EKS AMI kernel security patching honoring 75% PDB floors |
| `observability-hub` | 61% | 72% ClickHouse NVMe | 1.2% | Verified inline PII scrubber throughput and 100% error trace tail-sampling coverage |

## Reliability & Capacity Action Items Carried Forward
1. Maintain minimum 25% compute headroom across `us-east-1`, `eu-central-1`, and `ap-southeast-1` to absorb unannounced Enterprise customer launch surges without triggering KEDA/Karpenter provisioning delays.
2. Continue monitoring ClickHouse part-merge rates during peak UTC billing windows (`08:00–12:00 UTC`) and keep OTel Collector batch sizes aligned at 5s / 16,384 spans.
3. Audit stale staging sandbox accounts exceeding 90 days of inactivity for automated reclamation under `pol-fair-use-abuse-2026`.
4. Confirm all active on-call engineers have validated hardware FIDO2 YubiKeys and current `veloctl` CLI binaries prior to Tuesday shift handoffs.

## Cross-Team Cost & Efficiency Notes
Regional compute cost per million API requests trended downward by 3.2% month-over-month thanks to Iceberg Parquet 256MB compaction and ClickHouse cold S3 tiering. No unplanned cloud capacity quota exceptions were required during December 2025.

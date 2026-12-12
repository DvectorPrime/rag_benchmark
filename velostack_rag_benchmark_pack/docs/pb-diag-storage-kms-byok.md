---
doc_id: "pb-diag-storage-kms-byok"
title: "Diagnostic Playbook: Storage Vault KMS Latency & BYOK Access Denials"
category: "runbooks"
service: "storage-vault"
doc_version: "1.2"
effective_date: "2026-09-20"
status: "active"
environment: "production"
audience: "engineering"
---

# Diagnostic Playbook: Storage Vault KMS Latency & BYOK Access Denials

## Purpose & Target Service
- **Service:** `storage-vault`
- **Telemetry Stack:** Prometheus/Thanos (15s scrape) + ClickHouse (30-day hot NVMe, 100% error trace retention)

Detects Enterprise BYOK CMK IAM revocations within 5 minutes of DEK cache expiry and tracks `SUSPENDED_BYOK` isolation states.

## Primary Prometheus Alert Expression (PromQL)
```promql
sum(rate(vault_kms_errors_total{err_code="ERR-STOR-6015"}[5m])) by (org_id) > 0
```

## ClickHouse Diagnostic Query (Hot 30-Day Tier)
```sql
SELECT org_id, cmk_arn, kms_code, count() AS denials FROM vault_crypto_audit WHERE err_code = 'ERR-STOR-6015' AND timestamp > now() - INTERVAL 15 MINUTE GROUP BY org_id, cmk_arn, kms_code;
```

## Triage Decision Checklist
1. Confirm alert scope: single `org_id` noisy neighbor vs. regional AZ issue vs. global control-plane regression.
2. Check Argo Rollouts deployment history over the last 60 minutes; if a 5% or 25% canary correlates with the error spike, trigger immediate rollback before deep root-cause debugging.
3. Correlate failing `trace_id` values inside ClickHouse (all error spans and >2,000ms latency outliers are guaranteed present by tail-based sampling).
4. Escalate to SEV-1 (15-minute PagerDuty ack SLA) if public API availability impacts >5% of traffic, payment processing halts, or unauthorized PII access is suspected.

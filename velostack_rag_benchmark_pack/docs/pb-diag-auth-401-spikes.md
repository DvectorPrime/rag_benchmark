---
doc_id: "pb-diag-auth-401-spikes"
title: "Diagnostic Playbook: Triaging 401/403 Spikes in ClickHouse & Prometheus"
category: "runbooks"
service: "auth-service"
doc_version: "1.2"
effective_date: "2026-09-20"
status: "active"
environment: "production"
audience: "engineering"
---

# Diagnostic Playbook: Triaging 401/403 Spikes in ClickHouse & Prometheus

## Purpose & Target Service
- **Service:** `auth-service`
- **Telemetry Stack:** Prometheus/Thanos (15s scrape) + ClickHouse (30-day hot NVMe, 100% error trace retention)

Isolates `ERR-AUTH-1019` JWKS cache loops, `ERR-AUTH-1014` refresh reuse storms, `ERR-AUTH-1025` legacy header holdouts, and `ERR-AUTH-1034` SAML IdP clock drift.

## Primary Prometheus Alert Expression (PromQL)
```promql
rate(http_requests_total{service="auth-service",status=~"401|403"}[5m]) / rate(http_requests_total{service="auth-service"}[5m]) > 0.005
```

## ClickHouse Diagnostic Query (Hot 30-Day Tier)
```sql
SELECT err_code, client_sdk_version, count() AS cnt FROM otel_traces WHERE service = 'auth-service' AND timestamp > now() - INTERVAL 15 MINUTE AND status_code IN (401, 403) GROUP BY err_code, client_sdk_version ORDER BY cnt DESC LIMIT 20;
```

## Triage Decision Checklist
1. Confirm alert scope: single `org_id` noisy neighbor vs. regional AZ issue vs. global control-plane regression.
2. Check Argo Rollouts deployment history over the last 60 minutes; if a 5% or 25% canary correlates with the error spike, trigger immediate rollback before deep root-cause debugging.
3. Correlate failing `trace_id` values inside ClickHouse (all error spans and >2,000ms latency outliers are guaranteed present by tail-based sampling).
4. Escalate to SEV-1 (15-minute PagerDuty ack SLA) if public API availability impacts >5% of traffic, payment processing halts, or unauthorized PII access is suspected.

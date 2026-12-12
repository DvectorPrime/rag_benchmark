---
doc_id: "arch-observability-telemetry-stack-2026"
title: "Architecture Design: OpenTelemetry, ClickHouse & Tail-Based Sampling (v2.1)"
category: "architecture"
service: "observability-hub"
doc_version: "2.1"
effective_date: "2026-05-30"
status: "active"
environment: "production"
audience: "engineering"
---

# Architecture Design: OpenTelemetry, ClickHouse & Tail-Based Sampling (v2.1)

## Telemetry Pillars & Storage Retention
1. **Metrics:** Scraped every **15 seconds** by Prometheus and long-term compacted into **Thanos** (13-month retention for year-over-year SLO comparisons).
2. **Logs & Distributed Traces:** Collected via regional **OpenTelemetry Collectors** (with inline PII scrubbing before storage) and indexed into **ClickHouse**:
   - **Hot NVMe Retention:** **30 days** fast analytical queries.
   - **Cold S3 Tier:** **365 days** standard compliance archive (**6 years** for HIPAA BAA tenants).

## Tail-Based Trace Sampling Policy
To control observability storage costs without ever losing incident diagnostics, the OTel Gateway Collector buffers complete trace spans for 15 seconds and applies **tail-based sampling**:
- **100% of error traces** (any span with HTTP 4xx/5xx, gRPC error, or exception event) are retained.
- **100% of high-latency outlier traces** (end-to-end duration `> 2,000ms`) are retained.
- **5% of healthy 2xx traces** (under 2,000ms) are randomly sampled for baseline p50/p95 profiling.

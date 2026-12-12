---
doc_id: "arch-multi-region-active-active-2026"
title: "Architecture Design: Multi-Region Active-Active Topology & Disaster Recovery (v2.0)"
category: "architecture"
service: "compute-mesh"
doc_version: "2.0"
effective_date: "2026-09-05"
status: "active"
environment: "production"
audience: "engineering"
---

# Architecture Design: Multi-Region Active-Active Topology & Disaster Recovery (v2.0)

## Regional Footprint & Routing
- Stateless compute (`api-gateway`, `auth-service`, `webhook-dispatcher`) runs **active-active** across `us-east-1` (Virginia), `eu-central-1` (Frankfurt), and `ap-southeast-1` (Singapore), routed via GeoDNS latency-based health checks.
- Stateful customer data respects strict sovereign pinning (`sec-data-residency-gdpr-2026`): EU customer shards never fail over to US regions; instead, EU DR fails over intra-EU across three isolated Frankfurt AZs with encrypted cross-region warm standby in `eu-west-1` (only activated under declared catastrophic regional loss with DPO authorization).

## Disaster Recovery Objectives (2026)
- **RPO (Recovery Point Objective):** **`<= 5 seconds`** via synchronous intra-region WAL streaming and continuous 5-second WAL archiving to object-locked S3.
- **RTO (Recovery Time Objective):** **`<= 4 minutes`** for full regional control-plane and database failover (verified via quarterly GameDay chaos drills).
- **Intra-AZ Automated Patroni Failover:** `< 30 seconds` when synchronous replica lag is `<= 50MB` (`rb-postgres-failover-2026`).

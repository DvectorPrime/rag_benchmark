---
doc_id: "rb-postgres-failover-2026"
title: "Runbook: Production PostgreSQL Patroni Primary Failover (v2.8)"
category: "runbooks"
service: "data-pipeline"
doc_version: "2.8"
effective_date: "2026-08-03"
status: "active"
environment: "production"
audience: "engineering"
---

# Runbook: Production PostgreSQL Patroni Primary Failover (v2.8)

## Overview
VeloStack runs PostgreSQL 16 clusters managed by Patroni + etcd across three Availability Zones per region, fronted by PgBouncer in transaction-pooling mode. While Patroni automates ungraceful crash failovers in under 30 seconds, planned maintenance switchovers or manual disaster failovers MUST follow this runbook to prevent split-brain writes and WAL data loss.

## Pre-Failover Safety Thresholds
Before initiating any switchover or manual promotion, verify all four gates:
1. **Replication Lag Threshold:** The candidate synchronous standby MUST have WAL replay lag **`<= 50MB`** (and replication delay `< 2 seconds`). Never force-promote a replica with lag `> 50MB` without explicit VP Engineering approval for RPO breach.
2. **Quorum Health:** etcd cluster must show 3/3 healthy voting members (`etcdctl endpoint health`).
3. **Long-Running Transactions:** No active DDL migration or `VACUUM FULL` locking ledger tables (`pg_stat_activity`).
4. **Fencing Verified:** Confirm STONITH / cloud IAM network fence is ready if the old primary is unresponsive (prevents split-brain dual-primary writes).

## Step-by-Step Failover Procedure

### Step 1: Inspect Cluster Topology & Lag
```bash
veloctl failover pg-status --cluster prod-ledger-us-east
```
Identify the `Leader` node and verify the `Sync Standby` shows `Lag in MB <= 50` and `State: streaming`.

### Step 2: Pause PgBouncer Client Pools (Graceful Drain)
To prevent abrupt mid-transaction TCP resets on `billing-engine` workers, pause incoming PgBouncer transaction routing (buffers new client transactions in memory for up to 10 seconds):
```bash
veloctl failover pgbouncer-pause --cluster prod-ledger-us-east --max-wait 10s --confirm-prod-token "$PROD_TOK"
```

### Step 3: Execute Patroni Switchover (or Forced Failover)
For a healthy planned switchover:
```bash
patronictl -c /etc/patroni/patroni.yml switchover prod-ledger-us-east --candidate pg-node-02 --force
```
If the primary host is dead and Patroni did not auto-elect due to etcd network partition, first fence the old primary by revoking its security group egress (`veloctl failover fence-node --node pg-node-01 --confirm-prod-token "$PROD_TOK"`), then run `patronictl failover`.

### Step 4: Resume PgBouncer & Verify Checksums
1. Resume PgBouncer pools immediately once `pg-node-02` reports `Leader` and accepts writes:
   ```bash
   veloctl failover pgbouncer-resume --cluster prod-ledger-us-east --confirm-prod-token "$PROD_TOK"
   ```
2. Run a non-blocking read/write canary and verify ledger sequence monotonicity:
   ```bash
   veloctl ledger verify-head --cluster prod-ledger-us-east
   ```
3. Confirm application p99 query latency returns below `40ms` and `ERR-GW-4029` gateway timeouts stay at `0`.

## Post-Failover Cleanup
Rejoin the former primary (`pg-node-01`) via `pg_rewind` once hardware/network health is confirmed. Document timeline, WAL delta, and total PgBouncer pause duration (target `< 4 seconds`) in `#ops-failovers`.

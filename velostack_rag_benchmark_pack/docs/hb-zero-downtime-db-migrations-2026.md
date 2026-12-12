---
doc_id: "hb-zero-downtime-db-migrations-2026"
title: "Handbook: Zero-Downtime PostgreSQL Schema Migrations (Expand-Contract)"
category: "handbooks"
service: "data-pipeline"
doc_version: "1.0"
effective_date: "2026-06-20"
status: "active"
environment: "production"
audience: "engineering"
---

# Handbook: Zero-Downtime PostgreSQL Schema Migrations (Expand-Contract)

## Core Rule: Never Lock Production Ledger Tables
Executing naive `ALTER TABLE ... ADD COLUMN ... DEFAULT` or `CREATE INDEX` (without `CONCURRENTLY`) acquires `ACCESS EXCLUSIVE` locks that stall `billing-engine` beyond the 15-second gRPC deadline (`ERR-GW-4029`). All migrations MUST follow the **Expand-and-Contract** pattern across three separate deploys:
1. **Phase 1 (Expand):** Add nullable columns or new tables; create indexes using `CREATE INDEX CONCURRENTLY` with `SET lock_timeout = '2s'`. Deploy dual-write application code.
2. **Phase 2 (Backfill):** Run throttled batched backfills (`1,000` rows per transaction with 50ms sleep) watching Patroni synchronous standby WAL lag stays strictly below `25MB` (well under the `50MB` failover gate).
3. **Phase 3 (Contract):** Switch reads to the new column, add `NOT NULL` constraints using `NOT VALID` followed by `VALIDATE CONSTRAINT` (share-update-exclusive lock only), and drop legacy columns only after one full release cycle.

## Forbidden Statements in CI Linter
Our SQL migration linter (`squawk`) blocks PRs containing `VACUUM FULL`, non-concurrent `CREATE INDEX`, `UPDATE`/`DELETE` statements targeting immutable `ledger_entries`, or dropping columns still referenced by active Protobuf contracts.

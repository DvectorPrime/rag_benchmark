---
doc_id: "hb-chaos-gameday-testing-2026"
title: "Handbook: Quarterly Chaos Engineering & Disaster Recovery GameDays"
category: "handbooks"
service: "compute-mesh"
doc_version: "1.0"
effective_date: "2026-08-10"
status: "active"
environment: "production"
audience: "engineering"
---

# Handbook: Quarterly Chaos Engineering & Disaster Recovery GameDays

## Quarterly Resilience Verification
Once per quarter, SRE and Platform teams run scheduled GameDays in staging and controlled production canary windows to validate RPO (`<= 5 seconds`) and RTO (`<= 4 minutes`) guarantees (`arch-multi-region-active-active-2026`):
1. **PostgreSQL Primary Kill Drill:** Terminate the Patroni primary in `staging` and verify automatic standby promotion completes in `< 30 seconds` with zero committed ledger row loss.
2. **JWKS Rotation Chaos:** Rotate staging Ed25519 keys on a 2-hour overlap (`rb-auth-key-rotation-staging-2026`) while asserting SDK v3.1 clients maintain 0% `ERR-AUTH-1019` refresh loops.
3. **Redis Rate-Limiter Partition:** Blackhole L2 Redis traffic in staging to confirm `VELO_RL_FAIL_MODE=open` preserves public API traffic via L1 local buckets while `closed` protects `/v3/oauth/token`.
4. **Flapping Webhook Merchant Simulation:** Trigger 20 consecutive 503 responses to confirm circuit breaker opens cleanly (`ERR-WH-3022`) and DLQ replay throttles at `--rate-limit 50/s`.

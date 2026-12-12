---
doc_id: "guide-sdk-migration-v2-to-v3-2026"
title: "Developer Guide: Migrating from VeloStack SDK v2 to v3 (v3.1)"
category: "postmortems_guides"
service: "api-gateway"
doc_version: "3.1"
effective_date: "2026-09-15"
status: "active"
environment: "production"
audience: "engineering"
---

# Developer Guide: Migrating from VeloStack SDK v2 to v3 (v3.1)

## Breaking Changes Summary
1. **Authentication Header Change:** The legacy `X-Velo-Legacy-Key` header was removed on June 1, 2026 (`ERR-AUTH-1025`). Switch to `Authorization: Bearer vs_live_...` with least-privilege scopes.
2. **Mandatory `Idempotency-Key` on Mutations:** All `POST` and `PATCH` billing endpoints require a UUIDv4 `Idempotency-Key` header (valid 24 hours with SHA-256 body hash check; mismatches trigger `ERR-BILL-2017`).
3. **Cursor Pagination Replaces Offset Pagination:** Offset parameters (`?page=4&offset=200`) are deprecated in v3. Pass `?limit=50&starting_after=obj_...` for consistent O(1) indexed pagination.
4. **Integer Minor Units Only:** Replace floats (`19.99`) with integer minor units (`1999` for USD, `1500` for JPY) via `Money.from_major()`.
5. **Automatic JWKS Cache-Busting:** SDK v3.1 automatically handles `ERR-AUTH-1019` by issuing at most one forced JWKS refresh every 30 seconds.

## Webhook Signature Verification Example (Python / FastAPI)
Always verify against the **raw request body bytes** before parsing JSON to avoid `ERR-WH-3014`:

```python
import hmac, hashlib, time
from fastapi import Request, HTTPException

def verify_velo_webhook(raw_body: bytes, sig_header: str, secret: str) -> None:
    parts = dict(item.split("=", 1) for item in sig_header.split(",") if "=" in item)
    ts = int(parts["t"])
    if abs(time.time() - ts) > 300:
        raise HTTPException(status_code=401, detail="ERR-WH-3014: timestamp drift > 300s")
    signed_payload = f"{ts}.".encode() + raw_body
    expected = hmac.new(secret.encode(), signed_payload, hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expected, parts["v1"]):
        raise HTTPException(status_code=401, detail="ERR-WH-3014: invalid signature")
```

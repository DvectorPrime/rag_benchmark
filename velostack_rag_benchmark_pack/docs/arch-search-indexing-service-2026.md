---
doc_id: "arch-search-indexing-service-2026"
title: "Architecture Design: Internal Merchant & Invoice Search Index (v1.6)"
category: "architecture"
service: "data-pipeline"
doc_version: "1.6"
effective_date: "2026-04-22"
status: "active"
environment: "production"
audience: "engineering"
---

# Architecture Design: Internal Merchant & Invoice Search Index (v1.6)

## Overview
Customer dashboard search (finding invoices by `ORD-*` ID, customer email, or line-item description) runs on a regional **OpenSearch 2.15** cluster fed asynchronously from Debezium CDC streams with `< 2 seconds` indexing lag.
- Uses custom keyword analyzers for exact order/invoice IDs combined with English edge-ngram analyzers for partial email matching.
- Strict tenant isolation is enforced via mandatory query-time `term` filter injection (`org_id == jwt.org_id`) inside the search proxy—never trusting client-supplied filter payloads.

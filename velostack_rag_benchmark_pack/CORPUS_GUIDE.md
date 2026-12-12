# VeloStack Engineering RAG Benchmark Corpus (200 Docs / 50 Queries)

## Corpus Summary
- **Total Documents:** `200` Markdown files (`docs/*.md`)
- **Total Size:** `59,590` words (~`456.6` KB of pure Markdown)
- **Estimated Chunk Volume:** ~750–950 child chunks (at 80–100 words/chunk) or ~300–400 parent chunks
- **Active vs. Deprecated:** `174` active docs | `26` deprecated 2024/2025 trap docs
- **Environments:** `194` production docs | `6` staging/sandbox distractor docs
- **Golden Evaluation Set:** `50` queries (`data/golden_queries_50.json`) across 7 RAG failure modes

## YAML Frontmatter Metadata Schema
Every file in `docs/*.md` begins with standard YAML frontmatter for testing **Metadata Pre-Filtering**:

```yaml
---
doc_id: "err-auth-gateway-2026"
title: "Authentication Gateway Error Reference & Remediation Guide (v3.2)"
category: "api_errors"          # api_errors, runbooks, security_policies, billing_sla, architecture, postmortems_guides, service_specs, incident_archive, handbooks, ops_digests, sdk_guides, compliance_qa
service: "auth-service"         # auth-service, billing-engine, webhook-dispatcher, api-gateway, data-pipeline, storage-vault, compute-mesh, observability-hub
doc_version: "3.2"
effective_date: "2026-08-15"
status: "active"                # active | deprecated
environment: "production"       # production | staging
audience: "engineering"
---
```

## Golden Query Breakdown (`data/golden_queries_50.json`)
| `query_type` | Count | Primary RAG Capability Tested |
| :--- | :---: | :--- |
| `exact_keyword` | 9 | BM25 lexical search (error codes, CLI flags, env vars, cryptographic params) |
| `temporal_metadata` | 8 | Metadata pre-filtering (`status="active"`, `environment="production"`) vs 2024/2025 traps |
| `vague_hyde` | 7 | Semantic retrieval & HyDE / query rewriting on colloquial symptom questions |
| `parent_child_procedure` | 7 | Parent-Child chunking on multi-step procedures & sequential schedules |
| `rerank_distractor` | 7 | Cross-Encoder precision reranking across semantically overlapping docs |
| `multi_doc_synthesis` | 6 | Context window budgeting, deduplication & multi-doc synthesis |
| `unanswerable_abstention` | 6 | Grounded abstention & hallucination refusal (zero answers in corpus) |

## Suggested Benchmark Metrics to Track (V1 -> V4)
1. **`Recall@5` (Doc-Level):** % of answerable queries where at least one (or all) `expected_doc_ids` appear in top-5 retrieved chunks.
2. **`MRR@5` (Mean Reciprocal Rank):** How high the first relevant doc ranks (shows Cross-Encoder reranking value).
3. **`Trap Leak Rate`:** % of queries where any doc from `trap_doc_ids` (deprecated 2024/2025 or wrong-tier distractor) leaks into the final LLM context!
4. **`Key-Fact Recall / Faithfulness`:** % of `expected_key_facts` accurately present in the generated answer.
5. **`Abstention Accuracy` (on Q-045–Q-050):** % of unanswerable queries where the LLM correctly refuses rather than hallucinating.
6. **`Latency Breakdown & Prompt Tokens`:** Retrieval ms + Rerank ms + LLM Generation ms + total prompt tokens per query.

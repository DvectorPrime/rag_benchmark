# VeloStack Engineering RAG Benchmark (`v1` → `v4`)

An end-to-end, reproducible **Retrieval-Augmented Generation (RAG) & Context Engineering** benchmark comparing four progressive retrieval architectures across a **200-document** synthetic engineering knowledge base and a **50-query** adversarial evaluation suite.

Built as a hands-on engineering project to practice and quantitatively measure **RAG**, **Advanced RAG (Hybrid Search, Metadata Pre-Filtering, Cross-Encoder Reranking, HyDE)**, and **Context Engineering (Grounded Abstention & LLM-as-a-Judge Evaluation)**.

---

## Why I Built This

Most RAG demos stop at *"embed documents → top-$k$ cosine search → pass to LLM."* In production engineering environments, naive vector search breaks on exact error codes (`ERR-GW-4021`), leaks deprecated 2024/2025 policies, and hallucinates when documentation is missing.

Instead of blindly stacking every advanced RAG technique, I built **four isolated, runnable pipeline versions (`ragv1`–`ragv4`)**, an automated **LLM-as-a-Judge evaluation harness**, a **local ChromaDB Inspector web UI**, and a **Jupyter analysis notebook** to measure which upgrades actually justify their latency and token cost.

---

## Architecture Progression (`v1` → `v4`)

All four versions index the same **200 Markdown documents** (396 overlapping 200-word chunks with YAML frontmatter metadata) in **ChromaDB** and generate cited answers using **Groq (`openai/gpt-oss-120b`)**.

| Version | Pipeline Stack | Context Size | What It Tests |
| :--- | :--- | :---: | :--- |
| **`ragv1`** | Dense ChromaDB vector search (no metadata filters) | `top_k=6` | Naive RAG baseline & failure modes |
| **`ragv2`** | Metadata Pre-Filtering (`status="active"`, `environment="production"`) + **Hybrid Search (Dense + Okapi BM25)** fused via **RRF (`k=60`)** | `top_k=6` | Exact technical identifier recall & eliminating deprecated/staging traps |
| **`ragv3`** | `ragv2` Stage-1 (`top 30`) → **Local ONNX Cross-Encoder** (`Xenova/ms-marco-MiniLM-L-6-v2`) with per-doc diversity cap (`max 2 chunks/doc`) | `top_k=5` | High-precision reranking & token reduction vs. CPU latency |
| **`ragv4`** | `ragv2` + **HyDE** (Hypothetical Document Embeddings) fused via **3-way RRF** (Dense Query + Dense HyDE + BM25 Query) | `top_k=6` | Bridging vocabulary gaps on vague/colloquial queries vs. extra LLM cost |

---

## Benchmark Results (50 Adversarial Queries)

Evaluated across 7 query categories (`exact_keyword`, `temporal_metadata`, `vague_hyde`, `parent_child_procedure`, `rerank_distractor`, `multi_doc_synthesis`, and `unanswerable_abstention`).

> **Production-Only Costing:** Judge/evaluation latency and judge tokens are strictly excluded from the latency and token columns below so the numbers reflect **real production inference cost**.
>
> **Methodological Note (`v3` `top_k=5` Confounder):** `v1`, `v2`, and `v4` all passed `top_k=6` chunks to the generator LLM, whereas `v3` reduced the final context to `top_k=5` during the Cross-Encoder experiment. Because `v3` received one fewer chunk per query, its lower token count (**2,403** vs. **2,775** in `v2`) and part of its drop in **Key Fact Recall** (**80.95%** vs. **84.35%** in `v2`) are confounded by the smaller context window rather than purely the Cross-Encoder's ranking quality. Hold `top_k=6` constant if you want a strict apples-to-apples reranker ablation.

| Version | Recall@5 ↑ | Hit@5 ↑ | MRR@5 ↑ | Key Fact Recall ↑ | Faithfulness (Macro) ↑ | Trap Leak Rate ↓ | Abstention Accuracy ↑ | Mean Prod Latency | Mean Prod Tokens / Query |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **v1: Dense Baseline** | 71.97% | 86.36% | 69.58% | 72.11% | 95.83% | 46.0% | 100.0% | 3,105 ms | 2,624 |
| **v2: Hybrid + Pre-Filter** | 89.39% | 95.45% | 87.58% | **84.35%** | 97.67% | 30.0% | 100.0% | **2,845 ms** | 2,775 |
| **v3: + Cross-Encoder** | 90.53% | **97.73%** | **88.14%** | 80.95% | **98.37%** | 30.0% | 100.0% | 7,378 ms | **2,403** |
| **v4: + HyDE** | **91.67%** | **97.73%** | 83.14% | 82.31% | 98.09% | **26.0%** | 100.0% | 6,273 ms | 3,279 |

### Key Takeaways & Engineering Verdict

1. **`v2` (Metadata Pre-Filtering + Hybrid BM25/Dense RRF) is the clear production winner.** It delivered the largest leap across every metric—**+17.42% Recall@5**, **+18.00% MRR@5**, **+12.24% Key Fact Recall**, and a **-16% drop in Trap Leak Rate**—while actually running *faster* than the `v1` baseline (`2,845 ms` vs. `3,105 ms`) because pre-filtering shrank the search space.
2. **Cross-Encoder Reranking (`v3`) nudged ranking precision (`MRR@5`: `88.14%`), but came with a steep CPU latency cost and a `top_k=5` confounder.** Local CPU ONNX reranking added **\~4.0s/query** (`7,378 ms` total), and changing `top_k` from `6` to `5` introduced an experimental inconsistency: it mechanically reduced prompt tokens (`2,403` vs. `2,775` in `v2`), while cutting out a 6th chunk that likely contributed to `Key Fact Recall` dropping to `80.95%`. Even accounting for that, a 4-second CPU rerank latency isn't justified here over `v2`.
3. **HyDE (`v4`) maximizes document recall but has diminishing returns on exact-keyword queries.** `v4` hit the highest **Recall@5 (91.67%)** and lowest **Trap Leak Rate (26.0%)**, but added an extra LLM call (**+18% tokens** over `v2`, `p95` latency jumping to `20.1s`) and slightly lowered `MRR@5` (`83.14%`) when hypothetical passages diluted exact technical terms.
4. **100% Grounded Abstention across all 4 versions.** Strict system-prompt grounding prevented hallucinations on all 6 unanswerable trap questions (`Q-045`–`Q-050`), returning `"Not found in provided documentation."` every time.

---

## Repository Structure

```text
rag_benchmark/
├── chroma_inspector.py                   # Local web UI to browse & search ChromaDB chunks/metadata
├── requirements.txt                      # Python dependencies
├── requirements-dev.txt                  # Python development dependencies
├── analysis/
│   └── rag_benchmark_analysis.ipynb      # Comparative charts (quality, latency, tokens, tradeoffs)
├── ragv1/                                # Dense baseline (ChromaDB)
│   ├── embeddings.py                     # Markdown frontmatter parser, chunker & Chroma ingestion
│   ├── inference.py                      # Retriever + RollingGroqClient (key rotation & pacing)
│   ├── evaluate.py                       # Auto-resumable LLM-as-a-Judge harness
│   └── metrics/                          # Per-query & aggregate summary CSVs
├── ragv2/                                # Metadata Pre-Filter + Hybrid BM25/Dense RRF
├── ragv3/                                # v2 + Local ONNX Cross-Encoder Reranker
├── ragv4/                                # v2 + HyDE 3-Way RRF
└── velostack_rag_benchmark_pack/
    ├── CORPUS_GUIDE.md                   # Corpus metadata schema & evaluation guide
    ├── data/
    │   ├── corpus_manifest.json          # Index of all 200 documents
    │   └── golden_queries_50.json        # 50-query evaluation set with expected facts & traps
    └── docs/                             # 200 Markdown engineering docs (2024–2026)
```

---

## How to Run This Locally

### 1. Clone & Set Up Environment

```bash
git clone <your-repo-url>
cd rag_benchmark

python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS / Linux:
source .venv/bin/activate

pip install -r requirements.txt
```

### 2. Configure Your Groq API Key(s)

Create a `.env` file in the project root. The `RollingGroqClient` supports either a single key or a comma-separated pool for automatic round-robin pacing and `429` failover:

```env
GROQ_API_KEY=your_groq_api_key_here
# Optional: rotate across multiple keys
# GROQ_API_KEYS=key_1,key_2,key_3
```

### 3. Build the Vector Index (ChromaDB)

Run `embeddings.py` for whichever version(s) you want to test (each version maintains its own isolated `chroma_db/` directory):

```bash
python ragv1/embeddings.py
python ragv2/embeddings.py
python ragv3/embeddings.py
python ragv4/embeddings.py
```

### 4. Run Inference or the Full 50-Query Benchmark

Each version supports both terminal inference and the full evaluation harness (which logs per-query and aggregate CSVs to `ragv*/metrics/` and automatically resumes interrupted runs):

```bash
# Run the 50-query benchmark for v2 (Hybrid + Pre-Filter)
python ragv2/evaluate.py

# Optional flags:
python ragv2/evaluate.py --fresh            # Start a new run instead of auto-resuming
python ragv2/evaluate.py --resume <run_id>  # Resume a specific run
```

### 5. Inspect Your Vector Store & Analyze Results

* **Explore Chunks in the Browser:** Launch the built-in ChromaDB Inspector UI to search keywords and verify frontmatter metadata across all 396 chunks:

  ```bash
  python chroma_inspector.py --chroma-dir ragv2/chroma_db
  ```
* **View Benchmark Charts:** Open `analysis/rag_benchmark_analysis.ipynb` in Jupyter or VS Code to reproduce all quality, latency, and token tradeoff plots from the CSVs in `ragv*/metrics/`.

---

## What I Practiced & Learned

* **Domain-Aware Tokenization for BM25:** Standard word splitters break engineering identifiers. Writing a custom regex tokenizer (`COMPOUND_TOKEN_RE`) that preserves compound tokens like `ERR-GW-4021` and `VELO_RL_FAIL_MODE` alongside sub-words made Hybrid RRF dramatically stronger.
* **Resilient Evaluation Engineering:** Building an auto-resumable evaluation loop with strict Pydantic `json_schema` validation, retry fallbacks on `json_validate_failed`, and separated production vs. judge telemetry made running 200+ LLM evaluations reliable and analyzable.
* **Tooling for Debugging RAG:** Building `chroma_inspector.py` made it easy to verify whether a wrong answer was a *chunking/ingestion* bug, a *retrieval* miss, or a *generation* error.
* **Controlled Variables & Experimental Discipline (Lesson Learned):** In `ragv3`, I mistakenly changed `TOP_K` from `6` to `5` at the same time I introduced Cross-Encoder reranking. Because two variables changed at once, it skewed `v3`'s token savings and `Key Fact Recall` compared to `v1`, `v2`, and `v4`. Keeping the codebase as-is preserves an honest record of the run, and in future benchmarks I will strictly isolate one architectural change per experiment while locking shared hyperparameters (`top_k`, chunk size, prompt) across versions.
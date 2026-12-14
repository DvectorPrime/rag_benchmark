"""Run the golden-query RAG v4 benchmark (Pre-Filter + HyDE + Hybrid Dense/BM25 RRF)."""

import argparse
import csv
import json
import math
import statistics
import time
from datetime import datetime
from pathlib import Path
from typing import Any

import chromadb
from openai import BadRequestError
from pydantic import BaseModel, ConfigDict, ValidationError

from inference import (
    CHROMA_DIR,
    COLLECTION_NAME,
    GROQ_BASE_URL,
    HYDE_MODEL,
    HyDEHybridRetriever,
    LLM_CALL_DELAY_SECONDS,
    MODEL,
    RollingGroqClient,
    SYSTEM_PROMPT,
    TOP_K,
    extract_token_usage,
    generate_hyde_document,
    load_groq_api_keys,
    load_queries,
    make_user_message,
)


METRICS_DIR = Path(__file__).resolve().parent / "metrics"
JUDGE_MODEL = MODEL
RETRIEVAL_METRIC_K = 5
ABSTENTION_RESPONSE = "not found in provided documentation"
MAX_JUDGE_RETRIES = 4

QUERY_RESULT_FIELDS = [
    "run_id",
    "query_id",
    "query",
    "query_type",
    "answerable",
    "generation_model",
    "judge_model",
    "hyde_model",
    "top_k",
    "metadata_filter",
    "hyde_document",
    "expected_doc_ids",
    "retrieved_doc_ids_top5_chunks",
    "retrieved_doc_ids_top6_chunks",
    "recall_at_5",
    "hit_at_5",
    "mrr_at_5",
    "trap_doc_ids",
    "trap_doc_ids_in_context",
    "trap_leak",
    "expected_key_facts",
    "covered_key_facts",
    "key_fact_recall",
    "fact_judgments_json",
    "answer",
    "factual_claims_json",
    "supported_claim_count",
    "factual_claim_count",
    "faithfulness",
    "abstention_correct",
    "hyde_latency_ms",
    "retrieval_latency_ms",
    "generation_latency_ms",
    "evaluation_latency_ms",
    "inference_latency_ms",
    "evaluation_work_latency_ms",
    "rate_limit_wait_ms",
    "hyde_prompt_tokens",
    "hyde_completion_tokens",
    "hyde_total_tokens",
    "generation_prompt_tokens",
    "generation_completion_tokens",
    "generation_total_tokens",
    "evaluation_prompt_tokens",
    "evaluation_completion_tokens",
    "evaluation_total_tokens",
    "total_prompt_tokens",
    "total_completion_tokens",
    "total_tokens",
]

SUMMARY_FIELDS = ["run_id", "metric", "value", "numerator", "denominator", "unit", "notes"]

JUDGE_SYSTEM_PROMPT = """You are an impartial evaluator for a retrieval-augmented
engineering chatbot. Evaluate only the supplied answer, expected key facts, and
retrieved documentation chunks. Do not use outside knowledge.

For each expected key fact, decide whether the answer conveys the same meaning.
Paraphrases and synonyms count; exact wording is not required. Identifiers, names,
dates, quantities, units, and thresholds must remain accurate.

Extract the answer's factual claims and mark each supported only when the supplied
chunks directly support every material part of that claim. A true claim that is not
supported by these chunks is unsupported. Statements saying that the supplied
documentation does not contain or specify certain information are abstentions, NOT
factual claims—never include abstention statements in the claims array. If the answer
is only an abstention and makes no factual claims, return an empty claims array.
Evidence must be a short, single-line verbatim quote from a supplied chunk (replace
any line breaks with a single space), or an empty string when there is no support.

Return ONLY one valid JSON object matching this exact shape (no markdown fences,
no extra keys, no raw newlines inside string values, and properly escape any double
quotes inside string values as \\"):
{"facts":[{"covered":true,"evidence":"short single-line quote or empty string"}],
 "claims":[{"claim":"atomic factual claim","supported":true,
 "evidence":"short single-line quote or empty string"}]}
Include exactly one facts entry per expected key fact, in the same order. Return
empty arrays when there are no expected facts or factual claims."""


class FactJudgment(BaseModel):
    model_config = ConfigDict(extra="forbid")

    covered: bool
    evidence: str


class ClaimJudgment(BaseModel):
    model_config = ConfigDict(extra="forbid")

    claim: str
    supported: bool
    evidence: str


class EvaluationJudgment(BaseModel):
    model_config = ConfigDict(extra="forbid")

    facts: list[FactJudgment]
    claims: list[ClaimJudgment]


def call_chat_completion(
    client: RollingGroqClient,
    model: str,
    messages: list[dict[str, str]],
    response_mode: str | None = None,
) -> tuple[str, float, float, tuple[int, int, int]]:
    """Call Groq and return response text, API latency, pacing wait, and token usage."""
    kwargs: dict[str, Any] = {"model": model, "messages": messages}
    if response_mode == "json_schema":
        kwargs["response_format"] = {
            "type": "json_schema",
            "json_schema": {
                "name": "evaluation_judgment",
                "strict": True,
                "schema": EvaluationJudgment.model_json_schema(),
            },
        }
    elif response_mode == "json_object":
        kwargs["response_format"] = {"type": "json_object"}

    response, elapsed_ms, wait_ms = client.chat_completion(**kwargs)

    if not response.choices or response.choices[0].message.content is None:
        raise RuntimeError(f"The model {model!r} returned no message content.")

    return (
        response.choices[0].message.content,
        elapsed_ms,
        wait_ms,
        extract_token_usage(response),
    )


def is_json_generation_error(exc: BadRequestError) -> bool:
    """Return True when Groq rejects malformed JSON output with json_validate_failed."""
    body = getattr(exc, "body", None)
    if isinstance(body, dict):
        error = body.get("error")
        if isinstance(error, dict) and error.get("code") == "json_validate_failed":
            return True
    message = str(exc)
    return "json_validate_failed" in message or "Failed to generate JSON" in message


def normalized_abstention(answer: str) -> bool:
    """Match the chatbot's required abstention phrase, ignoring case and final punctuation."""
    normalized = " ".join(answer.split()).strip().strip("\"'").casefold()
    return normalized.rstrip(".") == ABSTENTION_RESPONSE


def validate_judgment(
    content: str, expected_fact_count: int
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Parse and validate structured evaluator output."""
    judgment = EvaluationJudgment.model_validate_json(content)
    if len(judgment.facts) != expected_fact_count:
        raise ValueError(
            "The evaluator must return exactly one fact judgment per expected key fact."
        )

    filtered_claims = [
        claim.model_dump()
        for claim in judgment.claims
        if not normalized_abstention(claim.claim)
    ]
    return (
        [fact.model_dump() for fact in judgment.facts],
        filtered_claims,
    )


def evaluate_answer_with_retries(
    client: RollingGroqClient,
    model: str,
    judge_payload: dict[str, Any],
    expected_fact_count: int,
    query_id: str,
    max_retries: int = MAX_JUDGE_RETRIES,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], float, float, tuple[int, int, int]]:
    """Call the judge model and retry on malformed JSON or schema/count validation errors."""
    base_user_content = json.dumps(judge_payload, ensure_ascii=False)
    total_latency_ms = 0.0
    total_wait_ms = 0.0
    total_prompt_tokens = 0
    total_completion_tokens = 0
    total_tokens = 0
    last_error: Exception | None = None

    for attempt in range(1, max_retries + 1):
        messages = [
            {"role": "system", "content": JUDGE_SYSTEM_PROMPT},
            {"role": "user", "content": base_user_content},
        ]
        if attempt > 1:
            messages.append(
                {
                    "role": "user",
                    "content": (
                        "Your previous response was not valid JSON or did not match the schema. "
                        "Return ONLY valid single-line JSON with properly escaped quotes, no raw "
                        f"newlines inside strings, and exactly {expected_fact_count} item(s) in "
                        '"facts".'
                    ),
                }
            )

        response_mode = "json_schema" if attempt < max_retries else "json_object"
        try:
            content, latency_ms, wait_ms, tokens = call_chat_completion(
                client,
                model,
                messages,
                response_mode=response_mode,
            )
            total_latency_ms += latency_ms
            total_wait_ms += wait_ms
            total_prompt_tokens += tokens[0]
            total_completion_tokens += tokens[1]
            total_tokens += tokens[2]

            fact_judgments, factual_claims = validate_judgment(
                content, expected_fact_count
            )
            return (
                fact_judgments,
                factual_claims,
                total_latency_ms,
                total_wait_ms,
                (total_prompt_tokens, total_completion_tokens, total_tokens),
            )
        except BadRequestError as exc:
            if not is_json_generation_error(exc):
                raise
            last_error = exc
            print(
                f"Judge JSON generation failed for {query_id} "
                f"(attempt {attempt}/{max_retries}, mode={response_mode}); retrying...",
                flush=True,
            )
        except (ValueError, ValidationError, RuntimeError) as exc:
            last_error = exc
            print(
                f"Judge output validation failed for {query_id} "
                f"(attempt {attempt}/{max_retries}, mode={response_mode}): {exc}; retrying...",
                flush=True,
            )

    assert last_error is not None
    raise last_error


def ranked_doc_ids(
    chunks: list[tuple[str, dict[str, Any]]], limit: int
) -> list[str]:
    return [
        str(metadata.get("doc_id", ""))
        for _, metadata in chunks[:limit]
    ]


def evaluate_retrieval(
    chunks: list[tuple[str, dict[str, Any]]],
    expected_doc_ids: list[str],
    trap_doc_ids: list[str],
) -> dict[str, Any]:
    """Calculate doc-level relevance using the first five retrieved chunks."""
    top_five = ranked_doc_ids(chunks, RETRIEVAL_METRIC_K)
    top_six = ranked_doc_ids(chunks, TOP_K)
    expected = set(expected_doc_ids)
    traps = set(trap_doc_ids)

    if expected:
        found = expected.intersection(top_five)
        relevant_ranks = [
            rank for rank, doc_id in enumerate(top_five, start=1) if doc_id in expected
        ]
        recall = len(found) / len(expected)
        hit = bool(found)
        mrr = 1 / relevant_ranks[0] if relevant_ranks else 0.0
    else:
        recall = ""
        hit = ""
        mrr = ""

    leaked = sorted(traps.intersection(top_six))
    return {
        "top_five": top_five,
        "top_six": top_six,
        "recall_at_5": recall,
        "hit_at_5": hit,
        "mrr_at_5": mrr,
        "trap_doc_ids_in_context": leaked,
        "trap_leak": bool(leaked),
    }


def json_cell(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False)


def percentile_95(values: list[float]) -> float:
    ordered = sorted(values)
    return ordered[max(0, math.ceil(0.95 * len(ordered)) - 1)]


def build_summary(rows: list[dict[str, Any]], run_id: str) -> list[dict[str, Any]]:
    """Aggregate per-query data into analysis-friendly metric rows."""
    summary = []

    def add(
        metric: str,
        value: Any,
        numerator: Any = "",
        denominator: Any = "",
        unit: str = "ratio",
        notes: str = "",
    ) -> None:
        summary.append(
            {
                "run_id": run_id,
                "metric": metric,
                "value": value,
                "numerator": numerator,
                "denominator": denominator,
                "unit": unit,
                "notes": notes,
            }
        )

    add("query_count", len(rows), len(rows), len(rows), unit="queries")
    add(
        "answerable_query_count",
        sum(row["answerable"] for row in rows),
        sum(row["answerable"] for row in rows),
        len(rows),
        unit="queries",
    )
    add(
        "unanswerable_query_count",
        sum(not row["answerable"] for row in rows),
        sum(not row["answerable"] for row in rows),
        len(rows),
        unit="queries",
    )

    answerable_rows = [row for row in rows if row["answerable"]]
    recall_rows = [row for row in answerable_rows if row["recall_at_5"] != ""]
    recall_values = [row["recall_at_5"] for row in recall_rows]
    add(
        "recall_at_5",
        statistics.mean(recall_values) if recall_values else "",
        sum(recall_values),
        len(recall_values),
        notes="Macro-average of expected document recall per answerable query; top five chunks.",
    )

    hit_values = [row["hit_at_5"] for row in recall_rows]
    add(
        "hit_at_5",
        sum(hit_values) / len(hit_values) if hit_values else "",
        sum(hit_values),
        len(hit_values),
        notes="Share of answerable queries with at least one expected document in top five chunks.",
    )
    mrr_values = [row["mrr_at_5"] for row in answerable_rows if row["mrr_at_5"] != ""]
    add(
        "mrr_at_5",
        statistics.mean(mrr_values) if mrr_values else "",
        sum(mrr_values),
        len(mrr_values),
        notes="Mean reciprocal rank of the first expected document in top five chunks.",
    )

    trap_count = sum(bool(row["trap_leak"]) for row in rows)
    add(
        "trap_leak_rate",
        trap_count / len(rows) if rows else "",
        trap_count,
        len(rows),
        notes="Share of queries with any trap document in the top-six context sent to the LLM.",
    )

    covered_fact_count = sum(
        len(json.loads(row["covered_key_facts"])) for row in rows
    )
    expected_fact_count = sum(len(json.loads(row["expected_key_facts"])) for row in rows)
    add(
        "key_fact_recall",
        covered_fact_count / expected_fact_count if expected_fact_count else "",
        covered_fact_count,
        expected_fact_count,
        notes="Semantic fact coverage judged against expected_key_facts; paraphrases count.",
    )

    supported_claim_count = sum(row["supported_claim_count"] for row in rows)
    factual_claim_count = sum(row["factual_claim_count"] for row in rows)
    add(
        "faithfulness",
        supported_claim_count / factual_claim_count if factual_claim_count else "",
        supported_claim_count,
        factual_claim_count,
        notes=(
            "Micro-average of factual claims supported by retrieved chunks; "
            "pure abstentions make zero factual claims."
        ),
    )

    per_query_faithfulness = [
        float(row["faithfulness"]) for row in rows if row["faithfulness"] != ""
    ]
    add(
        "faithfulness_macro",
        statistics.mean(per_query_faithfulness) if per_query_faithfulness else "",
        sum(per_query_faithfulness),
        len(per_query_faithfulness),
        notes=(
            "Macro-average of per-query faithfulness; pure abstentions score 1.0 "
            "(zero unsupported claims)."
        ),
    )

    unanswerable_rows = [row for row in rows if not row["answerable"]]
    correct_abstentions = sum(bool(row["abstention_correct"]) for row in unanswerable_rows)
    add(
        "abstention_accuracy",
        correct_abstentions / len(unanswerable_rows) if unanswerable_rows else "",
        correct_abstentions,
        len(unanswerable_rows),
        notes="Exact required abstention phrase on unanswerable queries only.",
    )

    for field in (
        "hyde_latency_ms",
        "retrieval_latency_ms",
        "generation_latency_ms",
        "inference_latency_ms",
        "evaluation_latency_ms",
        "evaluation_work_latency_ms",
        "rate_limit_wait_ms",
    ):
        values = [float(row[field]) for row in rows]
        for statistic_name, metric_value in (
            ("mean", statistics.mean(values)),
            ("median", statistics.median(values)),
            ("p95", percentile_95(values)),
        ):
            add(
                f"{field}_{statistic_name}",
                metric_value,
                unit="milliseconds",
                notes="API/work latency excludes the deliberate rate-limit wait."
                if field != "rate_limit_wait_ms"
                else "Time deliberately slept to maintain the configured API call interval.",
            )

    for token_field in (
        "hyde_total_tokens",
        "generation_total_tokens",
        "evaluation_total_tokens",
        "total_prompt_tokens",
        "total_completion_tokens",
        "total_tokens",
    ):
        token_values = [int(row[token_field]) for row in rows]
        add(
            f"{token_field}_sum",
            sum(token_values),
            unit="tokens",
            notes="Total tokens consumed across all evaluation loops.",
        )

    per_loop_tokens = [int(row["total_tokens"]) for row in rows]
    for statistic_name, metric_value in (
        ("mean", statistics.mean(per_loop_tokens)),
        ("median", statistics.median(per_loop_tokens)),
        ("p95", percentile_95([float(value) for value in per_loop_tokens])),
    ):
        add(
            f"total_tokens_{statistic_name}",
            metric_value,
            unit="tokens",
            notes="Per-evaluation-loop total tokens (HyDE + generation + judge).",
        )

    return summary


def parse_csv_bool(value: str) -> bool | str:
    if value == "":
        return ""
    lowered = value.strip().casefold()
    if lowered == "true":
        return True
    if lowered == "false":
        return False
    raise ValueError(f"Unexpected boolean CSV value: {value!r}")


def parse_csv_float(value: str) -> float | str:
    return "" if value == "" else float(value)


def parse_csv_int(value: str) -> int:
    return 0 if value == "" else int(value)


def load_existing_rows(csv_path: Path) -> list[dict[str, Any]]:
    """Load and deserialize previously written evaluation rows for resuming a run."""
    with csv_path.open("r", newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)
        if reader.fieldnames != QUERY_RESULT_FIELDS:
            raise ValueError(
                f"Cannot resume from {csv_path}: CSV header does not match QUERY_RESULT_FIELDS."
            )
        rows: list[dict[str, Any]] = []
        for raw in reader:
            row: dict[str, Any] = dict(raw)
            row["answerable"] = parse_csv_bool(raw["answerable"])
            row["top_k"] = parse_csv_int(raw["top_k"])
            row["recall_at_5"] = parse_csv_float(raw["recall_at_5"])
            row["hit_at_5"] = parse_csv_bool(raw["hit_at_5"])
            row["mrr_at_5"] = parse_csv_float(raw["mrr_at_5"])
            row["trap_leak"] = parse_csv_bool(raw["trap_leak"])
            row["key_fact_recall"] = parse_csv_float(raw["key_fact_recall"])
            row["supported_claim_count"] = parse_csv_int(raw["supported_claim_count"])
            row["factual_claim_count"] = parse_csv_int(raw["factual_claim_count"])
            row["faithfulness"] = parse_csv_float(raw["faithfulness"])
            row["abstention_correct"] = parse_csv_bool(raw["abstention_correct"])
            for latency_field in (
                "hyde_latency_ms",
                "retrieval_latency_ms",
                "generation_latency_ms",
                "evaluation_latency_ms",
                "inference_latency_ms",
                "evaluation_work_latency_ms",
                "rate_limit_wait_ms",
            ):
                row[latency_field] = float(raw[latency_field])
            for token_field in (
                "hyde_prompt_tokens",
                "hyde_completion_tokens",
                "hyde_total_tokens",
                "generation_prompt_tokens",
                "generation_completion_tokens",
                "generation_total_tokens",
                "evaluation_prompt_tokens",
                "evaluation_completion_tokens",
                "evaluation_total_tokens",
                "total_prompt_tokens",
                "total_completion_tokens",
                "total_tokens",
            ):
                row[token_field] = parse_csv_int(raw[token_field])
            rows.append(row)
        return rows


def extract_run_id_from_csv_path(csv_path: Path) -> str:
    prefix = "evaluation_queries_"
    if csv_path.stem.startswith(prefix):
        return csv_path.stem[len(prefix) :]
    raise ValueError(f"Expected filename starting with {prefix!r}, got {csv_path.name!r}.")


def find_resumable_query_csv(expected_query_count: int) -> Path | None:
    """Find the most recent incomplete query CSV whose summary has not been generated yet."""
    if not METRICS_DIR.exists():
        return None

    candidates = sorted(
        METRICS_DIR.glob("evaluation_queries_*.csv"),
        key=lambda path: path.stat().st_mtime,
        reverse=True,
    )
    for candidate in candidates:
        run_id = extract_run_id_from_csv_path(candidate)
        summary_path = METRICS_DIR / f"evaluation_summary_{run_id}.csv"
        if summary_path.exists():
            continue
        try:
            existing_rows = load_existing_rows(candidate)
        except (ValueError, KeyError):
            continue
        if 0 < len(existing_rows) < expected_query_count:
            return candidate
    return None


def resolve_resume_csv(resume_arg: str) -> Path:
    """Resolve a --resume argument given as a file path or a run_id."""
    candidate = Path(resume_arg)
    if candidate.exists():
        return candidate
    by_run_id = METRICS_DIR / f"evaluation_queries_{resume_arg}.csv"
    if by_run_id.exists():
        return by_run_id
    raise FileNotFoundError(f"Could not find query CSV to resume from: {resume_arg!r}")


def run_evaluation(
    resume_csv: Path | None = None,
    fresh: bool = False,
) -> tuple[Path, Path]:
    api_keys = load_groq_api_keys()
    queries = load_queries()
    if not queries:
        raise ValueError("The golden query file contains no queries.")

    METRICS_DIR.mkdir(parents=True, exist_ok=True)
    if resume_csv is None and not fresh:
        resume_csv = find_resumable_query_csv(len(queries))

    if resume_csv is not None:
        query_csv = resume_csv
        result_rows = load_existing_rows(query_csv)
        run_id = (
            result_rows[0]["run_id"]
            if result_rows and result_rows[0].get("run_id")
            else extract_run_id_from_csv_path(query_csv)
        )
        summary_csv = METRICS_DIR / f"evaluation_summary_{run_id}.csv"
        completed_query_ids = {row["query_id"] for row in result_rows}
        print(
            f"Resuming run {run_id} from {query_csv.name} "
            f"({len(completed_query_ids)}/{len(queries)} queries already completed).",
            flush=True,
        )
        file_mode = "a"
        file_encoding = "utf-8"
        write_header = False
    else:
        run_id = datetime.now().astimezone().strftime("%Y%m%d_%H%M%S_%f")
        query_csv = METRICS_DIR / f"evaluation_queries_{run_id}.csv"
        summary_csv = METRICS_DIR / f"evaluation_summary_{run_id}.csv"
        result_rows = []
        completed_query_ids = set()
        file_mode = "w"
        file_encoding = "utf-8-sig"
        write_header = True

    chroma_client = chromadb.PersistentClient(path=str(CHROMA_DIR))
    collection = chroma_client.get_collection(name=COLLECTION_NAME)
    retriever = HyDEHybridRetriever(collection)
    llm_client = RollingGroqClient(
        api_keys, base_url=GROQ_BASE_URL, delay_seconds=LLM_CALL_DELAY_SECONDS
    )
    print(f"Initialized Groq client pool with {llm_client.key_count} API key(s).", flush=True)
    run_started = time.perf_counter()

    with query_csv.open(file_mode, newline="", encoding=file_encoding) as file:
        writer = csv.DictWriter(file, fieldnames=QUERY_RESULT_FIELDS)
        if write_header:
            writer.writeheader()
            file.flush()

        for item in queries:
            query_id = item.get("id", "")
            if query_id in completed_query_ids:
                continue
            query = item["query"]
            answerable = item.get("answerable")
            expected_doc_ids = item.get("expected_doc_ids", [])
            trap_doc_ids = item.get("trap_doc_ids", [])
            expected_facts = item.get("expected_key_facts", [])
            if (
                type(answerable) is not bool
                or not isinstance(expected_doc_ids, list)
                or not isinstance(trap_doc_ids, list)
                or not isinstance(expected_facts, list)
            ):
                raise ValueError(f"Malformed benchmark metadata for query {query_id!r}.")

            hyde_doc, hyde_latency_ms, hyde_wait_ms, hyde_tokens = generate_hyde_document(
                llm_client, query, model=HYDE_MODEL
            )

            retrieval_started = time.perf_counter()
            chunks, applied_filter = retriever.retrieve(query, hyde_document=hyde_doc)
            retrieval_latency_ms = (time.perf_counter() - retrieval_started) * 1000
            retrieval_metrics = evaluate_retrieval(chunks, expected_doc_ids, trap_doc_ids)

            answer, generation_latency_ms, generation_wait_ms, gen_tokens = call_chat_completion(
                llm_client,
                MODEL,
                [
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": make_user_message(query, chunks)},
                ],
            )

            is_pure_abstention = normalized_abstention(answer)
            if is_pure_abstention:
                fact_judgments = [
                    {
                        "covered": not answerable,
                        "evidence": "Abstained as required." if not answerable else "",
                    }
                    for _ in expected_facts
                ]
                factual_claims = []
                evaluation_latency_ms = 0.0
                evaluation_wait_ms = 0.0
                eval_tokens = (0, 0, 0)
            else:
                judge_payload = {
                    "query": query,
                    "answerable": answerable,
                    "expected_key_facts": expected_facts,
                    "answer": answer,
                    "retrieved_chunks": [
                        {
                            "source": metadata.get("source", "unknown source"),
                            "doc_id": metadata.get("doc_id", "unknown document"),
                            "text": text,
                        }
                        for text, metadata in chunks
                    ],
                }
                (
                    fact_judgments,
                    factual_claims,
                    evaluation_latency_ms,
                    evaluation_wait_ms,
                    eval_tokens,
                ) = evaluate_answer_with_retries(
                    llm_client,
                    JUDGE_MODEL,
                    judge_payload,
                    len(expected_facts),
                    query_id,
                )
                if not answerable:
                    fact_judgments = [
                        {"covered": False, "evidence": ""} for _ in expected_facts
                    ]

            covered_facts = [
                fact for fact, judgment in zip(expected_facts, fact_judgments)
                if judgment["covered"]
            ]
            key_fact_recall = (
                len(covered_facts) / len(expected_facts) if expected_facts else ""
            )
            supported_claim_count = sum(
                claim["supported"] for claim in factual_claims
            )
            if is_pure_abstention:
                faithfulness: float | str = 1.0
            else:
                faithfulness = (
                    supported_claim_count / len(factual_claims) if factual_claims else ""
                )
            abstention_correct = (
                is_pure_abstention if not answerable else ""
            )
            inference_latency_ms = (
                hyde_latency_ms + retrieval_latency_ms + generation_latency_ms
            )
            evaluation_work_latency_ms = inference_latency_ms + evaluation_latency_ms
            hyde_prompt_tokens, hyde_completion_tokens, hyde_total_tokens = hyde_tokens
            gen_prompt_tokens, gen_completion_tokens, gen_total_tokens = gen_tokens
            eval_prompt_tokens, eval_completion_tokens, eval_total_tokens = eval_tokens
            total_prompt_tokens = (
                hyde_prompt_tokens + gen_prompt_tokens + eval_prompt_tokens
            )
            total_completion_tokens = (
                hyde_completion_tokens + gen_completion_tokens + eval_completion_tokens
            )
            total_tokens = hyde_total_tokens + gen_total_tokens + eval_total_tokens
            row = {
                "run_id": run_id,
                "query_id": query_id,
                "query": query,
                "query_type": item.get("query_type", ""),
                "answerable": answerable,
                "generation_model": MODEL,
                "judge_model": JUDGE_MODEL,
                "hyde_model": HYDE_MODEL,
                "top_k": TOP_K,
                "metadata_filter": json_cell(applied_filter),
                "hyde_document": hyde_doc,
                "expected_doc_ids": json_cell(expected_doc_ids),
                "retrieved_doc_ids_top5_chunks": json_cell(retrieval_metrics["top_five"]),
                "retrieved_doc_ids_top6_chunks": json_cell(retrieval_metrics["top_six"]),
                "recall_at_5": retrieval_metrics["recall_at_5"],
                "hit_at_5": retrieval_metrics["hit_at_5"],
                "mrr_at_5": retrieval_metrics["mrr_at_5"],
                "trap_doc_ids": json_cell(trap_doc_ids),
                "trap_doc_ids_in_context": json_cell(
                    retrieval_metrics["trap_doc_ids_in_context"]
                ),
                "trap_leak": retrieval_metrics["trap_leak"],
                "expected_key_facts": json_cell(expected_facts),
                "covered_key_facts": json_cell(covered_facts),
                "key_fact_recall": key_fact_recall,
                "fact_judgments_json": json_cell(fact_judgments),
                "answer": answer,
                "factual_claims_json": json_cell(factual_claims),
                "supported_claim_count": supported_claim_count,
                "factual_claim_count": len(factual_claims),
                "faithfulness": faithfulness,
                "abstention_correct": abstention_correct,
                "hyde_latency_ms": hyde_latency_ms,
                "retrieval_latency_ms": retrieval_latency_ms,
                "generation_latency_ms": generation_latency_ms,
                "evaluation_latency_ms": evaluation_latency_ms,
                "inference_latency_ms": inference_latency_ms,
                "evaluation_work_latency_ms": evaluation_work_latency_ms,
                "rate_limit_wait_ms": hyde_wait_ms + generation_wait_ms + evaluation_wait_ms,
                "hyde_prompt_tokens": hyde_prompt_tokens,
                "hyde_completion_tokens": hyde_completion_tokens,
                "hyde_total_tokens": hyde_total_tokens,
                "generation_prompt_tokens": gen_prompt_tokens,
                "generation_completion_tokens": gen_completion_tokens,
                "generation_total_tokens": gen_total_tokens,
                "evaluation_prompt_tokens": eval_prompt_tokens,
                "evaluation_completion_tokens": eval_completion_tokens,
                "evaluation_total_tokens": eval_total_tokens,
                "total_prompt_tokens": total_prompt_tokens,
                "total_completion_tokens": total_completion_tokens,
                "total_tokens": total_tokens,
            }
            writer.writerow(row)
            file.flush()
            result_rows.append(row)
            print(
                f"Evaluated {query_id}: {query} | "
                f"tokens={total_tokens} (hyde={hyde_total_tokens}, "
                f"gen={gen_total_tokens}, eval={eval_total_tokens})",
                flush=True,
            )

    summary_rows = build_summary(result_rows, run_id)
    summary_rows.append(
        {
            "run_id": run_id,
            "metric": "run_wall_clock_seconds",
            "value": (time.perf_counter() - run_started),
            "numerator": "",
            "denominator": "",
            "unit": "seconds",
            "notes": "Includes API calls and deliberate rate-limit waits.",
        }
    )
    with summary_csv.open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=SUMMARY_FIELDS)
        writer.writeheader()
        writer.writerows(summary_rows)

    return query_csv, summary_csv


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run the golden-query RAG v4 benchmark (auto-resumes incomplete runs)."
    )
    parser.add_argument(
        "--resume",
        type=str,
        default=None,
        help="Path to an existing evaluation_queries_*.csv or its run_id to resume.",
    )
    parser.add_argument(
        "--fresh",
        action="store_true",
        help="Start a brand-new CSV instead of auto-resuming an incomplete run.",
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    resume_path = resolve_resume_csv(args.resume) if args.resume else None
    query_results_path, summary_path = run_evaluation(
        resume_csv=resume_path, fresh=args.fresh
    )
    print(f"Per-query results: {query_results_path}")
    print(f"Aggregate summary: {summary_path}")

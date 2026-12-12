"""Run the golden-query RAG benchmark and write per-query and summary CSVs."""

import csv
import json
import math
import os
import statistics
import time
from datetime import datetime
from pathlib import Path
from typing import Any

import chromadb
from openai import OpenAI

from inference import (
    CHROMA_DIR,
    COLLECTION_NAME,
    GROQ_BASE_URL,
    LLM_CALL_DELAY_SECONDS,
    MODEL,
    SYSTEM_PROMPT,
    TOP_K,
    load_queries,
    make_user_message,
    retrieve_chunks,
)


METRICS_DIR = Path(__file__).resolve().parent / "metrics"
JUDGE_MODEL = os.environ.get("GROQ_JUDGE_MODEL", MODEL)
RETRIEVAL_METRIC_K = 5
ABSTENTION_RESPONSE = "not found in provided documentation"

QUERY_RESULT_FIELDS = [
    "run_id",
    "query_id",
    "query",
    "query_type",
    "answerable",
    "generation_model",
    "judge_model",
    "top_k",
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
    "retrieval_latency_ms",
    "generation_latency_ms",
    "evaluation_latency_ms",
    "inference_latency_ms",
    "evaluation_work_latency_ms",
    "rate_limit_wait_ms",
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
supported by these chunks is unsupported. If the answer is only an abstention and
makes no factual claims, return an empty claims array. Evidence must be a short,
verbatim quote from a supplied chunk, or an empty string when there is no support.

Return only a valid JSON object with exactly this shape:
{"facts":[{"covered":true,"evidence":"quote or empty string"}],
 "claims":[{"claim":"atomic factual claim","supported":true,
 "evidence":"quote or empty string"}]}
Include exactly one facts entry per expected key fact, in the same order. Return
empty arrays when there are no expected facts or factual claims."""


class RequestPacer:
    """Keep at least the configured delay between completed and next API calls."""

    def __init__(self, delay_seconds: float) -> None:
        self.delay_seconds = delay_seconds
        self.last_call_finished: float | None = None

    def wait(self) -> float:
        if self.last_call_finished is None:
            return 0.0

        remaining = self.delay_seconds - (time.monotonic() - self.last_call_finished)
        if remaining <= 0:
            return 0.0

        time.sleep(remaining)
        return remaining * 1000

    def mark_finished(self) -> None:
        self.last_call_finished = time.monotonic()


def call_chat_completion(
    client: OpenAI,
    model: str,
    messages: list[dict[str, str]],
    pacer: RequestPacer,
    json_mode: bool = False,
) -> tuple[str, float, float]:
    """Call Groq and return response text, API latency, and pacing wait."""
    wait_ms = pacer.wait()
    started = time.perf_counter()
    try:
        if json_mode:
            response = client.chat.completions.create(
                model=model,
                messages=messages,
                response_format={"type": "json_object"},
            )
        else:
            response = client.chat.completions.create(model=model, messages=messages)
    finally:
        elapsed_ms = (time.perf_counter() - started) * 1000
        pacer.mark_finished()

    if not response.choices or response.choices[0].message.content is None:
        raise RuntimeError(f"The model {model!r} returned no message content.")

    return response.choices[0].message.content, elapsed_ms, wait_ms


def validate_judgment(
    content: str, expected_fact_count: int
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Parse and validate structured evaluator output."""
    judgment = json.loads(content)
    if not isinstance(judgment, dict):
        raise ValueError("The evaluator response must be a JSON object.")

    facts = judgment.get("facts")
    claims = judgment.get("claims")
    if not isinstance(facts, list) or len(facts) != expected_fact_count:
        raise ValueError(
            "The evaluator must return exactly one fact judgment per expected key fact."
        )
    if not isinstance(claims, list):
        raise ValueError("The evaluator response must include a claims array.")

    for fact in facts:
        if (
            not isinstance(fact, dict)
            or type(fact.get("covered")) is not bool
            or not isinstance(fact.get("evidence"), str)
        ):
            raise ValueError("Each fact judgment must contain boolean covered and string evidence.")

    for claim in claims:
        if (
            not isinstance(claim, dict)
            or not isinstance(claim.get("claim"), str)
            or type(claim.get("supported")) is not bool
            or not isinstance(claim.get("evidence"), str)
        ):
            raise ValueError(
                "Each claim judgment must contain string claim/evidence and boolean supported."
            )

    return facts, claims


def normalized_abstention(answer: str) -> bool:
    """Match the chatbot's required abstention phrase, ignoring case and final punctuation."""
    normalized = " ".join(answer.split()).strip().strip("\"'").casefold()
    return normalized.rstrip(".") == ABSTENTION_RESPONSE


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
        notes="Micro-average of factual claims supported by retrieved chunks; blank if no claims.",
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

    return summary


def run_evaluation() -> tuple[Path, Path]:
    api_key = os.environ.get("GROQ_API_KEY")
    if not api_key:
        raise RuntimeError("Set the GROQ_API_KEY environment variable before running evaluation.")
    queries = load_queries()
    if not queries:
        raise ValueError("The golden query file contains no queries.")

    METRICS_DIR.mkdir(parents=True, exist_ok=True)
    run_id = datetime.now().astimezone().strftime("%Y%m%d_%H%M%S_%f")
    query_csv = METRICS_DIR / f"evaluation_queries_{run_id}.csv"
    summary_csv = METRICS_DIR / f"evaluation_summary_{run_id}.csv"

    chroma_client = chromadb.PersistentClient(path=str(CHROMA_DIR))
    collection = chroma_client.get_collection(name=COLLECTION_NAME)
    llm_client = OpenAI(api_key=api_key, base_url=GROQ_BASE_URL)
    pacer = RequestPacer(LLM_CALL_DELAY_SECONDS)
    result_rows = []
    run_started = time.perf_counter()

    with query_csv.open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=QUERY_RESULT_FIELDS)
        writer.writeheader()
        file.flush()

        for item in queries:
            query_id = item.get("id", "")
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

            retrieval_started = time.perf_counter()
            chunks = retrieve_chunks(collection, query)
            retrieval_latency_ms = (time.perf_counter() - retrieval_started) * 1000
            retrieval_metrics = evaluate_retrieval(chunks, expected_doc_ids, trap_doc_ids)

            answer, generation_latency_ms, generation_wait_ms = call_chat_completion(
                llm_client,
                MODEL,
                [
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": make_user_message(query, chunks)},
                ],
                pacer,
            )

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
            judgment_content, evaluation_latency_ms, evaluation_wait_ms = call_chat_completion(
                llm_client,
                JUDGE_MODEL,
                [
                    {"role": "system", "content": JUDGE_SYSTEM_PROMPT},
                    {
                        "role": "user",
                        "content": json.dumps(judge_payload, ensure_ascii=False),
                    },
                ],
                pacer,
                json_mode=True,
            )
            fact_judgments, factual_claims = validate_judgment(
                judgment_content, len(expected_facts)
            )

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
            faithfulness = (
                supported_claim_count / len(factual_claims) if factual_claims else ""
            )
            abstention_correct = (
                normalized_abstention(answer) if not answerable else ""
            )
            inference_latency_ms = retrieval_latency_ms + generation_latency_ms
            evaluation_work_latency_ms = inference_latency_ms + evaluation_latency_ms
            row = {
                "run_id": run_id,
                "query_id": query_id,
                "query": query,
                "query_type": item.get("query_type", ""),
                "answerable": answerable,
                "generation_model": MODEL,
                "judge_model": JUDGE_MODEL,
                "top_k": TOP_K,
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
                "retrieval_latency_ms": retrieval_latency_ms,
                "generation_latency_ms": generation_latency_ms,
                "evaluation_latency_ms": evaluation_latency_ms,
                "inference_latency_ms": inference_latency_ms,
                "evaluation_work_latency_ms": evaluation_work_latency_ms,
                "rate_limit_wait_ms": generation_wait_ms + evaluation_wait_ms,
            }
            writer.writerow(row)
            file.flush()
            result_rows.append(row)
            print(f"Evaluated {query_id}: {query}", flush=True)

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


if __name__ == "__main__":
    query_results_path, summary_path = run_evaluation()
    print(f"Per-query results: {query_results_path}")
    print(f"Aggregate summary: {summary_path}")

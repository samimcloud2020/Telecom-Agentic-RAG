import csv
import json
import time

from pathlib import Path
from datetime import datetime
from statistics import mean
from unittest.mock import patch

from agent.service import run_agent

from retrieval.pipeline import retrieve_context

from evaluation.metrics import (
    recall_at_k,
    precision_at_k,
    reciprocal_rank,
    hit_rate,
    keyword_coverage,
    citation_precision
)


DATASET = Path(
    "evaluation/datasets/ground_truth.json"
)

REPORT_DIR = Path("evaluation/reports")

ACCESS_GROUP = "internal"


def evaluate_question(item):

    retrieval_attempts = []

    def capture_retrieval(*args, **kwargs):

        documents = retrieve_context(*args, **kwargs)

        retrieval_attempts.append(documents)

        return documents

    start = time.perf_counter()

    with patch(
        "retrieval.service.retrieve_context",
        side_effect=capture_retrieval
    ):

        result = run_agent(
            query=item["question"],
            access_group=ACCESS_GROUP
        )

    duration = time.perf_counter() - start

    first_docs = (
        retrieval_attempts[0]
        if retrieval_attempts else []
    )

    final_docs = (
        retrieval_attempts[-1]
        if retrieval_attempts else []
    )

    retrieved_ids = [
        doc["parent_id"]
        for doc in first_docs
    ]

    final_ids = [
        doc["parent_id"]
        for doc in final_docs
    ]

    expected = item["expected_parents"]

    answerable = item["answerable"]

    status = result["status"]

    answer = result["answer"]

    sources = result.get("sources", [])

    accepted = status == "success"

    return {
        "id": item["id"],
        "question": item["question"],
        "category": item["category"],
        "language": item["language"],
        "answerable": answerable,
        "expected_answer": item["expected_answer"],
        "actual_answer": answer,
        "expected_parents": expected,
        "retrieved_parents": retrieved_ids,
        "final_parents": final_ids,

        "recall_at_5": recall_at_k(
            expected, retrieved_ids
        ),

        "precision_at_5": precision_at_k(
            expected, retrieved_ids
        ),

        "mrr_at_5": reciprocal_rank(
            expected, retrieved_ids
        ),

        "hit_at_5": hit_rate(
            expected, retrieved_ids
        ),

        "final_recall_at_5": recall_at_k(
            expected, final_ids
        ),

        "keyword_coverage": (
            keyword_coverage(
                answer,
                item["expected_keywords"]
            ) if accepted else (
                0.0 if answerable else None
            )
        ),

        "citation_source_precision": citation_precision(
            sources, expected
        ),

        "fallback_correct": (
            float(status == "fallback")
            if not answerable else None
        ),

        "answerable_success": (
            float(accepted)
            if answerable else None
        ),

        "status": status,
        "retries": result.get("retry_count", 0),
        "best_score": result.get("best_score"),
        "latency": round(duration, 3),
        "sources": sources,

        "retrieved_evidence": [
            {
                "parent_id": doc["parent_id"],
                "source": doc["source"],
                "content": doc["content"]
            }
            for doc in final_docs
        ]
    }


def average(results, field):

    values = [
        item[field]
        for item in results
        if item.get(field) is not None
    ]

    return round(mean(values), 4) if values else None


def run_evaluation():

    REPORT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    dataset = json.loads(
        DATASET.read_text(encoding="utf-8")
    )

    results = []

    timestamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S"
    )

    report_path = REPORT_DIR / timestamp

    report_path.mkdir()

    for index, item in enumerate(dataset, 1):

        print(
            f"\n[{index}/{len(dataset)}] "
            f"{item['id']}: {item['question']}"
        )

        try:

            row = evaluate_question(item)

            print("Status:", row["status"])
            print("Recall@5:", row["recall_at_5"])
            print("Retries:", row["retries"])
            print("Latency:", row["latency"])

        except Exception as error:

            row = {
                "id": item["id"],
                "question": item["question"],
                "status": "error",
                "error": str(error)
            }

            print("ERROR:", error)

        results.append(row)

        with open(
            report_path / "results.json",
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                results,
                file,
                indent=2,
                ensure_ascii=False
            )

    completed = [
        row for row in results
        if row["status"] != "error"
    ]

    fields = [
        "recall_at_5",
        "precision_at_5",
        "mrr_at_5",
        "hit_at_5",
        "final_recall_at_5",
        "keyword_coverage",
        "citation_source_precision",
        "fallback_correct",
        "answerable_success",
        "retries",
        "latency"
    ]

    summary = {
        "total_questions": len(results),
        "completed": len(completed),
        "errors": len(results) - len(completed)
    }

    for field in fields:

        summary[field] = average(
            completed, field
        )

    with open(
        report_path / "summary.json",
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(summary, file, indent=2)

    csv_fields = [
        "id",
        "question",
        "category",
        "language",
        "expected_answer",
        "actual_answer",
        "expected_parents",
        "retrieved_parents",
        "recall_at_5",
        "precision_at_5",
        "mrr_at_5",
        "keyword_coverage",
        "citation_source_precision",
        "best_score",
        "status",
        "retries",
        "latency",
        "error"
    ]

    with open(
        report_path / "report.csv",
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=csv_fields,
            extrasaction="ignore"
        )

        writer.writeheader()
        writer.writerows(results)

    print("\n" + "=" * 55)
    print("AGENTIC RAG EVALUATION SUMMARY")
    print("=" * 55)

    for key, value in summary.items():
        print(f"{key:30} {value}")

    print("\nReport directory:", report_path)


if __name__ == "__main__":

    run_evaluation()

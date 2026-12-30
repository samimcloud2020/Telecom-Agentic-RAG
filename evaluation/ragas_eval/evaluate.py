import os
import json
import asyncio
import math

from pathlib import Path
from statistics import mean

from langchain_ollama import ChatOllama

from ragas import SingleTurnSample

from ragas.llms import LangchainLLMWrapper

from ragas.metrics import (
    Faithfulness,
    FactualCorrectness,
    LLMContextPrecisionWithReference,
    LLMContextRecall
)

from ragas.run_config import RunConfig


REPORT_DIR = Path("/reports")

MODEL = os.getenv(
    "JUDGE_MODEL",
    "qwen3:4b"
)

LIMIT = int(os.getenv("EVAL_LIMIT", "0"))


# Local Ollama evaluator
judge = ChatOllama(
    model=MODEL,
    base_url="http://127.0.0.1:11434",
    temperature=0,
    reasoning=False,
    num_ctx=8192,
    num_predict=1024,
    num_thread=3,
    keep_alive="15m"
)


llm = LangchainLLMWrapper(
    judge,
    run_config=RunConfig(
        timeout=300,
        max_retries=1,
        max_workers=1
    )
)


metrics = {
    "faithfulness": Faithfulness(
        llm=llm
    ),

    "factual_correctness": FactualCorrectness(
        llm=llm
    ),

    "context_precision": LLMContextPrecisionWithReference(
        llm=llm
    ),

    "context_recall": LLMContextRecall(
        llm=llm
    )
}


async def evaluate():

    data = json.loads(
        (REPORT_DIR / "results.json").read_text(
            encoding="utf-8"
        )
    )

    eligible = [
        row for row in data
        if row.get("answerable") is True
        and row.get("status") == "success"
        and row.get("expected_answer")
        and row.get("retrieved_evidence")
    ]

    if LIMIT:
        eligible = eligible[:LIMIT]

    if not eligible:
        raise RuntimeError(
            "No eligible successful answers found"
        )

    results = []

    for index, item in enumerate(eligible, 1):

        print("\n" + "=" * 55)

        print(
            f"Evaluating {index}/{len(eligible)}"
        )

        print("Question:", item["question"])

        contexts = [
            doc["content"]
            for doc in item["retrieved_evidence"]
        ]

        sample = SingleTurnSample(
            user_input=item["question"],
            response=item["actual_answer"],
            retrieved_contexts=contexts,
            reference=item["expected_answer"]
        )

        row = {
            "id": item["id"],
            "question": item["question"],
            "language": item["language"]
        }

        for name, metric in metrics.items():

            print(f"Running {name}...")

            try:

                score = await asyncio.wait_for(
                    metric.single_turn_ascore(sample),
                    timeout=360
                )

                score = float(score)

                if not math.isfinite(score):
                    raise ValueError(
                        "Invalid metric score"
                    )

                row[name] = round(score, 4)

                print(f"{name}: {score:.4f}")

            except Exception as error:

                row[name] = None

                print(
                    f"{name} failed:",
                    str(error)[:300]
                )

        results.append(row)

        (REPORT_DIR / "ragas_results.json").write_text(
            json.dumps(
                results,
                indent=2,
                ensure_ascii=False
            ),
            encoding="utf-8"
        )

    summary = {
        "judge_model": MODEL,
        "total_original_questions": len(data),
        "evaluated_questions": len(results),
        "metrics": {}
    }

    print("\n" + "=" * 55)
    print("RAGAS EVALUATION SUMMARY")
    print("=" * 55)

    for name in metrics:

        scores = [
            row[name]
            for row in results
            if row[name] is not None
        ]

        average = (
            round(mean(scores), 4)
            if scores else None
        )

        summary["metrics"][name] = {
            "score": average,
            "valid_scores": len(scores),
            "failed_scores": len(results) - len(scores)
        }

        print(
            f"{name:25} {average}"
            f" ({len(scores)}/{len(results)})"
        )

    (REPORT_DIR / "ragas_summary.json").write_text(
        json.dumps(
            summary,
            indent=2
        ),
        encoding="utf-8"
    )


if __name__ == "__main__":

    asyncio.run(evaluate())

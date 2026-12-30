import json
import sys

from pathlib import Path
from statistics import mean


report_dir = Path(sys.argv[1])

results = json.loads(
    (report_dir / "results.json").read_text(
        encoding="utf-8"
    )
)

review_file = report_dir / "human_review.json"

reviews = {}

if review_file.exists():

    reviews = json.loads(
        review_file.read_text(encoding="utf-8")
    )


def ask(question):

    while True:

        value = input(
            f"{question} [1=yes / 0=no]: "
        ).strip()

        if value in ("0", "1"):
            return int(value)


for item in results:

    if item["id"] in reviews:
        continue

    if item["status"] == "error":
        continue

    print("\n" + "=" * 65)

    print("Question:", item["question"])

    print("\nExpected Answer:")
    print(item["expected_answer"])

    print("\nActual Answer:")
    print(item["actual_answer"])

    print("\nCited Sources:")
    print(item["sources"])

    print("\nRetrieved Evidence:")

    for doc in item["retrieved_evidence"]:

        print("\nParent ID:", doc["parent_id"])
        print("Source:", doc["source"])
        print(doc["content"])

    review = {}

    review["correct"] = ask(
        "Is the answer or fallback correct?"
    )

    if item["status"] == "success":

        review["faithful"] = ask(
            "Are all factual claims supported by evidence?"
        )

        review["citation_correct"] = ask(
            "Do the cited sources support the claims?"
        )

        review["hallucination"] = ask(
            "Does the answer contain an unsupported factual claim?"
        )

    reviews[item["id"]] = review

    review_file.write_text(
        json.dumps(reviews, indent=2),
        encoding="utf-8"
    )


print("\nHUMAN EVALUATION SUMMARY")

summary = {}

for metric in [
    "correct",
    "faithful",
    "citation_correct",
    "hallucination"
]:

    scores = [
        review[metric]
        for review in reviews.values()
        if metric in review
    ]

    if scores:

        summary[metric] = {
            "percentage": round(mean(scores)*100, 2),
            "reviewed": len(scores)
        }

        print(
            metric,
            f"{mean(scores)*100:.2f}%",
            f"({len(scores)} reviewed)"
        )

(report_dir / "human_summary.json").write_text(
    json.dumps(summary, indent=2),
    encoding="utf-8"
)

import sys
import csv
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from app.server import retrieve

QUERY_FILE = ROOT / "evaluation" / "queries.csv"

TOP_K = 5


def run():

    total_precision = 0.0
    total_queries = 0

    print("\n===== RETRIEVAL EVALUATION =====\n")

    with open(QUERY_FILE, newline="", encoding="utf-8") as f:

        for row in csv.DictReader(f):

            question = row["question"]
            expected = row["expected"].lower().strip()

            passages = retrieve(question, TOP_K)

            expected_normalized = re.sub(r"[_-]+", " ", expected.lower())
            relevant = sum(
                1 for p in passages
                if expected_normalized in re.sub(r"[_-]+", " ", p["path"].lower())
            )

            precision = relevant / TOP_K

            total_precision += precision
            total_queries += 1

            print(f"Question: {question}")
            print(f"Expected source: {expected}")
            print(f"Relevant passages: {relevant}/{TOP_K}")
            print(f"Precision@5: {precision:.2f}")
            print("-" * 50)

    mean_precision = (
        total_precision / total_queries
        if total_queries else 0.0
    )

    print("\n===== FINAL RESULTS =====")
    print(f"Total questions: {total_queries}")
    print(f"Mean Precision@5: {mean_precision:.3f}")
    print(f"Target: 0.650")

    if mean_precision >= 0.65:
        print("RESULT: TARGET ACHIEVED")
    else:
        print("RESULT: TARGET NOT ACHIEVED")


if __name__ == "__main__":
    run()

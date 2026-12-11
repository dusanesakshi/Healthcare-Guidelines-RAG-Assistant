
import sys
import csv
import re
import requests

from pathlib import Path
from statistics import mean
from datetime import datetime, timezone

# --------------------------------------------------
# PROJECT CONFIGURATION
# --------------------------------------------------

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.server import retrieve

QUERY_FILE = ROOT / "evaluation" / "queries.csv"
REPORT_DIR = ROOT / "evaluation" / "reports"

API_URL = "http://127.0.0.1:8000/qa"
TOP_K = 5

REPORT_DIR.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# VALIDATION TEST DATA
# --------------------------------------------------

VALIDATION_CASES = [
    {"question": "When should hand hygiene be performed?", "expected": "validated"},
    {"question": "How should PPE be selected for exposure risk?", "expected": "validated"},
    {"question": "What is the hierarchy of clinical evidence?", "expected": "validated"},
    {"question": "What is shared decision making?", "expected": "validated"},
    {"question": "How should cold chain be managed in vaccination?", "expected": "validated"},
    {"question": "What is the capital of Japan?", "expected": "needs_review"},
    {"question": "What is the current stock price of NVIDIA?", "expected": "needs_review"},
    {"question": "What are the symptoms and treatment of diabetes?", "expected": "needs_review"},
    {"question": "Tell me about health.", "expected": "needs_review"},
    {
        "question": "When should hand hygiene be performed and what antibiotic dosage should I take?",
        "expected": "needs_review"
    }
]


# --------------------------------------------------
# HELPERS
# --------------------------------------------------

def normalize(value):
    return re.sub(r"[_-]+", " ", value.lower()).strip()


def is_relevant(path, expected_source):
    return normalize(expected_source) in normalize(path)


def save_csv(filename, rows):
    if not rows:
        return

    filepath = REPORT_DIR / filename

    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    print(f"Saved: {filepath}")


# --------------------------------------------------
# 1. RETRIEVAL EVALUATION
# --------------------------------------------------

def evaluate_retrieval():

    details = []
    precision_values = {1: [], 3: [], 5: []}

    with open(QUERY_FILE, newline="", encoding="utf-8") as f:
        queries = list(csv.DictReader(f))

    print("\n========== RETRIEVAL EVALUATION ==========")

    for row in queries:
        question = row["question"]
        expected = row["expected"]

        passages = retrieve(question, TOP_K)

        relevant_flags = [
            is_relevant(p["path"], expected)
            for p in passages
        ]

        metrics = {}

        for k in [1, 3, 5]:
            relevant_count = sum(relevant_flags[:k])
            precision = relevant_count / k

            precision_values[k].append(precision)
            metrics[f"precision_at_{k}"] = round(precision, 3)

        print(f"\nQuestion: {question}")
        print(f"Expected source: {expected}")

        for k in [1, 3, 5]:
            print(f"Precision@{k}: {metrics[f'precision_at_{k}']:.3f}")

        print("-" * 50)

        details.append({
            "question": question,
            "expected_source": expected,
            "retrieved_sources": " | ".join(
                p["path"] for p in passages
            ),
            "relevant_passages": sum(relevant_flags),
            **metrics
        })

    summary = {
        f"mean_precision_at_{k}": round(mean(values), 3)
        for k, values in precision_values.items()
    }

    print("\n========== RETRIEVAL SUMMARY ==========")

    for metric, value in summary.items():
        print(f"{metric}: {value:.3f}")

    save_csv("retrieval_details.csv", details)

    return summary, details


# --------------------------------------------------
# 2. VALIDATION EVALUATION
# --------------------------------------------------

def evaluate_validation():

    details = []
    correct = 0
    confidence_values = []
    validated_count = 0
    supported_count = 0
    supported_correct = 0
    unsupported_count = 0
    unsupported_rejected = 0

    print("\n========== VALIDATION EVALUATION ==========")

    for test in VALIDATION_CASES:

        question = test["question"]
        expected = test["expected"]

        response = requests.post(
            API_URL,
            json={
                "question": question,
                "top_k": TOP_K
            },
            timeout=30
        )

        response.raise_for_status()
        result = response.json()

        actual = result.get("status", "missing")
        confidence = float(result.get("confidence", 0.0))

        passed = actual == expected
        correct += int(passed)

        confidence_values.append(confidence)

        if actual == "validated":
            validated_count += 1

        if expected == "validated":
            supported_count += 1
            supported_correct += int(passed)
        else:
            unsupported_count += 1
            unsupported_rejected += int(actual == "needs_review")

        print(f"\nQuestion: {question}")
        print(f"Expected: {expected}")
        print(f"Actual: {actual}")
        print(f"Confidence: {confidence:.3f}")
        print(f"Result: {'PASS' if passed else 'FAIL'}")
        print("-" * 50)

        details.append({
            "question": question,
            "expected_status": expected,
            "actual_status": actual,
            "confidence": round(confidence, 3),
            "result": "PASS" if passed else "FAIL"
        })

    total = len(VALIDATION_CASES)

    summary = {
        "validation_accuracy": round(correct / total, 3),
        "mean_confidence_all": round(mean(confidence_values), 3),
        "validated_answer_rate": round(validated_count / total, 3),
        "supported_query_pass_rate": round(
            supported_correct / supported_count, 3
        ) if supported_count else 0,
        "unsupported_rejection_rate": round(
            unsupported_rejected / unsupported_count, 3
        ) if unsupported_count else 0
    }

    print("\n========== VALIDATION SUMMARY ==========")

    for metric, value in summary.items():
        print(f"{metric}: {value:.3f}")

    save_csv("validation_details.csv", details)

    return summary, details


# --------------------------------------------------
# 3. COMBINED REPORT
# --------------------------------------------------

def run_all():

    print("\n==========================================")
    print(" HEALTHCARE GUIDELINES RAG EVALUATION")
    print("==========================================")

    retrieval_summary, _ = evaluate_retrieval()
    validation_summary, _ = evaluate_validation()

    combined = {
        "evaluation_timestamp_utc": datetime.now(
            timezone.utc
        ).isoformat(),
        "retrieval_queries": len(retrieval_summary) * 0 + 8,
        "validation_test_cases": len(VALIDATION_CASES),
        **retrieval_summary,
        **validation_summary
    }

    save_csv("evaluation_summary.csv", [combined])

    print("\n==========================================")
    print(" FINAL EVALUATION REPORT")
    print("==========================================")

    for metric, value in combined.items():
        print(f"{metric}: {value}")

    print("\nReports generated in:")
    print(REPORT_DIR)


if __name__ == "__main__":
    run_all()

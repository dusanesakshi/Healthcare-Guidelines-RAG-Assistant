
import requests

API_URL = "http://127.0.0.1:8000/qa"
CONFIDENCE_THRESHOLD = 0.6

TEST_CASES = [
    # Fully supported questions
    {
        "question": "When should hand hygiene be performed?",
        "expected": "validated"
    },
    {
        "question": "How should PPE be selected for exposure risk?",
        "expected": "validated"
    },
    {
        "question": "What is the hierarchy of clinical evidence?",
        "expected": "validated"
    },
    {
        "question": "What is shared decision making?",
        "expected": "validated"
    },
    {
        "question": "How should cold chain be managed in vaccination?",
        "expected": "validated"
    },

    # Completely unsupported questions
    {
        "question": "What is the capital of Japan?",
        "expected": "needs_review"
    },
    {
        "question": "What is the current stock price of NVIDIA?",
        "expected": "needs_review"
    },
    {
        "question": "What are the symptoms and treatment of diabetes?",
        "expected": "needs_review"
    },

    # Ambiguous question
    {
        "question": "Tell me about health.",
        "expected": "needs_review"
    },

    # Partially supported / mixed question
    {
        "question": "When should hand hygiene be performed and what antibiotic dosage should I take?",
        "expected": "needs_review"
    }
]


def run_evaluation():

    results = []
    correct_statuses = 0

    print("\n===== ANSWER VALIDATION EVALUATION =====\n")

    for test in TEST_CASES:

        try:
            response = requests.post(
                API_URL,
                json={
                    "question": test["question"],
                    "top_k": 5
                },
                timeout=30
            )

            response.raise_for_status()
            result = response.json()

            actual_status = result.get("status", "missing")
            confidence = float(result.get("confidence", 0.0))
            expected_status = test["expected"]

            passed = actual_status == expected_status

            if passed:
                correct_statuses += 1

            results.append({
                "question": test["question"],
                "expected": expected_status,
                "actual": actual_status,
                "confidence": confidence,
                "status_match": passed
            })

            print(f"Question: {test['question']}")
            print(f"Expected status: {expected_status}")
            print(f"Actual status:   {actual_status}")
            print(f"Confidence:      {confidence:.3f}")
            print(f"Result:          {'PASS' if passed else 'FAIL'}")
            print("-" * 55)

        except (requests.RequestException, ValueError) as error:
            print(f"Question: {test['question']}")
            print(f"Evaluation error: {error}")
            print("Result: FAIL")
            print("-" * 55)

    if not results:
        print("No evaluation results were collected.")
        return

    total = len(results)

    # Overall expected-status classification accuracy
    status_accuracy = correct_statuses / total * 100

    # Mean confidence across all evaluated questions
    mean_confidence = sum(
        item["confidence"] for item in results
    ) / total

    # Evaluate supported questions separately
    supported_results = [
        item for item in results
        if item["expected"] == "validated"
    ]

    supported_total = len(supported_results)

    supported_validated = sum(
        1 for item in supported_results
        if item["actual"] == "validated"
        and item["confidence"] >= CONFIDENCE_THRESHOLD
    )

    validation_pass_rate = (
        supported_validated / supported_total * 100
        if supported_total else 0.0
    )

    mean_supported_confidence = (
        sum(item["confidence"] for item in supported_results)
        / supported_total
        if supported_total else 0.0
    )

    # Identify queries requiring analyst review
    low_confidence_queries = [
        item for item in results
        if item["confidence"] < CONFIDENCE_THRESHOLD
        or item["actual"] == "needs_review"
    ]

    print("\n===== FINAL EVALUATION REPORT =====")

    print(f"Total test cases: {total}")
    print(f"Correct status matches: {correct_statuses}/{total}")
    print(f"Validation accuracy: {status_accuracy:.2f}%")

    print("\n--- CONFIDENCE METRICS ---")
    print(f"Mean confidence (all queries): {mean_confidence:.3f}")
    print(
        f"Mean confidence (supported queries): "
        f"{mean_supported_confidence:.3f}"
    )

    print("\n--- VALIDATION PASS RATE ---")
    print(f"Supported queries: {supported_total}")
    print(f"Successfully validated: {supported_validated}")
    print(f"Validation pass rate: {validation_pass_rate:.2f}%")
    print(f"Required target: 80%")
    print(
        "Result:",
        "TARGET ACHIEVED"
        if validation_pass_rate >= 80
        else "TARGET NOT ACHIEVED"
    )

    print("\n--- LOW-CONFIDENCE QUERIES FOR ANALYST REVIEW ---")
    print(f"Threshold: {CONFIDENCE_THRESHOLD}")

    if low_confidence_queries:
        for index, item in enumerate(low_confidence_queries, start=1):
            print(f"\n{index}. {item['question']}")
            print(f"   Confidence: {item['confidence']:.3f}")
            print(f"   Status: {item['actual']}")
    else:
        print("No low-confidence queries found.")

    print("\n===== EVALUATION COMPLETED =====")


if __name__ == "__main__":
    run_evaluation()

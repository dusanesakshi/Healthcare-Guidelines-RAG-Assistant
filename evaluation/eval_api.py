
import requests

API_URL = "http://127.0.0.1:8000/qa"

TEST_CASES = [
    {
        "name": "Valid request",
        "payload": {
            "question": "When should hand hygiene be performed?",
            "top_k": 5
        },
        "expected": 200
    },
    {
        "name": "Empty question",
        "payload": {
            "question": "",
            "top_k": 5
        },
        "expected": 422
    },
    {
        "name": "Invalid top_k - zero",
        "payload": {
            "question": "What is PPE?",
            "top_k": 0
        },
        "expected": 422
    },
    {
        "name": "Invalid top_k - too large",
        "payload": {
            "question": "What is PPE?",
            "top_k": 100
        },
        "expected": 422
    },
    {
        "name": "Missing question",
        "payload": {
            "top_k": 5
        },
        "expected": 422
    }
]


def run_tests():
    passed = 0

    print("\n===== API RELIABILITY TESTING =====\n")

    for test in TEST_CASES:
        try:
            response = requests.post(
                API_URL,
                json=test["payload"],
                timeout=30
            )

            actual = response.status_code
            expected = test["expected"]

            success = actual == expected

            if success:
                passed += 1

            print(f"Test: {test['name']}")
            print(f"Expected HTTP: {expected}")
            print(f"Actual HTTP:   {actual}")
            print(f"Result: {'PASS' if success else 'FAIL'}")
            print("-" * 50)

        except requests.RequestException as error:
            print(f"Test: {test['name']}")
            print(f"API Error: {error}")
            print("Result: FAIL")
            print("-" * 50)

    print("\n===== FINAL RESULTS =====")
    print(f"Passed: {passed}/{len(TEST_CASES)}")
    print(f"Accuracy: {passed / len(TEST_CASES) * 100:.2f}%")


if __name__ == "__main__":
    run_tests()

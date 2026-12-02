
import json
from pathlib import Path

from app.extract import extract_soap_note

DATASET_PATH = Path("eval/golden_set.jsonl")

FIELDS = [
    "subjective",
    "objective",
    "assessment",
    "plan",
    "diagnoses",
]


def normalize(value):
    if isinstance(value, list):
        return sorted(item.strip().lower() for item in value)
    return str(value).strip().lower()


def main():
    with DATASET_PATH.open("r", encoding="utf-8") as file:
        cases = [json.loads(line) for line in file if line.strip()]

    if not cases:
        print("No evaluation cases found.")
        return

    total_checks = 0
    correct_checks = 0

    for case in cases:
        print(f"\n--- {case['id']} ---")

        predicted = extract_soap_note(case["transcript"]).model_dump()
        expected = case["expected"]

        case_correct = 0

        for field in FIELDS:
            total_checks += 1

            is_correct = normalize(predicted[field]) == normalize(
                expected[field]
            )

            if is_correct:
                correct_checks += 1
                case_correct += 1

            status = "PASS" if is_correct else "FAIL"
            print(f"{field}: {status}")

            if not is_correct:
                print("  Expected:", expected[field])
                print("  Actual:  ", predicted[field])

        print(f"Case score: {case_correct}/{len(FIELDS)}")

    accuracy = (correct_checks / total_checks) * 100

    print("\n========== EVALUATION SUMMARY ==========")
    print(f"Total cases: {len(cases)}")
    print(f"Correct checks: {correct_checks}/{total_checks}")
    print(f"Exact-match accuracy: {accuracy:.2f}%")


if __name__ == "__main__":
    main()
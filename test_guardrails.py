
from app.schemas import SOAPNote
from app.guardrails import validate_soap_note, validate_icd10_results


def test_valid_soap_note():
    note = SOAPNote(
        subjective="Patient reports headache.",
        objective="Temperature is normal.",
        assessment="Mild headache.",
        plan="Drink water and rest.",
        diagnoses=["Mild headache"],
    )

    is_valid, errors = validate_soap_note(note)

    assert is_valid is True
    assert errors == []


def test_empty_soap_field():
    note = SOAPNote(
        subjective="",
        objective="Temperature is normal.",
        assessment="Mild headache.",
        plan="Drink water and rest.",
        diagnoses=["Mild headache"],
    )

    is_valid, errors = validate_soap_note(note)

    assert is_valid is False
    assert len(errors) > 0


def test_valid_icd10_result():
    results = [
        {
            "code": "R51.9",
            "description": "Headache, unspecified",
            "source_line": 10,
            "code_source": "data/icd10/icd10_subset.csv",
        }
    ]

    is_valid, errors = validate_icd10_results(results)

    assert is_valid is True
    assert errors == []


def test_icd10_result_missing_source():
    results = [
        {
            "code": "R51.9",
            "description": "Headache, unspecified",
        }
    ]

    is_valid, errors = validate_icd10_results(results)

    assert is_valid is False
    assert len(errors) > 0

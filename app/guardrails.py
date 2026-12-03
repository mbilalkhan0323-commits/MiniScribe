
from app.schemas import SOAPNote


def validate_soap_note(note: SOAPNote) -> tuple[bool, list[str]]:
    errors = []

    required_fields = [
        "subjective",
        "objective",
        "assessment",
        "plan",
    ]

    for field in required_fields:
        value = getattr(note, field)

        if not isinstance(value, str) or not value.strip():
            errors.append(f"{field} is empty or invalid.")

    if not isinstance(note.diagnoses, list):
        errors.append("Diagnoses must be a list.")

    else:
        for diagnosis in note.diagnoses:
            if not isinstance(diagnosis, str) or not diagnosis.strip():
                errors.append("Diagnosis contains an empty or invalid value.")

    return len(errors) == 0, errors


def validate_icd10_results(results: list[dict]) -> tuple[bool, list[str]]:
    errors = []

    required_keys = [
        "code",
        "description",
        "source_line",
        "code_source",
    ]

    for index, result in enumerate(results):
        if not isinstance(result, dict):
            errors.append(f"Result {index} is not a valid dictionary.")
            continue

        for key in required_keys:
            if key not in result or result[key] in (None, ""):
                errors.append(f"Result {index} is missing {key}.")

    return len(errors) == 0, errors

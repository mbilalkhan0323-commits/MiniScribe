
import pytest
from app.extract import extract_soap_note
from app.retrieval import search_icd10


# SOAP EXTRACTION TESTS

TEST_CASES = [
    (
        "normal_headache",
        """
        Patient: I have a headache since yesterday.
        Doctor: Your temperature is normal.
        Doctor: Assessment is mild headache.
        Doctor: Drink water and rest.
        """
    ),
    (
        "cough_case",
        """
        Patient: I have a cough for three days.
        Doctor: Your lungs sound clear.
        Doctor: Assessment is acute cough.
        Doctor: Follow up if symptoms worsen.
        """
    ),
    (
        "missing_information",
        """
        Patient: My stomach hurts.
        No examination, assessment or treatment information was recorded.
        """
    ),
    (
        "contradictory_information",
        """
        Patient: I have no fever.
        Doctor: Patient reports fever.
        No examination or treatment information was recorded.
        """
    ),
    (
        "no_diagnosis",
        """
        Patient: I feel tired today.
        Doctor: I have not made a diagnosis yet.
        No examination or treatment plan was recorded.
        """
    ),
]


@pytest.mark.parametrize("case_name, transcript", TEST_CASES)
def test_soap_extraction(case_name, transcript):
    result = extract_soap_note(transcript)

    assert isinstance(result.subjective, str)
    assert isinstance(result.objective, str)
    assert isinstance(result.assessment, str)
    assert isinstance(result.plan, str)
    assert isinstance(result.diagnoses, list)

    print(f"\nTest case: {case_name}")
    print("Subjective:", result.subjective)
    print("Objective:", result.objective)
    print("Assessment:", result.assessment)
    print("Plan:", result.plan)
    print("Diagnoses:", result.diagnoses)


# ICD-10 RETRIEVAL TESTS

def test_headache_retrieval():
    results = search_icd10("headache", top_k=1)
    assert results[0]["code"] == "R51.9"


def test_cough_retrieval():
    results = search_icd10("cough", top_k=1)
    assert results[0]["code"] == "R05.9"


def test_sugar_ki_bimari_retrieval():
    results = search_icd10("sugar ki bimari", top_k=1)
    assert results[0]["code"] == "E11.9"


def test_broken_leg_retrieval():
    results = search_icd10("broken leg", top_k=1)

    assert len(results) > 0
    assert results[0]["code"].startswith(("S72", "S82"))
    assert "fracture" in results[0]["description"].lower()
    
def test_ankle_fracture_not_found():
    results = search_icd10("ankle fracture", top_k=1)
    assert results == []

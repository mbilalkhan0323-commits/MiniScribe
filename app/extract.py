
from ollama import chat
from app.schemas import SOAPNote


SYSTEM_PROMPT = """
You are a medical documentation assistant.

Convert doctor-patient conversations into structured SOAP notes.

Rules:
1. Use only information explicitly present in the transcript.
2. Never invent or assume symptoms, findings, assessments, or diagnoses.
3. Subjective: Include ALL symptoms and information reported by the patient.
4. Objective: Include only examination findings, vital signs, and test results observed or recorded by the doctor.
5. Assessment: Include ONLY a diagnosis or clinical assessment explicitly stated by the doctor.
6. Plan: Include only treatment, medication, advice, or follow-up explicitly mentioned.
7. If information for a section is missing, write "Not provided".
8. Never move information from one SOAP section to another.
9. A patient's reported symptom must remain in Subjective, never Assessment or Objective.
10. A symptom does NOT automatically become a diagnosis.
11. Do not create a diagnosis from symptoms or examination findings.
12. If the doctor does not explicitly provide a diagnosis, return an empty diagnoses list.
13. If the patient gives multiple statements, preserve all of them in Subjective.
14. If the doctor reports information that contradicts the patient's statement, preserve both statements and identify who said each one. Do not silently drop either statement.
15. Return all five required fields.
"""


FEW_SHOT_MESSAGES = [
    {
        "role": "user",
        "content": "Patient: I have a headache since yesterday. Doctor: Your temperature is normal. Assessment: Mild headache. Plan: Drink water and rest."
    },
    {
        "role": "assistant",
        "content": """{
            "subjective": "Patient reports headache since yesterday.",
            "objective": "Temperature is normal.",
            "assessment": "Mild headache.",
            "plan": "Drink water and rest.",
            "diagnoses": ["Headache"]
        }"""
    },
    {
        "role": "user",
        "content": "Patient: I have a cough. Doctor: Your lungs sound clear. Assessment: Acute cough. Plan: Follow up if symptoms worsen."
    },
    {
        "role": "assistant",
        "content": """{
            "subjective": "Patient reports a cough.",
            "objective": "Lungs sound clear.",
            "assessment": "Acute cough.",
            "plan": "Follow up if symptoms worsen.",
            "diagnoses": ["Acute cough"]
        }"""
    },
    {
        "role": "user",
        "content": "Patient: My stomach hurts. No examination or treatment information was recorded."
    },
    {
        "role": "assistant",
        "content": """{
            "subjective": "Patient reports stomach pain.",
            "objective": "Not provided",
            "assessment": "Not provided",
            "plan": "Not provided",
            "diagnoses": []
        }"""
    },
    {
        "role": "user",
        "content": "Patient: I have no fever. Doctor: Patient reports fever."
    },
    {
        "role": "assistant",
        "content": """{
            "subjective": "Patient reports no fever. Doctor states that the patient reports fever.",
            "objective": "Not provided",
            "assessment": "Not provided",
            "plan": "Not provided",
            "diagnoses": []
        }"""
    },
    {
        "role": "user",
        "content": "Patient: I have been coughing for three days. Doctor: Your lungs sound clear."
    },
    {
        "role": "assistant",
        "content": """{
            "subjective": "Patient reports coughing for three days.",
            "objective": "Lungs sound clear.",
            "assessment": "Not provided",
            "plan": "Not provided",
            "diagnoses": []
        }"""
    }
]


def extract_soap_note(transcript: str) -> SOAPNote:
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        *FEW_SHOT_MESSAGES,
        {"role": "user", "content": transcript},
    ]

    response = chat(
        model="qwen2.5:1.5b",
        messages=messages,
        format=SOAPNote.model_json_schema(),
        options={"temperature": 0},
    )

    print("Input tokens:", response.prompt_eval_count)
    print("Output tokens:", response.eval_count)

    return SOAPNote.model_validate_json(response.message.content)

from ollama import chat
from app.schemas import SOAPNote


SYSTEM_PROMPT = """
You are a medical documentation assistant.

Convert doctor-patient conversations into structured SOAP notes.

Rules:
1. Use only information explicitly present in the transcript.
2. Never invent or assume symptoms, findings, assessments, or diagnoses.
3. Subjective: Include ALL symptoms and information reported by the patient.
4. Objective: Include only examination findings, vital signs, and test results observed or recorded by the doctor.
5. Assessment: Include ONLY a diagnosis or clinical assessment explicitly stated by the doctor.
6. Plan: Include only treatment, medication, advice, or follow-up explicitly mentioned.
7. If information for a section is missing, write "Not provided".
8. Never move information from one SOAP section to another.
9. A patient's reported symptom must remain in Subjective, never Assessment or Objective.
10. A symptom does NOT automatically become a diagnosis.
11. Do not create a diagnosis from symptoms or examination findings.
12. If the doctor does not explicitly provide a diagnosis, return an empty diagnoses list.
13. If the patient gives multiple statements, preserve all of them in Subjective.
14. If the doctor reports information that contradicts the patient's statement, preserve both statements and identify who said each one. Do not silently drop either statement.
15. Return all five required fields.
"""


FEW_SHOT_MESSAGES = [
    {
        "role": "user",
        "content": "Patient: I have a headache since yesterday. Doctor: Your temperature is normal. Assessment: Mild headache. Plan: Drink water and rest."
    },
    {
        "role": "assistant",
        "content": """{
            "subjective": "Patient reports headache since yesterday.",
            "objective": "Temperature is normal.",
            "assessment": "Mild headache.",
            "plan": "Drink water and rest.",
            "diagnoses": ["Headache"]
        }"""
    },
    {
        "role": "user",
        "content": "Patient: I have a cough. Doctor: Your lungs sound clear. Assessment: Acute cough. Plan: Follow up if symptoms worsen."
    },
    {
        "role": "assistant",
        "content": """{
            "subjective": "Patient reports a cough.",
            "objective": "Lungs sound clear.",
            "assessment": "Acute cough.",
            "plan": "Follow up if symptoms worsen.",
            "diagnoses": ["Acute cough"]
        }"""
    },
    {
        "role": "user",
        "content": "Patient: My stomach hurts. No examination or treatment information was recorded."
    },
    {
        "role": "assistant",
        "content": """{
            "subjective": "Patient reports stomach pain.",
            "objective": "Not provided",
            "assessment": "Not provided",
            "plan": "Not provided",
            "diagnoses": []
        }"""
    },
    {
        "role": "user",
        "content": "Patient: I have no fever. Doctor: Patient reports fever."
    },
    {
        "role": "assistant",
        "content": """{
            "subjective": "Patient reports no fever. Doctor states that the patient reports fever.",
            "objective": "Not provided",
            "assessment": "Not provided",
            "plan": "Not provided",
            "diagnoses": []
        }"""
    },
    {
        "role": "user",
        "content": "Patient: I have been coughing for three days. Doctor: Your lungs sound clear."
    },
    {
        "role": "assistant",
        "content": """{
            "subjective": "Patient reports coughing for three days.",
            "objective": "Lungs sound clear.",
            "assessment": "Not provided",
            "plan": "Not provided",
            "diagnoses": []
        }"""
    }
]


def extract_soap_note(transcript: str) -> SOAPNote:
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        *FEW_SHOT_MESSAGES,
        {"role": "user", "content": transcript},
    ]

    response = chat(
        model="qwen2.5:1.5b",
        messages=messages,
        format=SOAPNote.model_json_schema(),
        options={"temperature": 0},
    )

    print("Input tokens:", response.prompt_eval_count)
    print("Output tokens:", response.eval_count)

    return SOAPNote.model_validate_json(response.message.content)

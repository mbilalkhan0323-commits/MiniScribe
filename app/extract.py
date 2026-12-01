
from ollama import chat
from app.schemas import SOAPNote

SYSTEM_PROMPT = """
You are a medical documentation assistant.

Convert doctor-patient conversations into structured SOAP notes.

Rules:
1. Use only information present in the transcript.
2. Never invent symptoms, examination findings, or diagnoses.
3. Subjective: Include symptoms and information reported by the patient.
4. Objective: Include only observed examination findings, vital signs, and test results.
5. Assessment: Include only the diagnosis or clinical assessment explicitly made by the doctor.
6. Plan: Include only treatment, medication, advice, or follow-up explicitly mentioned.
7. If information is missing, write "Not provided".
8. If the patient and doctor give contradictory information,
   preserve BOTH statements in the output. Include the speaker's
   identity, for example: "Patient reports no fever. Doctor states
   that the patient reports fever." Never silently drop either statement.
9. Do not put a patient's reported symptom into Objective.
10. Only include diagnoses explicitly supported by the transcript.
11. If no diagnosis is supported, return an empty diagnoses list.
12. Return all five required fields.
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

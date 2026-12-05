
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from app.extract import extract_soap_note
from app.retrieval import search_icd10
from app.guardrails import validate_soap_note, validate_icd10_results


app = FastAPI(
    title="MiniScribe API",
    description="Synthetic medical transcript to SOAP note and ICD-10 candidates.",
    version="1.0.0",
)

# Allow the local frontend to communicate with the backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class TranscriptRequest(BaseModel):
    transcript: str


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.post("/process")
def process_transcript(request: TranscriptRequest):

    if not request.transcript.strip():
        raise HTTPException(
            status_code=400,
            detail="Transcript cannot be empty.",
        )

    try:
        soap_note = extract_soap_note(request.transcript)
    except Exception as error:
        raise HTTPException(
            status_code=502,
            detail="SOAP extraction failed. Check the local model.",
        ) from error

    is_valid, errors = validate_soap_note(soap_note)

    if not is_valid:
        raise HTTPException(
            status_code=422,
            detail={"message": "SOAP validation failed.", "errors": errors},
        )

    icd10_candidates = {}

    for diagnosis in soap_note.diagnoses:
        try:
            results = search_icd10(diagnosis, top_k=3)
        except Exception as error:
            raise HTTPException(
                status_code=502,
                detail="ICD-10 retrieval failed.",
            ) from error

        is_valid, errors = validate_icd10_results(results)

        if not is_valid:
            raise HTTPException(
                status_code=422,
                detail={"message": "ICD-10 validation failed.", "errors": errors},
            )

        icd10_candidates[diagnosis] = results

    return {
        "soap_note": soap_note.model_dump(),
        "icd10_candidates": icd10_candidates,
        "notice": (
            "ICD-10 results are retrieval candidates, not confirmed codes. "
            "Human review is required."
        ),
    }

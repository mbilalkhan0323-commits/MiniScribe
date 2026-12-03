
# MiniScribe

**MiniScribe** is a local AI-powered application that converts synthetic doctor-patient conversations into structured SOAP notes and retrieves relevant ICD-10-CM code candidates.

## Project Overview

MiniScribe uses a locally running language model to extract medical information from a transcript.

It also uses a hybrid retrieval system to find possible ICD-10-CM codes for explicitly stated diagnoses.

This project is built for learning and demonstration purposes. It is not a real clinical tool.

## Features

- Converts transcripts into structured SOAP notes.
- Uses Pydantic schema-constrained output.
- Uses few-shot prompting for consistent extraction.
- Preserves the distinction between symptoms and diagnoses.
- Uses BM25 keyword search and semantic embeddings.
- Combines retrieval rankings using Reciprocal Rank Fusion (RRF).
- Returns ICD-10-CM candidates with source information.
- Includes validation checks for SOAP notes and ICD-10 results.
- Provides a FastAPI interface.
- Includes automated tests and evaluation scripts.

## Technology Stack

- Python
- FastAPI
- Pydantic
- Ollama
- Qwen 2.5 1.5B
- nomic-embed-text
- rank-bm25
- Pytest
- ICD-10-CM FY2027 dataset from CDC

## Project Structure

```text
MiniScribe/
│
├── app/
│   ├── main.py
│   ├── schemas.py
│   ├── extract.py
│   ├── retrieval.py
│   └── guardrails.py
│
├── data/
│   └── icd10/
│       ├── icd10cm_2027_all.csv
│       └── icd10_subset.csv
│
├── eval/
│   ├── golden_set.jsonl
│   ├── run_eval.py
│   └── semantic_judge.py
│
├── test_extract.py
├── test_guardrails.py
├── build_dataset.py
├── convert_icd10.py
├── DECISIONS.md
├── COST_REPORT.md
└── README.md
```

## Requirements

- Python 3.14
- Ollama
- Qwen 2.5 1.5B model
- nomic-embed-text model

## Installation

Clone the repository:

```bash
git clone https://github.com/mbilalkhan0323-commits/MiniScribe.git
cd MiniScribe
```

Create a virtual environment:

```bash
python -m venv env
```

Activate it on Windows:

```powershell
.\env\Scripts\Activate.ps1
```

Install the required packages:

```bash
pip install fastapi uvicorn ollama pydantic pytest rank-bm25
```

Download the Ollama models:

```bash
ollama pull qwen2.5:1.5b
ollama pull nomic-embed-text
```

## Run the Application

Start the FastAPI server:

```bash
python -m uvicorn app.main:app --reload
```

Open the API documentation:

http://127.0.0.1:8000/docs

Health check:

http://127.0.0.1:8000/health

## API Endpoints

### GET /health

Checks whether the API is running.

### POST /process

Accepts a doctor-patient transcript and returns:

- Structured SOAP note
- ICD-10-CM retrieval candidates
- Source information for retrieved candidates

Example request:

```json
{
  "transcript": "Patient: I have a headache since yesterday. Doctor: Your temperature is normal. Assessment: Mild headache. Plan: Drink water and rest."
}
```

## Testing

Run the SOAP extraction and ICD-10 retrieval tests:

```bash
python -m pytest test_extract.py -v -s
```

Run the guardrails tests:

```bash
python -m pytest test_guardrails.py -v
```

Run all tests:

```bash
python -m pytest -v
```

Run the evaluation:

```bash
python -m eval.run_eval
```

## Evaluation

The project includes a small golden dataset for evaluating SOAP extraction.

Exact-match evaluation is used as the primary automated metric. Human review is needed when two sentences have the same meaning but different wording.

The evaluation dataset is small, so its results should not be treated as clinical accuracy.

## Limitations

- The ICD-10 retrieval dataset is a limited subset of the full FY2027 dataset.
- Retrieval candidates may include irrelevant codes.
- Retrieved codes are not confirmed diagnoses.
- SOAP extraction may omit or misinterpret information.
- The semantic judge has shown unreliable results with the small local model.
- Clinical correctness has not been validated.
- Synthetic data only; no real patient data should be used.

## Safety Notice

MiniScribe is an educational prototype, not a medical device or clinical decision-support system.

All SOAP notes and ICD-10 candidates require appropriate human review. The application must not be used to diagnose or treat patients.

## License

This project is for educational and demonstration purposes.



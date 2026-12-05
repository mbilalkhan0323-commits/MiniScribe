
import csv
import re
from pathlib import Path

import ollama
from rank_bm25 import BM25Okapi


CSV_PATH = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "icd10"
    / "icd10_subset.csv"
)

EMBEDDING_MODEL = "nomic-embed-text"

# Initial semantic relevance cutoff.
# This is a starting value based on our observed test scores,
# not a universal medical-search threshold.
MIN_SEMANTIC_SCORE = 0.55

# Common phrases mapped to searchable medical terminology.
QUERY_ALIASES = {
    "sugar ki bimari": "type 2 diabetes mellitus",
    "sugar disease": "type 2 diabetes mellitus",
    "diabetes": "type 2 diabetes mellitus",
    "high blood pressure": "essential primary hypertension",
    "bp": "essential primary hypertension",
    "sar dard": "headache",
    "khansi": "cough",
    "bukhar": "fever",
    "pet dard": "abdominal pain",
}

def tokenize(text: str) -> list[str]:
    return re.findall(r"[a-z0-9.]+", text.lower())


def normalize_query(query: str) -> str:
    normalized = query.lower().strip()

    if normalized in QUERY_ALIASES:
        return QUERY_ALIASES[normalized]

    return normalized


def load_icd10_data():
    with open(CSV_PATH, "r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        return list(reader)


def cosine_similarity(vector_a, vector_b):
    dot_product = sum(
        a * b for a, b in zip(vector_a, vector_b)
    )

    magnitude_a = sum(a * a for a in vector_a) ** 0.5
    magnitude_b = sum(b * b for b in vector_b) ** 0.5

    if magnitude_a == 0 or magnitude_b == 0:
        return 0.0

    return dot_product / (magnitude_a * magnitude_b)


def build_index():
    records = load_icd10_data()

    if not records:
        return records, None, []

    corpus = [
        tokenize(record["code"] + " " + record["description"])
        for record in records
    ]

    bm25 = BM25Okapi(corpus)

    documents = [
        "search_document: "
        + record["code"]
        + " "
        + record["description"]
        for record in records
    ]

    response = ollama.embed(
        model=EMBEDDING_MODEL,
        input=documents
    )

    return records, bm25, response.embeddings


# Build the index once when this module loads.
RECORDS, BM25_INDEX, DOCUMENT_VECTORS = build_index()


def matches_query_intent(query: str, record: dict) -> bool:
    """
    Reject candidates with a mismatched body part or condition.
    This is a basic safety filter, not clinical code validation.
    """
    query_lower = query.lower()
    description = record["description"].lower()

    # Pain diagnoses must not return fracture codes.
    if "pain" in query_lower and "fracture" in description:
        return False

    # Body-part matching for common pain queries.
    body_parts = {
        "shoulder": ["shoulder", "clavicle"],
        "wrist": ["wrist"],
        "calf": ["calf"],
        "leg": ["leg", "tibia", "fibula"],
        "ankle": ["ankle", "malleolus"],
        "foot": ["foot", "calcaneus"],
        "chest": ["chest"],
        "back": ["back", "lumbar", "vertebrogenic"],
        "head": ["head", "headache"],
        "abdomen": ["abdominal", "abdomen"],
    }

    requested_part = None

    for part in body_parts:
        if part in query_lower:
            requested_part = part
            break

    if requested_part:
        allowed_terms = body_parts[requested_part]

        if not any(term in description for term in allowed_terms):
            return False

    return True

def search_icd10(query: str, top_k: int = 5):
    if not query.strip() or not RECORDS:
        return []

    if BM25_INDEX is None:
        return []

    # 1. Normalize common phrases.
    normalized_query = normalize_query(query)

    # 2. BM25 keyword search.
    query_tokens = tokenize(normalized_query)
    bm25_scores = BM25_INDEX.get_scores(query_tokens)

    # 3. Semantic search.
    query_response = ollama.embed(
        model=EMBEDDING_MODEL,
        input="search_query: " + normalized_query
    )

    query_vector = query_response.embeddings[0]

    semantic_scores = [
        cosine_similarity(query_vector, document_vector)
        for document_vector in DOCUMENT_VECTORS
    ]

    # 4. Keep only relevant candidates.
    candidates = []

    for index, record in enumerate(RECORDS):
        has_keyword_match = bm25_scores[index] > 0
        has_semantic_match = (
            semantic_scores[index] >= MIN_SEMANTIC_SCORE
        )

        if not (has_keyword_match or has_semantic_match):
            continue

        if not matches_query_intent(query, record):
            continue

        candidates.append(index)

    if not candidates:
        return []

    # 5. Rank candidates using Reciprocal Rank Fusion.
    bm25_ranking = sorted(
        candidates,
        key=lambda i: bm25_scores[i],
        reverse=True
    )

    semantic_ranking = sorted(
        candidates,
        key=lambda i: semantic_scores[i],
        reverse=True
    )

    combined_scores = {}

    for rank, index in enumerate(bm25_ranking, start=1):
        if bm25_scores[index] > 0:
            combined_scores[index] = (
                combined_scores.get(index, 0)
                + 1 / (60 + rank)
            )

    for rank, index in enumerate(semantic_ranking, start=1):
        if semantic_scores[index] >= MIN_SEMANTIC_SCORE:
            combined_scores[index] = (
                combined_scores.get(index, 0)
                + 1 / (60 + rank)
            )

    ranked_results = sorted(
        combined_scores.items(),
        key=lambda item: item[1],
        reverse=True
    )

    results = []

    for index, hybrid_score in ranked_results[:top_k]:
        results.append({
            "code": RECORDS[index]["code"],
            "description": RECORDS[index]["description"],
            "source_line": index + 2,
            "code_source": "data/icd10/icd10_subset.csv",
            "bm25_score": float(bm25_scores[index]),
            "semantic_score": float(semantic_scores[index]),
            "hybrid_score": float(hybrid_score)
        })

    return results

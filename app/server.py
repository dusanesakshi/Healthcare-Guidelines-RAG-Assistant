
import re
import json
import faiss
import numpy as np
import logging
import uuid
import time
from fastapi.middleware.cors import CORSMiddleware

from pathlib import Path
from typing import List, Dict, Any

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from .embeddings import embed


ROOT = Path(__file__).resolve().parents[1]
# Logging configuration
LOG_DIR = ROOT / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)

LOG_FILE = LOG_DIR / "app.log"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE, encoding="utf-8"),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger("healthcare_rag")

INDEX_DIR = ROOT / "index"
FAISS_INDEX = INDEX_DIR / "rag_index.faiss"
METADATA_FILE = INDEX_DIR / "rag_metadata.json"

app = FastAPI(
    title="Healthcare Guidelines RAG Assistant",
    description="Evidence-based healthcare guideline retrieval and validation API",
    version="1.0.0",
    telemetry={
        "tracing": False,
        "metrics": False,
        "logs": False
    }
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Load FAISS index and metadata
if not FAISS_INDEX.exists() or not METADATA_FILE.exists():
    raise RuntimeError(
        "FAISS index or metadata not found. "
        "Run python scripts/pipeline.py first."
    )

INDEX = faiss.read_index(str(FAISS_INDEX))

with open(METADATA_FILE, "r", encoding="utf-8") as f:
    META = json.load(f)

if INDEX.ntotal != len(META):
    raise RuntimeError("FAISS index and metadata size mismatch.")



def normalize_token(token):
    token = token.lower()

    # Recommendation-related normalization
    if token in {"recommended", "recommendations", "recommend"}:
        return "recommend"

    # Practice-related normalization
    if token in {"practices", "practice"}:
        return "practice"

    # Hand hygiene action normalization
    if token in {"performed", "performing", "performs", "perform"}:
        return "perform"

    # Basic singular/plural normalization
    if token.endswith("s") and len(token) > 3:
        token = token[:-1]

    return token



def retrieve(question: str, top_k: int = 5):

    if not question.strip():
        return []

    if top_k < 1:
        raise ValueError("top_k must be at least 1.")

    query_vector = embed(question).reshape(1, -1).astype(np.float32)

    # Search all indexed chunks so we can rerank them
    scores, indices = INDEX.search(query_vector, INDEX.ntotal)

    stopwords = {
        "what", "are", "the", "is", "a", "an", "of",
        "for", "in", "on", "to", "and", "when", "how",
          "should", "be", "does", "do", "can", "could"
    }

    query_tokens = {
        normalize_token(t)
        for t in re.findall(r"[a-z0-9]+", question.lower())
        if t not in stopwords
    }

    if not query_tokens:
        return []

    candidates = []

    for vector_score, idx in zip(scores[0], indices[0]):

        if idx < 0:
            continue

        doc = META[int(idx)]

        document_text = (
            doc["title"] + " " +
            doc["section"] + " " +
            doc["text"]
        )

        document_tokens = {
            normalize_token(t)
            for t in re.findall(
                r"[a-z0-9]+", document_text.lower()
            )
        }

        # Lexical relevance
        overlap = len(query_tokens & document_tokens)

        lexical_score = overlap / len(query_tokens)

        # Boost relevant sections when the question asks for recommendations
        section = normalize_token(doc["section"])

        section_boost = 0.0

        if "recommend" in query_tokens and section == "recommend":
            section_boost = 0.25

        # Combine vector similarity and lexical relevance
        normalized_vector_score = (
            float(vector_score) + 1.0
        ) / 2.0

        final_score = (
            0.15 * normalized_vector_score
            + 0.85 * lexical_score
            + section_boost
        )

        candidates.append({
            "score": final_score,
            "vector_score": float(vector_score),
            "path": doc["path"],
            "title": doc["title"],
            "section": doc["section"],
            "text": doc["text"]
        })

    # Highest relevance first
    candidates.sort(
        key=lambda x: x["score"],
        reverse=True
    )

    # Remove exact duplicate passages
    unique_results = []
    seen = set()

    for item in candidates:

        key = " ".join(item["text"].lower().split())

        if key in seen:
            continue

        seen.add(key)
        unique_results.append(item)

        if len(unique_results) >= top_k:
            break

    return unique_results



def coverage(answer_text: str, evidence_text: str) -> float:

    answer_tokens = re.findall(
        r"[a-z0-9]+", answer_text.lower()
    )

    evidence_tokens = set(
        re.findall(r"[a-z0-9]+", evidence_text.lower())
    )

    if not answer_tokens:
        return 0.0

    matched = sum(
        1 for token in answer_tokens
        if token in evidence_tokens
    )

    return matched / len(answer_tokens)



STOPWORDS = {
    "what", "when", "where", "why", "who", "how",
    "is", "are", "was", "were", "the", "a", "an",
    "for", "of", "to", "in", "on", "and", "or",
    "should", "does", "do", "can", "could", "be",
    "with", "during", "from", "it"
}

def question_evidence_coverage(question: str, evidence: str) -> float:
    question_tokens = {
        token for token in re.findall(r"\b[a-z]+\b", question.lower())
        if token not in STOPWORDS
    }

    evidence_tokens = set(
        re.findall(r"\b[a-z]+\b", evidence.lower())
    )

    if not question_tokens:
        return 0.0

    matched = question_tokens.intersection(evidence_tokens)
    return len(matched) / len(question_tokens)


def answer(question: str, passages: List[Dict[str, Any]]):

    fallback = {
        "answer": "I don't know based on the provided guidelines.",
        "citations": [],
        "confidence": 0.0,
        "status": "needs_review"
    }

    if not passages:
        return fallback

    # Combine retrieved evidence
    evidence = "\n".join(p["text"] for p in passages)

    # Check whether the question is actually related to the evidence
    question_coverage = question_evidence_coverage(
        question,
        evidence
    )

    # Reject unrelated questions before generating an answer
    if question_coverage < 0.4:
        return fallback

    # Extract candidate sentences and bullet points
    candidates = []

    for passage in passages:
        for line in passage["text"].splitlines():
            line = line.strip().lstrip("- ").strip()

            if not line:
                continue

            for sentence in re.split(r"(?<=[.!?])\s+", line):
                sentence = sentence.strip()

                if len(sentence.split()) >= 4:
                    candidates.append((sentence, passage))

    if not candidates:
        return fallback

    # Rank candidates using question keyword overlap
    question_tokens = {
        token for token in re.findall(r"[a-z0-9]+", question.lower())
        if token not in STOPWORDS
    }

    def relevance(item):
        sentence, passage = item

        sentence_tokens = set(
            re.findall(r"[a-z0-9]+", sentence.lower())
        )

        overlap = len(question_tokens & sentence_tokens)

        return (
            overlap,
            passage["score"]
        )

    best_sentence, best_passage = max(
        candidates,
        key=relevance
    )

    # Calculate evidence coverage
    answer_confidence = coverage(best_sentence, evidence)

    # Combine answer support and question relevance
    confidence = (
        0.6 * answer_confidence
        + 0.4 * question_coverage
    )

    status = (
        "validated"
        if confidence >= 0.6
        else "needs_review"
    )

    return {
        "answer": best_sentence,
        "citations": [
            {
                "path": best_passage["path"],
                "section": best_passage["section"],
                "score": round(best_passage["score"], 3)
            }
        ],
        "confidence": round(confidence, 3),
        "status": status
    }


class Req(BaseModel):
    question: str = Field(min_length=1)
    top_k: int = Field(default=5, ge=1, le=50)


@app.post("/qa")
def qa(req: Req):

    request_id = str(uuid.uuid4())[:8]
    start_time = time.perf_counter()

    logger.info(
        "[%s] Incoming QA request | question_length=%d | top_k=%d",
        request_id,
        len(req.question),
        req.top_k
    )

    try:
        # Step 1: Retrieve relevant passages
        passages = retrieve(req.question, req.top_k)

        logger.info(
            "[%s] Retrieval completed | passages_found=%d",
            request_id,
            len(passages)
        )

        # Log retrieved document information
        for i, passage in enumerate(passages, start=1):
            logger.info(
                "[%s] Retrieved passage %d | source=%s | section=%s | score=%.3f",
                request_id,
                i,
                passage["path"],
                passage["section"],
                passage["score"]
            )

        # Step 2: Generate and validate answer
        result = answer(req.question, passages)

        logger.info(
            "[%s] Validation completed | confidence=%.3f | status=%s",
            request_id,
            result["confidence"],
            result["status"]
        )

        # Step 3: Log response timing
        duration = time.perf_counter() - start_time

        logger.info(
            "[%s] Request completed | duration=%.3fs",
            request_id,
            duration
        )

        return result

    except ValueError as e:
        logger.warning(
            "[%s] Invalid request | error=%s",
            request_id,
            str(e)
        )
        raise HTTPException(status_code=400, detail=str(e))

    except Exception:
        logger.exception(
            "[%s] Unexpected error during QA request",
            request_id
        )
        raise HTTPException(
            status_code=500,
            detail="An internal error occurred while processing the question."
        )
# Healthcare Guidelines RAG Assistant

**Rapid Query and Validation System**

A Retrieval-Augmented Generation (RAG) application that retrieves
healthcare guideline evidence, generates extractive answers and
evaluates whether the answers are supported by the available evidence.

The application combines a Python FastAPI backend with a React and
TypeScript frontend.

## 1. Project Overview

The Healthcare Guidelines RAG Assistant is designed to help users
retrieve information from a synthetic healthcare guideline corpus.

The system provides: - Guideline document ingestion and indexing. -
Deterministic 256-dimensional embeddings. - FAISS-based similarity
retrieval. - Lexical reranking of retrieved passages. - Extractive
question answering. - Evidence coverage validation. - Confidence-based
response status. - Source citations. - Evaluation scripts and
application logging.

**Important:** This is an educational RAG application using a synthetic
guideline corpus. It is not a clinical decision-support system and must
not replace professional medical judgement.

## 2. Technology Stack

  Layer              Technologies
  ------------------ ------------------------------------------
  Frontend           React, TypeScript, Vite, Axios
  Backend            Python, FastAPI
  Embeddings         Deterministic 256-dimensional embeddings
  Vector search      FAISS
  Validation         Token-level evidence coverage
  Evaluation         Python evaluation scripts, CSV
  Containerization   Docker, Docker Compose

## 3. System Architecture

The application follows this workflow:

1.  Load healthcare guideline documents.
2.  Split documents into smaller passages.
3.  Generate deterministic embeddings.
4.  Store vectors in a FAISS index.
5.  Receive a question through the API.
6.  Retrieve and rerank relevant passages.
7.  Extract an answer from the retrieved evidence.
8.  Calculate evidence coverage.
9.  Return an answer, citations, confidence and validation status.

### Architecture Flow

``` text
React + TypeScript Frontend
          |
          | HTTP POST /qa
          v
        FastAPI
          |
          v
     Query Processing
          |
          v
     FAISS Retrieval
          |
          v
     Lexical Reranking
          |
          v
     Extractive QA
          |
          v
  Evidence Coverage Validator
          |
          v
   Response + Citations
```

## 4. Project Structure

``` text
healthcare_guidelines_rag_kit/
│
├── app/
│   ├── build_index.py
│   ├── embeddings.py
│   └── server.py
│
├── corpus/
│   └── guidelines/
│
├── evaluation/
│   ├── reports/
│   ├── eval_api.py
│   ├── eval_retrieval.py
│   ├── eval_validation.py
│   └── queries.csv
│
├── frontend/
│   ├── src/
│   ├── public/
│   ├── package.json
│   └── vite.config.ts
│
├── index/
│   ├── rag_index.faiss
│   └── rag_metadata.json
│
├── logs/
├── prompts/
├── scripts/
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── README.md
└── RUNBOOK.md
```

## 5. Installation

### Backend setup

Create and activate a Python virtual environment.

``` powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

Install dependencies:

``` powershell
pip install -r requirements.txt
```

### Build the index

``` powershell
python scripts/pipeline.py
```

This prepares the document chunks and builds the retrieval index.

### Frontend setup

``` powershell
cd frontend
npm install
```

Configure the frontend `.env` file:

``` env
VITE_API_URL=http://127.0.0.1:8000
```

## 6. Running the Application

Start the backend from the project root:

``` powershell
uvicorn app.server:app --reload
```

Start the frontend in a separate terminal:

``` powershell
cd frontend
npm run dev
```

Open the frontend at:

`http://localhost:5173`

FastAPI documentation:

`http://127.0.0.1:8000/docs`

## 7. API Reference

### POST /qa

Request:

``` json
{
  "question": "When should hand hygiene be performed?",
  "top_k": 5
}
```

Response structure:

``` json
{
  "answer": "Extracted answer from guideline evidence.",
  "citations": [
    {
      "path": "source_document.md",
      "section": "Recommendations",
      "score": 0.935
    }
  ],
  "confidence": 0.867,
  "status": "validated"
}
```

Possible validation statuses:

-   `validated`
-   `needs_review`

The confidence value represents the application's evidence coverage
score. It is not a calibrated probability of clinical correctness. The
configured validation threshold is 0.6.

## 8. Evaluation

Run the evaluation scripts from the project root. The FastAPI backend
must be running before executing these API-dependent tests.

``` powershell
python evaluation/eval_retrieval.py
python evaluation/eval_validation.py
python evaluation/eval_api.py
```

### Evaluation methodology

-   **Retrieval evaluation:** Tests eight questions against expected
    source filenames and calculates source-based Precision@5 over the
    top five retrieved passages.
-   **Answer validation evaluation:** Tests ten supported, unsupported,
    ambiguous and mixed questions against their expected response
    statuses. It reports status accuracy, mean confidence,
    supported-query mean confidence, supported-query validation pass
    rate at the 0.6 threshold, and low-confidence queries for analyst
    review.
-   **API reliability evaluation:** Tests valid and invalid request
    payloads and checks the expected HTTP status codes.

Retrieval relevance is assessed using expected source filename matching.
This is a document-level evaluation proxy rather than human-judged
semantic relevance.

### Recorded evaluation results

The following results were obtained from the evaluation runs performed
for this project:

  -----------------------------------------------------------------------
  Evaluation                             Result            Project target
  ------------------- ------------------------- -------------------------
  Mean source-based                       0.950                   ≥ 0.650
  Precision@5                                   

  Supported-query                    100% (5/5)                     ≥ 80%
  validation pass                               
  rate                                          

  Validation status                100% (10/10)           Reported metric
  accuracy                                      

  Mean confidence                         0.453           Reported metric
  across all                                    
  validation queries                            

  Mean confidence                         0.907           Reported metric
  across supported                              
  queries                                       

  API reliability                    5/5 passed     All listed tests pass
  tests                                         
  -----------------------------------------------------------------------

The validation evaluation identified five queries below the 0.6
confidence threshold. They were correctly returned as `needs_review`:

1.  What is the capital of Japan?
2.  What is the current stock price of NVIDIA?
3.  What are the symptoms and treatment of diabetes?
4.  Tell me about health.
5.  When should hand hygiene be performed and what antibiotic dosage
    should I take?

The validation pass rate is calculated over the five test questions
expected to be supported by the corpus. Correctly abstaining on
unsupported questions contributes to validation status accuracy, not to
the supported-query pass-rate denominator.

The reported confidence is a heuristic evidence-coverage score, not a
calibrated probability of correctness.

## 9. Docker Deployment

Build the Docker image:

``` powershell
docker compose build
```

Start the backend container:

``` powershell
docker compose up
```

Access the API documentation:

`http://localhost:8000/docs`

Stop the container:

``` powershell
docker compose down
```

Docker build and runtime verification should be completed in the target
environment before treating container deployment as verified.

## 10. Logging

Application logs are written to:

``` text
logs/app.log
```

The logs capture request processing, retrieval information, validation
results, timing and application errors.

Sensitive question content should not be unnecessarily stored in
application logs.

## 11. Limitations

-   The guideline corpus is synthetic and is not an approved clinical
    knowledge source.
-   Deterministic hash-based embeddings do not provide the semantic
    quality of trained embedding models.
-   Lexical reranking is heuristic.
-   Extractive QA is limited to retrieved passages.
-   Token coverage is not a guarantee of factual correctness.
-   Confidence is not a calibrated probability.
-   Evaluation filename matching is not equivalent to expert relevance
    assessment.
-   The current corpus ingestion and indexing workflow is based on the
    supplied Markdown guideline files; PDF extraction, OCR and
    image/diagram interpretation are not established capabilities of
    this implementation.

## 12. Future Improvements

-   Integrate approved and version-controlled healthcare guidelines.
-   Introduce stronger semantic embedding models.
-   Improve reranking and retrieval evaluation.
-   Add expert-reviewed answer validation.
-   Improve confidence calibration.
-   Add authentication and access control.
-   Add monitoring and production deployment infrastructure.

## 13. Conclusion

The project demonstrates an end-to-end healthcare guideline retrieval
and validation workflow using deterministic embeddings, FAISS, FastAPI
and React with TypeScript.

Its primary objective is to retrieve supporting evidence, produce
traceable answers and flag responses that require further review.

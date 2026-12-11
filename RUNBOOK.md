# Healthcare Guidelines RAG Assistant --- RUNBOOK

This document explains how to install, execute, evaluate and
troubleshoot the Healthcare Guidelines RAG Assistant.

## 1. Prerequisites

-   Python 3.11 recommended
-   Node.js and npm
-   Git
-   Docker Desktop (for container execution)
-   Windows PowerShell or a compatible terminal

## 2. Backend Installation

Open PowerShell at the project root.

Create the virtual environment:

``` powershell
python -m venv venv
```

Activate it:

``` powershell
.\venv\Scripts\Activate.ps1
```

Install Python dependencies:

``` powershell
pip install -r requirements.txt
```

## 3. Build or Rebuild the FAISS Index

The project uses the synthetic Markdown guideline files stored in
`corpus/guidelines/`.

From the project root, run:

``` powershell
python scripts/pipeline.py
```

The pipeline reads the supported corpus files, creates document chunks
and rebuilds the retrieval index.

Verify that the generated index files exist:

``` text
index/
├── rag_index.faiss
└── rag_metadata.json
```

The indexing process should report the number of loaded chunks and the
embedding dimensions.

Rebuild the index whenever you add, remove or modify guideline Markdown
files. The index and metadata must be generated together from the same
corpus version.

## 4. Start the Backend

From the project root, with the virtual environment activated, run:

``` powershell
uvicorn app.server:app --reload
```

Expected local API address:

`http://127.0.0.1:8000`

Open API documentation:

`http://127.0.0.1:8000/docs`

Keep this terminal running while using the frontend or running
API-dependent evaluation scripts.

## 5. Start the Frontend

Open a second PowerShell terminal.

Navigate to the frontend:

``` powershell
cd frontend
```

Install packages if necessary:

``` powershell
npm install
```

Verify that the frontend `.env` file contains:

``` env
VITE_API_URL=http://127.0.0.1:8000
```

Start Vite:

``` powershell
npm run dev
```

Open:

`http://localhost:5173`

## 6. Test the Application

Try these questions in the frontend.

**Supported questions**

-   When should hand hygiene be performed?
-   How should PPE be selected for exposure risk?
-   What is the hierarchy of clinical evidence?
-   What is shared decision making?

**Unsupported questions**

-   What is the capital of Japan?
-   What is the current stock price of NVIDIA?

Verify that: - Answers are displayed. - Citations are present when
returned by the API. - Confidence is displayed. - Validation status is
visible. - Unsupported questions are not incorrectly marked as
validated.

## 7. Run Evaluation Scripts

Make sure the backend is running before executing the API-dependent
evaluations.

Run each evaluation from the project root in a separate terminal:

``` powershell
python evaluation/eval_retrieval.py
python evaluation/eval_validation.py
python evaluation/eval_api.py
```

### Recorded evaluation results

The following results were obtained during the project's evaluation
runs:

  ------------------------------------------------------------------------
  Evaluation                         Recorded result Requirement /
                                                     interpretation
  --------------------- ---------------------------- ---------------------
  Retrieval: mean           0.950 across 8 questions Target ≥ 0.650 ---
  source-based                                       achieved
  Precision@5                                        

  Validation:                             100% (5/5) Target ≥ 80% ---
  supported-query pass                               achieved
  rate                                               

  Validation:                           100% (10/10) All expected statuses
  expected-status                                    matched
  accuracy                                           

  Mean confidence                              0.453 Reported metric
  across all validation                              
  queries                                            

  Mean confidence                              0.907 Reported metric
  across supported                                   
  validation queries                                 

  API reliability                   5/5 tests passed All five tested HTTP
                                                     status expectations
                                                     matched
  ------------------------------------------------------------------------

The validation evaluation also identified five queries below the 0.6
confidence threshold. They were returned as `needs_review`:

1.  What is the capital of Japan?
2.  What is the current stock price of NVIDIA?
3.  What are the symptoms and treatment of diabetes?
4.  Tell me about health.
5.  When should hand hygiene be performed and what antibiotic dosage
    should I take?

The supported-query validation pass rate uses the five questions
expected to be supported by the corpus as its denominator. Correct
abstentions on unsupported questions are reflected in expected-status
accuracy, not in the supported-query pass-rate denominator.

The retrieval evaluation uses expected source filename matching as a
document-level relevance proxy. It is not a human-judged semantic
relevance assessment.

The confidence value is a heuristic evidence-coverage score, not a
calibrated probability of correctness.

## 8. Updating the Guideline Corpus

The current project corpus consists of synthetic Markdown (`.md`)
guideline documents. The current indexing workflow is built for this
Markdown corpus; PDF extraction, OCR and image/diagram interpretation
are not part of the verified implementation.

To update the project corpus:

1.  Place the new or revised Markdown guideline files in
    `corpus/guidelines/`.

2.  Keep the documents organized with the heading structure expected by
    the index-building code.

3.  Run the indexing pipeline again:

    ``` powershell
    python scripts/pipeline.py
    ```

4.  Confirm that indexing completes and that the FAISS index and
    metadata are regenerated.

5.  Restart the backend so it loads the newly generated index.

6.  Run the retrieval and validation evaluations again to check the
    updated corpus.

### Replacing the synthetic corpus with an approved repository

For a future deployment, the synthetic corpus would need to be replaced
with an organization-approved, access-controlled and version-controlled
repository of authoritative guidelines.

The organization would need to provide the approved document source and
the permitted method of access. The current project does not implement a
connection to an internal document gateway, authentication to such a
gateway, or automated synchronization with an external repository.

If the approved repository can provide documents in the Markdown format
supported by the current indexer, those documents can be placed in the
corpus location and indexed using the existing pipeline. If the
repository provides other formats, a suitable extraction and
normalization process would need to be implemented and tested before
those files can be indexed.

After any corpus update, rebuild the index and validate retrieval and
answer behaviour before making the updated corpus available to users. Do
not use synthetic project results as evidence that real clinical
guideline content has been validated.

## 9. Docker Execution

Ensure Docker Desktop is running.

Build:

``` powershell
docker compose build
```

Start:

``` powershell
docker compose up
```

Verify the API:

`http://localhost:8000/docs`

Stop:

``` powershell
docker compose down
```

Complete and record a successful Docker build and runtime test in the
target environment before treating container deployment as verified.

## 10. Troubleshooting

### Backend connection refused

Check that Uvicorn is running from the project root with the virtual
environment activated:

``` powershell
uvicorn app.server:app --reload
```

### Frontend cannot connect to backend

Verify:

-   Backend is running on port 8000.
-   Frontend `.env` contains the correct API URL.
-   FastAPI CORS permits the Vite development origin.
-   Restart Vite after changing `.env`.

### FAISS index missing

Run the indexing pipeline:

``` powershell
python scripts/pipeline.py
```

### Python dependency error

Activate the virtual environment and reinstall dependencies:

``` powershell
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### Frontend build error

From the frontend directory:

``` powershell
npm install
npm run build
```

### Docker build error

Check Docker Desktop, Dockerfile, `.dockerignore`, dependency
installation and the index files copied into the image.

## 11. Shutdown

Stop the frontend using:

``` text
Ctrl + C
```

Stop Uvicorn using:

``` text
Ctrl + C
```

Stop Docker containers using:

``` powershell
docker compose down
```

## 12. Operational Notes

-   Rebuild the index after changing the guideline corpus.
-   Keep the FAISS index and metadata synchronized.
-   Keep the API response schema consistent.
-   Review logs in `logs/app.log`.
-   Do not treat the application's output as clinical advice.
-   Use approved, version-controlled guidelines before any real clinical
    deployment.
-   The current application and evaluation results are based on the
    synthetic project corpus and test questions.

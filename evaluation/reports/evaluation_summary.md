# Healthcare Guidelines RAG Assistant

## Evaluation Summary Report

**Project:** Rapid Query and Validation System\
**Evaluation status:** Completed\
**Evaluation corpus:** Synthetic healthcare guideline Markdown
documents\
**Validation confidence threshold:** 0.6

## 1. Evaluation Objectives

The evaluation checks whether the system: - Retrieves passages from
expected guideline source documents. - Validates answers when sufficient
supporting evidence is available. - Returns `needs_review` for
unsupported, ambiguous or mixed questions. - Enforces the API request
schema and expected HTTP responses.

## 2. Retrieval Evaluation

**Test file:** `evaluation/eval_retrieval.py`\
**Test dataset:** `evaluation/queries.csv`\
**Number of test questions:** 8\
**Top K:** 5\
**Project target:** Mean Precision@5 ≥ 0.65

  Test question                                        Relevant passages   Precision@5
  -------------------------------------------------- ------------------- -------------
  When should hand hygiene be performed?                             5/5          1.00
  How should PPE be selected for exposure risk?                      5/5          1.00
  What counts as high-touch surfaces for cleaning?                   4/5          0.80
  What is the hierarchy of clinical evidence?                        5/5          1.00
  What is shared decision making?                                    5/5          1.00
  When should symptomatic staff return to work?                      5/5          1.00
  How should cold chain be managed in vaccination?                   5/5          1.00
  What measures during respiratory seasons?                          4/5          0.80

**Mean Precision@5: 0.950**\
**Target: 0.650**\
**Result: TARGET ACHIEVED**

### Retrieval methodology and interpretation

The evaluation compares each retrieved passage's source filename with
the expected source label in `queries.csv`. The reported Precision@5 is
therefore a source-filename-based relevance measure. It is a
document-level evaluation proxy and is not a human-judged assessment of
semantic relevance.

## 3. Answer Validation Evaluation

**Test file:** `evaluation/eval_validation.py`\
**Number of test questions:** 10\
**Confidence threshold:** 0.6\
**Project target:** Validation pass rate ≥ 80%

  Test category                            Test cases   Correct expected statuses
  -------------------------------------- ------------ ---------------------------
  Supported healthcare questions                    5                           5
  Unsupported questions                             3                           3
  Ambiguous question                                1                           1
  Partially supported / mixed question              1                           1
  **Total**                                    **10**                      **10**

### Confidence results

  Metric                                                 Result
  ---------------------------------------------- --------------
  Mean confidence across all 10 questions                 0.453
  Mean confidence across 5 supported questions            0.907
  Expected-status accuracy                         100% (10/10)
  Supported-query validation pass rate               100% (5/5)
  Required supported-query pass rate                      ≥ 80%

**Result: TARGET ACHIEVED**

The supported-query validation pass rate uses the five questions
expected to be supported by the corpus as its denominator. Correctly
returning `needs_review` for unsupported or ambiguous questions
contributes to expected-status accuracy, not to the supported-query
pass-rate denominator.

The backend calculates confidence using answer evidence coverage and
question evidence coverage:

`confidence = 0.6 × answer_coverage + 0.4 × question_coverage`

The API returns `validated` when confidence is at least 0.6; otherwise,
it returns `needs_review`.

The confidence value is a heuristic evidence-coverage score. It is not a
calibrated probability of correctness or a guarantee of clinical safety.

### Low-confidence queries for analyst review

The following five questions returned confidence 0.000 and status
`needs_review`:

1.  What is the capital of Japan?
2.  What is the current stock price of NVIDIA?
3.  What are the symptoms and treatment of diabetes?
4.  Tell me about health.
5.  When should hand hygiene be performed and what antibiotic dosage
    should I take?

These cases demonstrate that the system abstained rather than returning
a validated answer for questions outside, or not fully supported by, the
available evidence.

## 4. API Reliability Evaluation

**Test file:** `evaluation/eval_api.py`\
**Number of test cases:** 5

  Test                              Expected HTTP status   Actual HTTP status Result
  ------------------------------- ---------------------- -------------------- --------
  Valid request                                      200                  200 PASS
  Empty question                                     422                  422 PASS
  Invalid `top_k` --- zero                           422                  422 PASS
  Invalid `top_k` --- too large                      422                  422 PASS
  Missing question                                   422                  422 PASS

**API reliability tests passed: 5/5 (100%)**

These tests verify the expected HTTP status codes for the listed request
scenarios. They do not constitute load, stress, security or production
availability testing.

## 5. Overall Results Against Project Success Criteria

  ------------------------------------------------------------------------
  Success criterion                  Recorded result Outcome
  --------------------- ---------------------------- ---------------------
  Deterministic              Implemented in project; Meets recorded
  indexing with no         indexing run reported 345 implementation check
  external API            chunks and 256-dimensional 
  dependency                              embeddings 

  Precision@5 ≥ 0.65                           0.950 Achieved

  Validation pass rate           100% (5/5 supported Achieved
  ≥ 80% at threshold                      questions) 
  0.6                                                

  Stable REST API with   Five API request validation Tested for listed
  structured response    tests passed; `/qa` returns scenarios
                                  answer, citations, 
                               confidence and status 
  ------------------------------------------------------------------------

The indexing result recorded during project development was 345 chunks
with 256-dimensional embeddings. The indexing implementation is
deterministic and does not require an external embedding API.

## 6. Conclusion

The recorded evaluation runs achieved the stated retrieval and
supported-query validation thresholds. All ten validation test cases
returned their expected statuses, and all five API reliability test
scenarios returned their expected HTTP status codes.

The results apply to the project's synthetic guideline corpus and the
listed test questions. They do not establish clinical accuracy, expert
approval, production readiness, load capacity or performance on a real
healthcare guideline repository.

## 7. Reproduction

From the project root, start the FastAPI backend in one terminal:

``` powershell
uvicorn app.server:app --reload
```

Keep the backend running. In a second terminal, execute:

``` powershell
python evaluation/eval_retrieval.py
python evaluation/eval_validation.py
python evaluation/eval_api.py
```

The evaluation scripts use the local API at `http://127.0.0.1:8000/qa`.
Ensure the index has been built before starting the backend.

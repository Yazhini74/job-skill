# Test Log

## Portfolio verification run

- **Date:** 2026-12-17
- **Working directory:** `4-ai-mini-project/`
- **Command:** `python -m unittest discover -s tests -v`
- **Result:** 18 tests ran; 18 passed; 0 failed.
- **Coverage observed:** CSV loading and validation; JSON parsing and required response structure; request field limits; known alias normalization; case-insensitive, word-boundary evidence matching; rejection of unsupported suggestions; and a mocked extraction over 10 synthetic postings.
- **Model calls:** None. Groq is mocked in the local tests.

## Application startup check

- **Command:** `python -m streamlit run app.py --server.headless true --server.port 8511`
- **Result:** Streamlit started and printed the local URL `http://localhost:8511`.
- **Health request:** `http://localhost:8511/_stcore/health` did not return within the restricted execution environment; the request timed out. The app process was stopped after the check. Record this as a startup check, not a successful HTTP health check.
- **File location:** `app.py`, `prompts/`, `data/`, and `tests/` are already together in this portfolio folder. No source files were moved during this update.

## Recorded prompt comparison (prior run)

The repository already contained this dated record before the portfolio documentation update. It is retained as previously recorded evidence and was not re-run for this update.

- **Date recorded:** 2026-12-17
- **Command:** `python tests/evaluate_prompts.py`
- **Model:** `openai/gpt-oss-20b`
- **Data:** same 10 synthetic descriptions for both prompts
- **Before (baseline prompt):** 15 true positives, 3 false positives, 2 false negatives; precision 0.833, recall 0.882, F1 0.857; 0 source-text rejections.
- **After (revised prompt):** 17 true positives, 1 false positive, 0 false negatives; precision 0.944, recall 1.000, F1 0.971; 0 source-text rejections.
- **Limit:** One run on a small synthetic set does not predict performance on other postings. The metrics evaluate model output before the app's source-text guard; local mocked tests separately verify that unsupported suggestions are rejected.

## Failure observations

- The 10-case mock deliberately adds Kubernetes for T08, whose description names no skill. Python rejects it: 1 rejected suggestion, 0 failed batches.
- An earlier observed dashboard session showed 3 batch errors. That was not reproduced by the local unit tests. Investigate the batch error messages before relying on that session's full-data counts.
- In this portfolio verification, Streamlit startup succeeded but the health request timed out. This differs from an earlier test note that reported an HTTP 200 health result; only the current attempt is described above.

## Other existing checks

Prior repository notes record a successful compile check and other Git/configuration checks. They were not re-run for this documentation update and should not be read as results from the portfolio verification run.

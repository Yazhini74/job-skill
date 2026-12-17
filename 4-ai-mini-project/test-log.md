# Test Log

## Local checks

- **Date:** 2026-12-17
- **Command:** `python -m unittest discover -s tests -v`
- **Result:** 18 tests ran; 18 passed, 0 failed.
- **Coverage:** CSV loading and validation; JSON parsing; required model response shape; safe request fields; skill alias normalization; case-insensitive, word-boundary evidence matching; rejection of unsupported skills; and a mocked extraction run over 10 synthetic postings. The 10 cases include a short description, bullet-list descriptions, synonym variants, and one hallucinated Kubernetes suggestion. Python rejected that suggestion (1 rejected, no batch failures).
- **Model calls:** None. The Groq client is mocked in these tests, so these results verify Python behavior and do not claim model extraction accuracy.

## Other checks

- **Command:** `python -m compileall -q app.py tests`
- **Result:** Passed.
- **Streamlit smoke check:** Started the app locally and requested `http://localhost:8501/_stcore/health`.
- **Result:** HTTP 200, body `ok`.
- **Missing-key lookup:** Confirmed the app reports no key as configured when the environment variable is empty and no Streamlit secret is set. No key value was printed.
- **Git checks:** `git diff --check` passed. `.env` and `.streamlit/secrets.toml` are ignored. `git push --dry-run origin main` succeeded and reported that `main` would be a new remote branch; no push was made.

## Prompt comparison

- The system prompt was revised once. It now defines categories, exclusions, ambiguous abbreviations, and a complete JSON response shape.
- **Command:** `python tests/evaluate_prompts.py`
- **Run:** 2026-12-17, model `openai/gpt-oss-20b`; two live requests using the same 10 synthetic descriptions.
- **Before (original prompt):** 15 true positives, 3 false positives, 2 false negatives; precision 0.833, recall 0.882, F1 0.857; 0 source-text rejections.
- **After (revised prompt):** 17 true positives, 1 false positive, 0 false negatives; precision 0.944, recall 1.000, F1 0.971; 0 source-text rejections.
- These are actual results from one model run and this small synthetic set, not a guarantee of accuracy on other postings. Local Python tests remain mocked and are not model-quality evidence.

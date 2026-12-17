# AI coding example: verify model suggestions

## AI-generated code example

The snippet below is an AI-generated illustration based on the verification logic already present in `4-ai-mini-project/app.py`.

A language model can suggest a skill that is not in the job posting. The following guard is adapted from the extraction loop in `4-ai-mini-project/app.py`:

```python
valid, evidence = verify_skill(skill["name"], job["description"])
if not valid:
    rejected += 1
    continue

output.append(
    {
        "job_id": job["job_id"],
        "skill": skill["name"],
        "evidence": evidence,
    }
)
```

`verify_skill` checks the skill name and known aliases against the original description using case-insensitive word-boundary matching. The full app also stores the role, company, and category in its output row.

## Bug reproduced and fixed

**Problem:** A model response can include a plausible but unsupported skill. If the application trusts the response, the dashboard can show a skill that the employer never mentioned.

**How it was identified:** A deterministic test supplies `Kubernetes` as a mocked model suggestion for a description that does not contain Kubernetes. The test checks that the skill is not included in extracted results and that the rejection count increases. This is a reproduced test failure mode; it is not a claim that a live Groq response produced that exact error.

**Correction:** The app checks every suggestion against its source description before adding it to the output. A rejected item increments a visible counter and is skipped. Accepted items retain the matched phrase as evidence.

**Measured verification:** `test_hallucinated_skill_is_rejected` passed, and the 10-case mocked extraction test passed with 1 unsupported skill rejected and 0 batch failures. All 18 local tests passed in the portfolio verification run.

## What the fix does not prove

A source-text match does not prove a skill is important, correctly categorized, or truly required. It only confirms there is textual evidence. Prompt quality and human review still matter. The mocked tests do not measure live model accuracy.

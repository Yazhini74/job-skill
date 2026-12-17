<<<<<<< Updated upstream
# AI for Productivity

## 1. AI-Generated Summary

Generative AI helps users automate tasks such as content
generation, data analysis, summarization and coding.
The Job Posting Skill Extractor uses AI to identify required
skills from job descriptions and helps students prioritize
their learning based on job market requirements.

### Verification
Checked that the summary reflects the project objective.

---

## 2. AI-Generated Professional Email

**Subject: Submission of Generative AI Mini-Project**

Dear Sir/Madam,

I am submitting my Generative AI mini-project titled
"Job Posting Skill Extractor" along with my AI portfolio.

The project demonstrates skill extraction, data analysis,
prompt engineering and responsible AI practices.

Kindly review my submission.

Thank you.

Regards,
B. Yazhini

### Verification
Checked the project title, purpose, grammar and professional tone.

---

## 3. AI-Generated Presentation Outline

### Slide 1 - Introduction
- Project title
- Student details

### Slide 2 - Problem Statement
- Difficulty identifying in-demand job skills

### Slide 3 - Objectives
- Extract and analyze required skills

### Slide 4 - Technologies
- Python, Streamlit, Groq API and Pandas

### Slide 5 - Workflow
- CSV upload, skill extraction, validation and visualization

### Slide 6 - Testing
- Test cases, prompt improvement and responsible AI

### Slide 7 - Conclusion
- Benefits and learning outcomes

### Verification
Checked that the outline covers the project's objectives,
implementation and testing requirements.
=======
# AI-assisted productivity samples

## 1. Project summary

**AI-generated summary**

The Job Posting Skill Extractor is a Streamlit project that studies skills named in job postings. Its sample file contains 80 postings: 20 each for Data Analyst, Frontend Developer, ML Engineer, and Cloud Support Engineer. The app sends job IDs and descriptions to a Groq language model in small batches, then uses Python to check suggestions against the source descriptions. It can group verified skills by role and export results as CSV. In the recorded local run, all 18 unit tests passed. The live prompt comparison in the existing log improved F1 from 0.857 to 0.971 on 10 synthetic examples, but the set is small and the comparison was run once.

**Verification notes:** The row count, role counts, and column names were read from `4-ai-mini-project/data/job_postings.csv`. The test count comes from the local `unittest` run for this portfolio update. Prompt metrics are copied from the prior run recorded in `4-ai-mini-project/test-log.md` and were not re-run. The summary does not claim that the app's model results are always accurate.

## 2. Professional email draft

**Subject:** Generative AI portfolio submission

Dear [Instructor Name],

I am sharing my Generative AI portfolio for the B.E. Computer Science and Engineering course. It includes prompt examples, an AI coding example, productivity samples, a review of my Job Posting Skill Extractor, and a reflection draft.

The project uses a Groq language model to suggest skills from job descriptions and Python checks each suggestion against its source text. I also included the local test results and noted which results came from mocked tests versus a prior live prompt comparison.

Thank you for reviewing my work. Please let me know if I should make any changes.

Regards,

B. Yazhini

**Verification notes:** This is an unsent template. Replace `[Instructor Name]` and confirm that the listed deliverables match your final submission. It makes no claim that the instructor has received or approved the work.

## 3. Presentation outline

### Slide 1 — Project and goal
- Job Posting Skill Extractor
- Goal: summarize skills employers mention across job descriptions

### Slide 2 — Input data
- CSV with six required columns
- 80 sample postings across four roles, 20 per role
- The app checks required values and duplicate IDs

### Slide 3 — AI workflow
- Send each batch's job IDs and descriptions to the Groq model
- Ask for technical and soft skills in a fixed JSON format
- Treat job descriptions as source data, not instructions

### Slide 4 — Verification and results
- Normalize a small list of known aliases
- Match suggestions against the original description
- Reject unsupported suggestions and keep evidence for accepted ones
- 18 local unit tests passed; tests use mocked model responses

### Slide 5 — Prompt improvement
- Recorded 10-example comparison: F1 0.857 before and 0.971 after
- One run on a small synthetic set; not a general accuracy claim

### Slide 6 — Limits and next steps
- LLM output can be wrong or incomplete
- Earlier observed dashboard state included three batch errors; investigate these before treating a full run as complete
- Test more varied postings, review failures, and confirm the final app in a browser

**Verification notes:** Counts and workflow were checked against the CSV and app source. The test and prompt figures are documented in `4-ai-mini-project/test-log.md`. The three batch errors are an observation from an earlier app session, not from the local test run in this portfolio update. This outline has not been presented.
>>>>>>> Stashed changes

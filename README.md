<<<<<<< Updated upstream
# Generative AI Portfolio

## About Me

- **Name:** B. Yazhini
- **Course:** B.E. Computer Science and Engineering
- **Institution:** Sathyabama Institute of Science and Technology
- **Programme:** T.I.M.E. Generative AI Placement Training

## Skills Learned

- Prompt Engineering
- Python Programming
- Generative AI and Large Language Models
- Groq API Integration
- Streamlit Application Development
- Pandas and Data Analysis
- AI Response Validation
- Git and GitHub
- Responsible AI

## Portfolio Contents

1. [Prompt Templates](./1-prompt-templates/)
2. [AI Coding](./2-ai-coding/)
3. [Productivity](./3-productivity/)
4. [AI Mini-Project](./4-ai-mini-project/)
5. [Reflection](./5-reflection.md)

## Mini-Project

### Job Posting Skill Extractor

An AI-powered application that extracts technical and soft skills
from job descriptions, identifies frequently required skills,
and helps students understand industry demands.

## Technologies Used

Python, Streamlit, Pandas, Groq API and GitHub.
=======
# Generative AI Student Portfolio

**Student:** B. Yazhini

**Course:** B.E. Computer Science and Engineering

## Skills learned (draft based on project evidence)

The repository provides evidence of practice with Python, Streamlit, Pandas, prompt design, calling an LLM API, CSV validation, JSON parsing, source-text verification, unit testing with mocks, simple prompt evaluation, and Git. Please adjust this list to match what you personally learned.

## Project overview

The Job Posting Skill Extractor is a Streamlit app that reads job postings from a CSV, asks a Groq-hosted language model to identify technical and soft skills, checks each suggestion against the original description, and summarizes skill demand by role. The sample CSV has 80 rows across four roles. The app code, prompt, sample data, and tests are kept together in `4-ai-mini-project/` so the project can be run from that folder.

The model can make mistakes. Python checks the returned JSON and rejects a suggested skill when its name or a known alias is not found in the source description. The local tests use mocked model responses and do not measure live model accuracy.

## Portfolio folders

- [1. Prompt templates](1-prompt-templates/prompts.md) — five weak and improved prompt examples with measured evidence and notes about what each measurement means.
- [2. AI coding](2-ai-coding/coding.md) — a code example, a reproduced hallucination failure, and the source-text verification fix.
- [3. Productivity](3-productivity/productivity.md) — a project summary, a professional email draft, and a presentation outline, each with verification notes.
- [4. AI mini project](4-ai-mini-project/README.md) — requirements review, sample input/output, workflow, tests, observations, prompt comparison, and run instructions.
- [5. Reflection](5-reflection.md) — a draft reflection based on repository evidence; personalize it before submission.

## Evidence at a glance

- 80 sample job postings, evenly divided among four roles (20 each).
- 18 local unit tests passed in the verification run recorded for this portfolio.
- A prior test log records one 10-posting prompt comparison: F1 changed from 0.857 to 0.971 after revision. It is a single small synthetic evaluation and should not be treated as a general accuracy guarantee.
- A Streamlit launch from `4-ai-mini-project/` printed its local URL. The HTTP health request from the restricted execution environment timed out, so this portfolio does not claim a successful health-endpoint check for that run.

## Run the project

Follow the setup steps in [the mini-project README](4-ai-mini-project/README.md). Do not put an API key in source code or commit a `.env` file. The repository's `.env.example` contains a placeholder only.
>>>>>>> Stashed changes

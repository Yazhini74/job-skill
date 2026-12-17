"""Streamlit app for extracting and verifying skills in job postings."""

from __future__ import annotations

import hashlib
import json
import os
import re
from pathlib import Path
from typing import Any

import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from groq import APIConnectionError, APIStatusError, Groq, RateLimitError

load_dotenv()

REQUIRED_COLUMNS = ["job_id", "company", "role", "location", "experience", "description"]
OUTPUT_COLUMNS = ["job_id", "company", "role", "skill", "category", "evidence"]
DEFAULT_MODEL = "openai/gpt-oss-20b"
BATCH_SIZE = 5
MAX_DESCRIPTION_CHARS = 8_000
PROMPT_PATH = Path(__file__).parent / "prompts" / "extract_skills.md"

SKILL_SYNONYMS: dict[str, list[str]] = {
    "JavaScript": ["javascript", "js"],
    "Machine Learning": ["machine learning", "ml"],
    "Artificial Intelligence": ["artificial intelligence", "ai"],
    "Natural Language Processing": ["natural language processing", "nlp"],
    "Microsoft Excel": ["microsoft excel", "ms excel", "excel"],
    "Power BI": ["power bi", "powerbi"],
    "Amazon Web Services": ["amazon web services", "aws"],
    "Google Cloud Platform": ["google cloud platform", "gcp"],
    "Microsoft Azure": ["microsoft azure", "azure"],
    "C++": ["c++", "cpp"],
    "C#": ["c#", "c sharp"],
    "Communication": ["communication", "communicating", "verbal communication", "written communication"],
    "Problem Solving": ["problem solving", "problem-solving", "troubleshooting"],
    "Teamwork": ["teamwork", "team work", "collaboration", "collaborative"],
    "Time Management": ["time management", "time-management", "prioritization", "prioritisation"],
    "Attention to Detail": ["attention to detail", "detail-oriented", "detail oriented"],
}


def get_api_key() -> str | None:
    """Read the Groq key from the environment or Streamlit secrets."""
    environment_key = os.getenv("GROQ_API_KEY")
    if environment_key:
        return environment_key
    try:
        return st.secrets.get("GROQ_API_KEY")
    except FileNotFoundError:
        return None


def normalize_skill(value: str) -> str:
    """Map known aliases to canonical skill names."""
    normalized = re.sub(r"\s+", " ", value.strip())
    folded = normalized.casefold()
    for canonical, aliases in SKILL_SYNONYMS.items():
        if folded == canonical.casefold() or folded in {alias.casefold() for alias in aliases}:
            return canonical
    return normalized[:1].upper() + normalized[1:]


def _contains_phrase(description: str, phrase: str) -> bool:
    """Match a phrase without accepting it inside a longer word."""
    escaped = re.escape(phrase.strip())
    return re.search(rf"(?<!\w){escaped}(?!\w)", description, flags=re.IGNORECASE) is not None


def verify_skill(skill: str, description: str) -> tuple[bool, str]:
    """Return whether a skill or one of its explicit aliases occurs in the source."""
    canonical = normalize_skill(skill)
    for candidate in [canonical, *SKILL_SYNONYMS.get(canonical, [])]:
        if _contains_phrase(description, candidate):
            return True, candidate
    return False, ""


def _response_json(text: str) -> dict[str, Any]:
    """Parse a JSON object, including a fenced JSON response."""
    cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", text.strip(), flags=re.IGNORECASE)
    start, end = cleaned.find("{"), cleaned.rfind("}")
    if start < 0 or end < start:
        raise ValueError("The model response did not contain a JSON object.")
    result = json.loads(cleaned[start : end + 1])
    if not isinstance(result, dict):
        raise ValueError("The model response must be a JSON object.")
    return result


def load_extraction_prompt() -> str:
    """Read the maintained extraction instructions from the prompts folder."""
    prompt = PROMPT_PATH.read_text(encoding="utf-8")
    marker = "## System prompt\n\n"
    if marker not in prompt:
        raise ValueError(f"The system prompt section is missing from {PROMPT_PATH}.")
    return prompt.split(marker, maxsplit=1)[1].split("\n## ", maxsplit=1)[0].strip()


def extract_batch(
    client: Groq,
    model: str,
    rows: list[dict[str, str]],
    system_prompt: str | None = None,
) -> dict[str, list[dict[str, str]]]:
    """Extract skills from a small batch, sending only IDs and descriptions."""
    payload = [
        {"job_id": row["job_id"], "description": row["description"][:MAX_DESCRIPTION_CHARS]}
        for row in rows
    ]
    completion = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system_prompt or load_extraction_prompt()},
            {"role": "user", "content": json.dumps(payload, ensure_ascii=False)},
        ],
        temperature=0,
        response_format={"type": "json_object"},
    )
    content = completion.choices[0].message.content or ""
    parsed = _response_json(content)
    jobs = parsed.get("jobs")
    if not isinstance(jobs, list):
        raise ValueError("The JSON response is missing the jobs array.")

    expected_ids = {row["job_id"] for row in rows}
    extracted: dict[str, list[dict[str, str]]] = {job_id: [] for job_id in expected_ids}
    for job in jobs:
        if not isinstance(job, dict):
            continue
        job_id = str(job.get("job_id", ""))
        if job_id not in expected_ids or not isinstance(job.get("skills"), list):
            continue
        for item in job["skills"]:
            if not isinstance(item, dict) or not isinstance(item.get("name"), str):
                continue
            category = str(item.get("category", "")).strip().casefold()
            name = normalize_skill(item["name"])
            if category in {"technical", "soft"} and name:
                extracted[job_id].append({"name": name, "category": category})
    return extracted


def load_jobs(uploaded_file: Any) -> tuple[pd.DataFrame | None, str | None]:
    """Load a CSV and validate its required columns and values."""
    try:
        jobs = pd.read_csv(uploaded_file)
    except (pd.errors.EmptyDataError, pd.errors.ParserError, UnicodeDecodeError):
        return None, "The file is empty or could not be read as a CSV."
    missing = [column for column in REQUIRED_COLUMNS if column not in jobs.columns]
    if missing:
        return None, f"Missing required columns: {', '.join(missing)}."
    if jobs.empty:
        return None, "The CSV has no job postings."

    jobs = jobs.copy()
    for column in REQUIRED_COLUMNS:
        jobs[column] = jobs[column].fillna("").astype(str).str.strip()
    if jobs[["job_id", "role", "description"]].eq("").any().any():
        return None, "job_id, role, and description must be populated for every row."
    if jobs["job_id"].duplicated().any():
        return None, "job_id values must be unique so AI results can be matched safely."
    return jobs, None


def run_extraction(
    jobs: pd.DataFrame, model: str, api_key: str
) -> tuple[pd.DataFrame, int, list[str]]:
    """Extract in batches, verify every skill, and report failed batches."""
    client = Groq(api_key=api_key, timeout=45, max_retries=1)
    output: list[dict[str, str]] = []
    rejected = 0
    failures: list[str] = []
    records = jobs.to_dict(orient="records")
    batches = [records[index : index + BATCH_SIZE] for index in range(0, len(records), BATCH_SIZE)]
    progress = st.progress(0, text="Starting skill extraction…")
    status = st.empty()

    for batch_number, batch in enumerate(batches, start=1):
        status.caption(f"Processing batch {batch_number} of {len(batches)}")
        try:
            result = extract_batch(client, model, batch)
            for job in batch:
                seen: set[tuple[str, str]] = set()
                for skill in result[job["job_id"]]:
                    valid, evidence = verify_skill(skill["name"], job["description"])
                    if not valid:
                        rejected += 1
                        continue
                    key = (skill["name"], skill["category"])
                    if key in seen:
                        continue
                    seen.add(key)
                    output.append(
                        {
                            "job_id": job["job_id"],
                            "company": job["company"],
                            "role": job["role"],
                            "skill": skill["name"],
                            "category": skill["category"],
                            "evidence": evidence,
                        }
                    )
        except (RateLimitError, APIConnectionError, APIStatusError, ValueError, json.JSONDecodeError) as exc:
            failures.append(f"Batch {batch_number}: {str(exc)[:240]}")
        progress.progress(
            batch_number / len(batches),
            text=f"Processed {min(batch_number * BATCH_SIZE, len(records))} of {len(records)} postings",
        )

    progress.empty()
    status.empty()
    return pd.DataFrame(output, columns=OUTPUT_COLUMNS), rejected, failures


def summarize_role_demand(client: Groq, model: str, role: str, counts: pd.DataFrame) -> str:
    """Ask the model for a brief summary grounded only in Pandas results."""
    demand = counts[["skill", "category", "posting_count"]].to_dict(orient="records")
    completion = client.chat.completions.create(
        model=model,
        messages=[
            {
                "role": "system",
                "content": (
                    "Write a concise, beginner-friendly summary of the supplied skill-demand counts "
                    "for one job role. Use only the listed skills and numbers. Do not invent causes, "
                    "trends, employers, or recommendations. Mention that counts are postings, not people."
                ),
            },
            {
                "role": "user",
                "content": json.dumps({"role": role, "skills": demand}, ensure_ascii=False),
            },
        ],
        temperature=0,
    )
    summary = completion.choices[0].message.content
    if not summary or not summary.strip():
        raise ValueError("The model returned an empty summary.")
    return summary.strip()


def _extraction_key(jobs: pd.DataFrame, model: str) -> str:
    source = jobs[["job_id", "role", "description"]].to_json(orient="records", force_ascii=False)
    return hashlib.sha256(f"{model}\n{source}".encode("utf-8")).hexdigest()


def main() -> None:
    st.set_page_config(page_title="Job Posting Skill Extractor", page_icon="🧭", layout="wide")
    st.markdown(
        """
        <style>
        :root { --primary-color: #f04d5e; }
        [data-testid="stAppViewContainer"], .stApp {
            background: #0d1117 !important; color: #d9e2ec !important; color-scheme: dark;
        }
        [data-testid="stHeader"] { background: rgba(13, 17, 23, 0.92); }
        [data-testid="stSidebar"] {
            background: #111821 !important; border-right: 1px solid #263241;
        }
        [data-testid="stSidebar"] :is(h1, h2, h3, p, label, span) {
            color: #d9e2ec !important;
        }
        .block-container { max-width: 1180px; padding-top: 2.1rem; padding-bottom: 3rem; }
        .eyebrow {
            color: #ff7885; font-size: 0.74rem; font-weight: 750;
            letter-spacing: 0.14em; margin-bottom: -0.5rem;
        }
        [data-testid="stAppViewContainer"] h1,
        [data-testid="stAppViewContainer"] h2,
        [data-testid="stAppViewContainer"] h3,
        [data-testid="stAppViewContainer"] [data-testid="stMarkdownContainer"] p,
        [data-testid="stAppViewContainer"] [data-testid="stMarkdownContainer"] li {
            color: #e7edf5 !important;
        }
        h1 { letter-spacing: -0.035em; font-size: 2.35rem; }
        h2, h3 { letter-spacing: -0.015em; }
        [data-testid="stAppViewContainer"] [data-testid="stCaptionContainer"],
        [data-testid="stAppViewContainer"] [data-testid="stCaptionContainer"] p {
            color: #9eacbc !important;
        }
        [data-testid="stMetric"] {
            background: #151d27; border: 1px solid #2a3746; padding: 1rem 1.1rem;
            border-radius: 0.9rem; box-shadow: 0 4px 16px rgba(0, 0, 0, 0.16);
        }
        [data-testid="stMetricLabel"] { color: #aab8c7; }
        [data-testid="stMetricValue"] { color: #f3f6fa; }
        [data-testid="stBaseButton-primary"],
        [data-testid="stBaseButton-primary"] :is(span, p) {
            background: #e74355 !important; color: #ffffff !important; border-color: #e74355 !important;
            border-radius: 0.65rem; font-weight: 650; min-height: 2.8rem;
        }
        [data-testid="stBaseButton-primary"]:hover,
        [data-testid="stBaseButton-primary"]:hover :is(span, p) {
            background: #c93447 !important; color: #ffffff !important; border-color: #c93447 !important;
        }
        [data-testid="stBaseButton-secondary"], .stDownloadButton button {
            background: #18212b; color: #e3ebf3; border-radius: 0.65rem; border-color: #334252;
        }
        [data-testid="stExpander"] {
            background: #121922; border: 1px solid #273442; border-radius: 0.8rem;
        }
        [data-testid="stDataFrame"] { border: 1px solid #2a3746; border-radius: 0.7rem; }
        [data-baseweb="tag"], [data-testid="stSidebar"] [data-baseweb="tag"] {
            background: #472731 !important; color: #ffd4da !important;
        }
        [data-testid="stFileUploaderDropzone"] {
            background: #151d27 !important; border: 1px dashed #465668 !important;
        }
        [data-testid="stFileUploaderDropzone"] :is(span, p, small) {
            color: #c0ccd8 !important;
        }
        [data-testid="stAlert"] :is(p, span) { color: #e2eaf2 !important; }
        [data-testid="stAlert"] { border-radius: 0.75rem; }
        [data-baseweb="select"] > div, input, textarea {
            background: #171f29 !important; color: #e7edf5 !important; border-color: #354454 !important;
        }
        a { color: #ff8994 !important; }
        [data-testid="stAppViewContainer"] [data-testid="stHeading"] :is(h1, h2, h3),
        [data-testid="stAppViewContainer"] .stHeading :is(h1, h2, h3),
        [data-testid="stAppViewContainer"] h1,
        [data-testid="stAppViewContainer"] h2,
        [data-testid="stAppViewContainer"] h3 {
            color: #f3f6fa !important; -webkit-text-fill-color: #f3f6fa !important; opacity: 1 !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
    st.markdown("<div class='eyebrow'></div>", unsafe_allow_html=True)
    st.title("Job Posting Skill Extractor")
    st.caption("Find the skills employers ask for most, backed by evidence from each job description.")

    with st.expander("How it works and what is sent to Groq"):
        st.markdown(
            "1. Upload a CSV with the six required columns.\n"
            "2. Choose one or more roles in the sidebar.\n"
            "3. Only each posting's `job_id` and `description` are sent to Groq in batches.\n"
            "4. Python normalizes aliases and verifies each returned skill against its description.\n"
            "5. Pandas calculates the skill counts; the model does not calculate statistics."
        )
        st.caption("Use synthetic or public postings. Do not upload personal or confidential data.")

    with st.container(border=True):
        st.markdown("### 1 · Upload job postings")
        st.caption("Choose a CSV with job_id, company, role, location, experience, and description columns.")
        uploaded_file = st.file_uploader("Job postings CSV", type="csv", label_visibility="collapsed")
    if uploaded_file is None:
        st.info("Upload a CSV to begin. A sample file is available at `data/job_postings.csv`.")
        return

    jobs, error = load_jobs(uploaded_file)
    if error:
        st.error(error)
        return
    assert jobs is not None
    st.success(f"Loaded {len(jobs)} job postings.")
    overview = st.columns(3)
    overview[0].metric("Job postings", len(jobs))
    overview[1].metric("Distinct roles", jobs["role"].nunique())
    overview[2].metric("Required fields", len(REQUIRED_COLUMNS))
    with st.expander("Preview uploaded postings", expanded=False):
        st.dataframe(jobs.head(10), hide_index=True, use_container_width=True)

    with st.sidebar:
        st.header("Analysis setup")
        st.caption("Choose roles and model for this run.")
        roles = sorted(jobs["role"].unique().tolist())
        selected_roles = st.multiselect("Job roles", roles, default=roles)
        model = st.text_input(
            "Groq model ID",
            value=os.getenv("GROQ_MODEL", DEFAULT_MODEL),
            help="Use an active model ID from Groq's model list.",
        )

    filtered_jobs = jobs[jobs["role"].isin(selected_roles)].copy()
    if st.button("Extract skills", type="primary", disabled=filtered_jobs.empty):
        api_key = get_api_key()
        if not api_key:
            st.error(
                "Groq API key not found. Copy `.env.example` to `.env`, add your key after "
                "GROQ_API_KEY=, save the file, then restart Streamlit."
            )
            return
        if not model.strip():
            st.error("Enter an active Groq model ID.")
            return
        with st.spinner("Extracting and verifying skills with Groq…"):
            extracted, rejected, failures = run_extraction(filtered_jobs, model.strip(), api_key)
        st.session_state["extracted"] = extracted
        st.session_state["rejected"] = rejected
        st.session_state["failures"] = failures
        st.session_state["model"] = model.strip()
        st.session_state["extraction_key"] = _extraction_key(filtered_jobs, model.strip())
        st.session_state.pop("summary_role", None)
        st.session_state.pop("summary", None)

    key = _extraction_key(filtered_jobs, model.strip())
    if st.session_state.get("extraction_key") != key:
        st.info("Choose roles and select **Extract skills** to analyze these postings.")
        return

    extracted: pd.DataFrame = st.session_state["extracted"]
    rejected = st.session_state["rejected"]
    failures = st.session_state["failures"]
    if failures:
        with st.expander(f"Batch errors ({len(failures)})"):
            for failure in failures:
                st.warning(failure)

    cards = st.columns(3)
    cards[0].metric("Total jobs", len(filtered_jobs))
    cards[1].metric("Unique verified skills", extracted["skill"].nunique())
    cards[2].metric("Rejected skills", rejected)

    if extracted.empty:
        st.warning("No skills passed source-text verification. Review the descriptions and any batch errors.")
        return

    st.markdown(
        '<h2 style="color:#f3f6fa !important;-webkit-text-fill-color:#f3f6fa !important;'
        'font-size:1.5rem;font-weight:650;margin:0.5rem 0 0.8rem;">'
        'Skill demand by role</h2>',
        unsafe_allow_html=True,
    )
    available_roles = sorted(filtered_jobs["role"].unique().tolist())
    role = st.selectbox("Selected role", available_roles)
    role_skills = extracted[extracted["role"] == role]
    role_counts = (
        role_skills.groupby(["skill", "category"], as_index=False)
        .agg(posting_count=("job_id", "nunique"))
        .sort_values(["posting_count", "skill"], ascending=[False, True])
        .head(10)
    )
    if role_counts.empty:
        st.info("No verified skills are available for this role.")
    else:
        st.bar_chart(role_counts.set_index("skill")["posting_count"], horizontal=True)
        st.dataframe(role_counts, hide_index=True, use_container_width=True)

        if st.button("Generate AI skill-demand summary"):
            try:
                with st.spinner("Summarizing the selected role's skill demand…"):
                    summary = summarize_role_demand(
                        Groq(api_key=get_api_key(), timeout=45, max_retries=1),
                        st.session_state["model"],
                        role,
                        role_counts,
                    )
                st.session_state["summary_role"] = role
                st.session_state["summary"] = summary
            except (RateLimitError, APIConnectionError, APIStatusError, ValueError) as exc:
                st.error(f"Could not generate the summary: {str(exc)[:240]}")
        if st.session_state.get("summary_role") == role:
            st.info(st.session_state["summary"])

    st.subheader("Verified extracted skills")
    st.dataframe(extracted, hide_index=True, use_container_width=True)
    st.download_button(
        "Download verified skills as CSV",
        data=extracted.to_csv(index=False).encode("utf-8"),
        file_name="verified_job_skills.csv",
        mime="text/csv",
    )
    st.caption(f"Model used: `{st.session_state['model']}`")


if __name__ == "__main__":
    main()

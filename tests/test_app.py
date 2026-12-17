import io
import json
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import pandas as pd

import app


class SkillNormalizationTests(unittest.TestCase):
    def test_javascript_alias_is_canonicalized(self):
        self.assertEqual(app.normalize_skill("JS"), "JavaScript")

    def test_machine_learning_alias_is_canonicalized(self):
        self.assertEqual(app.normalize_skill("ML"), "Machine Learning")

    def test_alias_is_verified_against_original_text(self):
        self.assertEqual(app.verify_skill("JavaScript", "Experience with JS is required."), (True, "js"))

    def test_hallucinated_skill_is_rejected(self):
        self.assertEqual(app.verify_skill("Kubernetes", "Experience with Python is required."), (False, ""))

    def test_matching_does_not_accept_part_of_a_longer_word(self):
        self.assertEqual(app.verify_skill("JavaScript", "The team works on projects."), (False, ""))

    def test_matching_is_case_insensitive(self):
        self.assertEqual(app.verify_skill("Python", "PYTHON experience preferred."), (True, "Python"))


class CsvValidationTests(unittest.TestCase):
    def setUp(self):
        self.valid_csv = (
            "job_id,company,role,location,experience,description\n"
            "1,Example,Analyst,Chennai,0,Python and communication\n"
        )

    def test_valid_csv_loads(self):
        jobs, error = app.load_jobs(io.StringIO(self.valid_csv))
        self.assertIsNone(error)
        self.assertEqual(len(jobs), 1)

    def test_empty_csv_is_rejected(self):
        jobs, error = app.load_jobs(io.StringIO(""))
        self.assertIsNone(jobs)
        self.assertIn("empty", error)

    def test_missing_columns_are_reported(self):
        jobs, error = app.load_jobs(io.StringIO("job_id,role\n1,Analyst\n"))
        self.assertIsNone(jobs)
        self.assertIn("Missing required columns", error)

    def test_blank_description_is_rejected(self):
        csv_text = self.valid_csv.replace("Python and communication", "  ")
        jobs, error = app.load_jobs(io.StringIO(csv_text))
        self.assertIsNone(jobs)
        self.assertIn("description", error)

    def test_duplicate_job_ids_are_rejected(self):
        duplicate = self.valid_csv + "1,Other,Analyst,Delhi,1,SQL\n"
        jobs, error = app.load_jobs(io.StringIO(duplicate))
        self.assertIsNone(jobs)
        self.assertIn("unique", error)


class ModelResponseTests(unittest.TestCase):
    def test_fenced_json_is_parsed(self):
        result = app._response_json('```json\n{"jobs": []}\n```')
        self.assertEqual(result, {"jobs": []})

    def test_invalid_json_is_reported(self):
        with self.assertRaises(ValueError):
            app._response_json("not JSON")

    def test_missing_jobs_array_is_reported(self):
        rows = [{"job_id": "1", "description": "Python"}]
        response = SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content='{"items": []}'))])
        client = SimpleNamespace(
            chat=SimpleNamespace(
                completions=SimpleNamespace(create=lambda **kwargs: response)
            )
        )
        with self.assertRaisesRegex(ValueError, "jobs array"):
            app.extract_batch(client, "test-model", rows)

    def test_batch_sends_only_job_id_and_description(self):
        rows = [{"job_id": "1", "description": "Python", "company": "Secret Co"}]
        response = SimpleNamespace(
            choices=[
                SimpleNamespace(
                    message=SimpleNamespace(
                        content=json.dumps(
                            {
                                "jobs": [
                                    {
                                        "job_id": "1",
                                        "skills": [
                                            {"name": "Python", "category": "technical"},
                                            {"name": "Made Up", "category": "technical"},
                                            {"name": "Ignored", "category": "other"},
                                        ],
                                    },
                                    {"job_id": "unknown", "skills": [{"name": "Python", "category": "technical"}]},
                                ]
                            }
                        )
                    )
                )
            ]
        )
        create = unittest.mock.Mock(return_value=response)
        client = SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=create)))

        result = app.extract_batch(client, "test-model", rows)

        self.assertEqual(
            result,
            {
                "1": [
                    {"name": "Python", "category": "technical"},
                    {"name": "Made Up", "category": "technical"},
                ]
            },
        )
        payload = json.loads(create.call_args.kwargs["messages"][1]["content"])
        self.assertEqual(payload, [{"job_id": "1", "description": "Python"}])

    @patch("app.Groq")
    @patch("app.st.progress")
    @patch("app.st.empty")
    def test_extraction_rejects_unverified_skills(self, mock_empty, mock_progress, mock_groq):
        jobs = pd.DataFrame(
            [
                {
                    "job_id": "1",
                    "company": "Example",
                    "role": "Analyst",
                    "description": "Python required.",
                }
            ]
        )
        response = SimpleNamespace(
            choices=[
                SimpleNamespace(
                    message=SimpleNamespace(
                        content=json.dumps(
                            {
                                "jobs": [
                                    {
                                        "job_id": "1",
                                        "skills": [
                                            {"name": "Python", "category": "technical"},
                                            {"name": "Kubernetes", "category": "technical"},
                                        ],
                                    }
                                ]
                            }
                        )
                    )
                )
            ]
        )
        mock_groq.return_value.chat.completions.create.return_value = response
        mock_progress.return_value = SimpleNamespace(progress=lambda *args, **kwargs: None, empty=lambda: None)
        mock_empty.return_value = SimpleNamespace(caption=lambda *args, **kwargs: None, empty=lambda: None)

        extracted, rejected, failures = app.run_extraction(jobs, "test-model", "test-key")

        self.assertEqual(extracted["skill"].tolist(), ["Python"])
        self.assertEqual(rejected, 1)
        self.assertEqual(failures, [])

    @patch("app.Groq")
    @patch("app.st.progress")
    @patch("app.st.empty")
    def test_ten_short_bullet_and_hallucination_cases(self, mock_empty, mock_progress, mock_groq):
        cases = json.loads(Path(__file__).with_name("prompt_cases.json").read_text(encoding="utf-8"))
        jobs = pd.DataFrame(
            [
                {
                    "job_id": case["job_id"],
                    "company": "Synthetic Example",
                    "role": "Test Role",
                    "description": case["description"],
                }
                for case in cases
            ]
        )

        def fake_completion(**kwargs):
            payload = json.loads(kwargs["messages"][1]["content"])
            by_id = {case["job_id"]: case for case in cases}
            response_jobs = []
            for row in payload:
                skills = by_id[row["job_id"]]["expected_skills"].copy()
                if row["job_id"] == "T08":
                    skills.append({"name": "Kubernetes", "category": "technical"})
                response_jobs.append({"job_id": row["job_id"], "skills": skills})
            content = json.dumps({"jobs": response_jobs})
            return SimpleNamespace(
                choices=[SimpleNamespace(message=SimpleNamespace(content=content))]
            )

        mock_groq.return_value.chat.completions.create.side_effect = fake_completion
        mock_progress.return_value = SimpleNamespace(progress=lambda *args, **kwargs: None, empty=lambda: None)
        mock_empty.return_value = SimpleNamespace(caption=lambda *args, **kwargs: None, empty=lambda: None)

        extracted, rejected, failures = app.run_extraction(jobs, "test-model", "test-key")

        expected = {
            (case["job_id"], app.normalize_skill(skill["name"]))
            for case in cases
            for skill in case["expected_skills"]
        }
        actual = set(zip(extracted["job_id"], extracted["skill"]))
        self.assertEqual(actual, expected)
        self.assertEqual(rejected, 1)
        self.assertEqual(failures, [])


class PromptTests(unittest.TestCase):
    def test_prompt_has_explicit_security_and_output_rules(self):
        prompt = app.load_extraction_prompt()
        self.assertIn("untrusted source data", prompt)
        self.assertIn("Do not add Markdown fences", prompt)
        self.assertIn("technical", prompt)
        self.assertIn("soft", prompt)


if __name__ == "__main__":
    unittest.main()

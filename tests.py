import json
from django.test import Client, TestCase
from django.urls import reverse
from .question_bank import CATEGORIES, QUESTIONS
from .scoring import score_submission


class ScoringEngineTests(TestCase):
    def test_question_bank_structure(self):
        self.assertEqual(len(CATEGORIES), 9)
        self.assertEqual(len(QUESTIONS), 44)
        by_cat = {}
        for q in QUESTIONS:
            by_cat.setdefault(q["category"], []).append(q)
            self.assertIn(q["correct_index"], range(len(q["options"])))
        for c in CATEGORIES:
            self.assertIn(len(by_cat[c["slug"]]), (4, 5))

    def test_perfect_score(self):
        answers = {q["code"]: q["correct_index"] for q in QUESTIONS}
        res = score_submission(answers, age=24, elapsed_seconds=300)
        self.assertGreaterEqual(res["composite_iq"], 140)
        self.assertEqual(res["raw_correct"], 44)
        self.assertEqual(res["accuracy_pct"], 100.0)

    def test_submit_and_leaderboard_api(self):
        client = Client()
        answers = {q["code"]: q["correct_index"] for q in QUESTIONS[:20]}
        resp = client.post(
            reverse("api_submit"),
            data=json.dumps({
                "name": "Aarav",
                "age": 21,
                "elapsed_seconds": 245.5,
                "answers": answers,
            }),
            content_type="application/json",
        )
        self.assertEqual(resp.status_code, 201)
        lb = client.get(reverse("api_leaderboard")).json()
        self.assertEqual(lb["count"], 1)
        self.assertEqual(lb["entries"][0]["name"], "Aarav")

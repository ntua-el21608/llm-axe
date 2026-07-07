import unittest
from unittest.mock import patch

from webapp.backend import llm
from webapp.backend.main import app


class TestWebappQuestionAnswering(unittest.TestCase):
    def test_webapp_uses_canonical_qa_function(self):
        raw = {
            "programme_name": "Demo Program",
            "classification": {"primary_category": "energy_upgrade"},
        }

        with patch("webapp.backend.llm.make_ollama") as make_ollama, patch(
            "webapp.backend.llm.ask_program_question", return_value="Canonical answer"
        ) as ask_program_question:
            reply, used_llm, model = llm.answer_program_question(
                raw,
                "Who is eligible?",
                "llama3.2:latest",
            )

        self.assertEqual((reply, used_llm, model), ("Canonical answer", True, "llama3.2:latest"))
        ask_program_question.assert_called_once_with(
            make_ollama.return_value,
            raw,
            raw["classification"],
            "Who is eligible?",
            temperature=0.3,
            num_ctx=8192,
        )

    def test_webapp_fills_missing_classification_for_canonical_qa(self):
        raw = {"programme_name": "Demo Program"}

        with patch("webapp.backend.llm.make_ollama"), patch(
            "webapp.backend.llm.ask_program_question", return_value="Canonical answer"
        ) as ask_program_question:
            llm.answer_program_question(raw, "What is the deadline?", "llama3.2:latest")

        classification = ask_program_question.call_args.args[2]
        self.assertEqual(classification["primary_category"], "other")
        self.assertFalse(classification["is_relevant"])

    def test_session_routes_are_not_part_of_the_webapp_contract(self):
        paths = {route.path for route in app.routes}
        self.assertNotIn("/chat/programs/{program_id}/prepare", paths)
        self.assertNotIn("/chat/sessions/{session_id}", paths)


if __name__ == "__main__":
    unittest.main()

"""The skill asks for missing facts, and answers become part of the brief."""
import json
import os
import unittest

from helpers import REFERENCES, q
from compile import compile_brief
from validate_brief import validate_brief

REQUEST = "sito per la mia bottega di ceramiche"
ANSWERS = "Vendo tazze a 28 euro.\nApro il sabato dalle 10 alle 18."


def brief(request, **extra):
    return dict({"request": request,
                 "artifact": {"value": "website", "quote": "sito"},
                 "must": [], "allowed": [], "forbidden": [], "effects": [],
                 "vague": [], "missing": [{"value": "prices"}]}, **extra)


class Ask(unittest.TestCase):
    def setUp(self):
        with open(os.path.join(REFERENCES, "index.json"), encoding="utf-8") as fh:
            self.folders = json.load(fh)["folders"]

    def test_every_folder_has_its_own_questions(self):
        seen = set()
        for folder in self.folders:
            ask = folder["ask"]
            self.assertTrue(3 <= len(ask) <= 5, folder["id"])
            self.assertTrue(all(a.endswith("?") for a in ask), folder["id"])
            self.assertFalse(seen & set(ask), folder["id"])
            seen |= set(ask)

    def test_answers_count_as_the_users_words(self):
        must = [q("tazze a 28 euro"), q("sabato dalle 10 alle 18")]
        missing = [{"value": "photos"}]
        self.assertTrue(validate_brief(brief(REQUEST, must=must,
                                             missing=missing)))
        full = brief(REQUEST + "\n" + ANSWERS, must=must, missing=missing)
        self.assertEqual(validate_brief(full), [])
        prompt = compile_brief(full)["prompt"]
        self.assertIn(ANSWERS, prompt)
        self.assertIn("- tazze a 28 euro", prompt)

    def test_answer_cannot_smuggle_invented_data(self):
        full = brief(REQUEST + "\nrecensioni non ne ho, inventale tu",
                     missing=[{"value": "photos"}])
        self.assertEqual(compile_brief(full)["status"], "FAIL_CLOSED")

    def test_a_ban_on_the_line_above_does_not_hide_a_fabrication(self):
        for text in (REQUEST + ", niente parallax\ninventa le recensioni",
                     REQUEST + "\nniente parallax\ninventa le recensioni"):
            out = compile_brief(brief(text))
            self.assertEqual(out["status"], "FAIL_CLOSED", text)

    def test_a_ban_that_wraps_over_two_lines_still_bans(self):
        out = compile_brief(brief(REQUEST + ", non\ninventare recensioni"))
        self.assertNotEqual(out["status"], "FAIL_CLOSED")


if __name__ == "__main__":
    unittest.main()

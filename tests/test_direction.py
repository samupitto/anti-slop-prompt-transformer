"""Prompts must give the builder a direction and a usable way to fill gaps."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from helpers import *  # noqa: E402,F401,F403
from bank_loader import bullets, folder_ids, sections  # noqa: E402
from compile import REFERENCES, compile_brief  # noqa: E402


def brief(request, artifact, **extra):
    return dict({"request": request, "artifact": {"value": artifact,
                                                  "quote": artifact},
                 "must": [], "allowed": [], "forbidden": [], "effects": [],
                 "vague": [], "missing": []}, **extra)


class Direction(unittest.TestCase):
    def test_every_folder_has_specific_direction(self):
        seen = set()
        for fid in folder_ids():
            text = (REFERENCES / fid / "contract.md").read_text("utf-8")
            lines = bullets(sections(text)["direction"])
            self.assertTrue(2 <= len(lines) <= 4, fid)
            self.assertFalse(seen & set(lines), fid)
            seen |= set(lines)

    def test_prompt_marks_direction_as_default(self):
        for artifact in ("website", "game", "essay"):
            out = compile_brief(brief("a %s about tides" % artifact, artifact))
            prompt = out["prompt"]
            self.assertIn("## Direction (defaults, the user's words win)",
                          prompt)
            self.assertLess(prompt.index("## Direction"),
                            prompt.index("## Aesthetic") if "## Aesthetic"
                            in prompt else len(prompt))

    def test_gaps_are_asked_for_and_never_shown(self):
        out = compile_brief(brief("a website about tides", "website",
                                  missing=[{"value": "ticket prices"}]))
        prompt = out["prompt"]
        self.assertIn("ticket prices", prompt)
        self.assertRegex(prompt, "labelled sample")
        self.assertRegex(prompt, "ask the user")
        self.assertRegex(prompt, "invented prices, reviews")
        self.assertNotRegex(prompt, "visible TODO|mark them TODO|or TODO")

    def test_no_visual_folder_asks_for_visible_todos(self):
        for fid in folder_ids():
            if fid == "editor":  # an edit plan, not a page
                continue
            for name in ("contract.md", "gate.md", "manifest.json"):
                text = (REFERENCES / fid / name).read_text("utf-8")
                self.assertNotIn("TODO", text, "%s/%s" % (fid, name))


if __name__ == "__main__":
    unittest.main()

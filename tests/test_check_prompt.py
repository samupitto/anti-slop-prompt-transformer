"""The written prompt is checked before anyone builds from it."""
import json
import os
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from helpers import *  # noqa: E402,F401,F403
from check_prompt import check_prompt  # noqa: E402
from compile import compile_brief  # noqa: E402

REQUEST = "un gioco di pesca notturna, massimo 5 minuti, niente pubblicità"
BRIEF = {"request": REQUEST, "artifact": q("gioco"),
         "must": [q("massimo 5 minuti")], "allowed": [],
         "forbidden": [q("niente pubblicità")], "effects": [], "vague": [],
         "missing": []}
FILLER = "La barca oscilla piano e la lampada segna dove guardare. " * 24
GOOD = """# Pesca notturna

> %s

## Requisiti
- Una partita dura al massimo 5 minuti.
- Niente pubblicità.

## Idea
%s

## Finito quando
- [ ] La partita parte al primo tocco.
- [ ] Si vince e si perde.
- [ ] Dopo la fine si riparte con un tasto.
- [ ] Nessun errore in console.
""" % (REQUEST, FILLER)


def codes(prompt, brief=BRIEF):
    return {e["code"] for e in check_prompt(brief, prompt)["errors"]}


class CheckPrompt(unittest.TestCase):
    def test_good_prompt_passes(self):
        out = check_prompt(BRIEF, GOOD)
        self.assertEqual((out["status"], out["errors"]), ("PASS", []))

    def test_request_must_be_quoted_word_for_word(self):
        self.assertIn("request-missing",
                      codes(GOOD.replace("> " + REQUEST, "> pesca")))

    def test_request_may_wrap_over_quoted_lines(self):
        wrapped = REQUEST.replace("notturna, ", "notturna,\n> ")
        self.assertEqual(codes(GOOD.replace(REQUEST, wrapped)), set())

    def test_requirement_only_in_the_quoted_request_is_lost(self):
        dropped = GOOD.replace("- Una partita dura al massimo 5 minuti.\n", "")
        self.assertIn("requirement-missing", codes(dropped))

    def test_forbidden_must_be_restated(self):
        self.assertIn("requirement-missing",
                      codes(GOOD.replace("- Niente pubblicità.\n", "")))

    def test_compiled_notes_are_not_a_prompt(self):
        notes = compile_brief(BRIEF)["prompt"]
        self.assertIn("compiler-notes", codes(notes))
        self.assertIn("compiler-notes", codes(GOOD + "\n" + notes))

    def test_done_list_has_four_to_ten_boxes(self):
        self.assertIn("done-list", codes(GOOD.replace("- [ ]", "-")))
        self.assertIn("done-list", codes(GOOD + "- [ ] altro\n" * 9))

    def test_length_limits_ignore_the_request(self):
        self.assertIn("too-short", codes(GOOD.replace(FILLER, "Barca.")))
        self.assertIn("too-long", codes(GOOD.replace(FILLER, FILLER * 5)))
        long_request = dict(BRIEF, request=REQUEST + " " + "mare " * 900)
        self.assertNotIn("too-long", codes(GOOD.replace(
            REQUEST, long_request["request"]), long_request))

    def test_prompt_must_not_order_visible_todos(self):
        for line in ("I prezzi restano TODO in pagina.",
                     "Orari: scrivi \"da completare\" nel riquadro.",
                     "Show TBD where the phone goes."):
            self.assertIn("visible-todo", codes(GOOD + "\n" + line), line)

    def test_forbidding_todos_is_fine(self):
        for line in ("Nessuna scritta \"da completare\" in pagina.",
                     "Never show TODO on the page.",
                     "Un'app per i todo di casa."):
            self.assertNotIn("visible-todo", codes(GOOD + "\n" + line), line)

    def test_a_negation_elsewhere_does_not_excuse_the_marker(self):
        for line in ("I prezzi non si conoscono, scrivi TODO.",
                     "Prices are not known: write TODO.",
                     "Il telefono manca, metti \"da definire\"."):
            self.assertIn("visible-todo", codes(GOOD + "\n" + line), line)

    def test_todo_in_the_request_is_the_users_business(self):
        request = REQUEST + ", con una lista TODO"
        self.assertNotIn("visible-todo", codes(
            GOOD.replace(REQUEST, request), dict(BRIEF, request=request)))

    def test_cli_names_the_next_step_only_on_pass(self):
        script = os.path.join(SCRIPTS, "check_prompt.py")
        with tempfile.TemporaryDirectory() as tmp:
            b, p = os.path.join(tmp, "b.json"), os.path.join(tmp, "prompt.md")
            with open(b, "w", encoding="utf-8") as f:
                json.dump(BRIEF, f)
            for text, code in ((GOOD, 0), ("Fai un gioco.", 2)):
                with open(p, "w", encoding="utf-8") as f:
                    f.write(text)
                run = subprocess.run([sys.executable, script, "--brief", b, p],
                                     capture_output=True, text=True)
                self.assertEqual(run.returncode, code, run.stderr)
                self.assertEqual("Next:" in run.stdout, code == 0)
            run = subprocess.run([sys.executable, script, "--brief", b,
                                  p + ".missing"], capture_output=True,
                                 text=True)
            self.assertEqual(run.returncode, 2)
            self.assertNotIn("Traceback", run.stderr)


if __name__ == "__main__":
    unittest.main()

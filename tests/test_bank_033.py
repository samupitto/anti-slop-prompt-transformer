"""0.3.3 bank update: rules for the harness an AI agent runs in."""
import os
import re
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from helpers import q  # noqa: E402
from bank_loader import load_entries  # noqa: E402
from compile import compile_brief  # noqa: E402
from index import NEGATION_CUES, SlopIndex, normalize_text  # noqa: E402
from prompt_builder import transform as _transform  # noqa: E402

# phrase: the term added by 0.3.3
HARNESS = {
    "server killed before the check": "check-scoped server lifetime",
    "silent tool failure": "fail-loud tool results",
    "hallucinated tools": "closed tool inventory",
    "task facts over environment": "task-fact precedence",
    "images without filenames": "filename-labelled image parts",
    "commands without a timeout": "process-group timeout",
    "edits without a diff": "diff-returning edits",
    "tool argument aliases": "argument alias map",
    "bloated system prompt": "fixed-cost prompt budget",
}
# What each entry must pin down, as asked for in the brief.
PARAMETERS = {
    "server killed before the check": (
        "own session", "log file", "up to 60 s", "on request",
        "same process id"),
    "silent tool failure": ("exit code", "0 bytes", "halts the step",
                            "pasted into the report", "reads FAIL"),
    "hallucinated tools": ("100% name match", "reported as a gap",
                           "0 calls to unknown names"),
    "task facts over environment": ("1 task text", "4 environment guesses",
                                    "both values", "lists 2 conflicts"),
    "images without filenames": ("1 label per image", "parallel calls",
                                 "4 of 4"),
    "commands without a timeout": ("120 s default", "15 min ceiling",
                                   "whole group", "0 of its processes",
                                   "server started earlier still answers"),
    "edits without a diff": ("unified diff", "3 context lines",
                             "reply is an error"),
    "tool argument aliases": ("file_path", "old_string", "cmd",
                              "expected schema"),
    "bloated system prompt": ("<=250 tokens", "<=850", "exact tool names",
                              "questions stay unanswered", "task facts win"),
}
ENTRIES = {e["phrase"]: e for e in load_entries()}
INDEX = SlopIndex.from_file()
TERMS = set(HARNESS.values())
# All eight rules in one request, as (clause, is it a prohibition, term).
RULES = {
    "backend per un agente AI": [
        ("mai uccidere il server prima del check", True,
         "check-scoped server lifetime"),
        ("niente errori silenziosi dei tool", True, "fail-loud tool results"),
        ("solo tool reali", False, "closed tool inventory"),
        ("fatti del task prima dell'ambiente", False, "task-fact precedence"),
        ("immagini sempre con filename", False,
         "filename-labelled image parts"),
        ("niente comandi senza timeout", True, "process-group timeout"),
        ("edit ritorna un diff", False, "diff-returning edits"),
        ("alias degli argomenti", False, "argument alias map"),
        ("system prompt compatto", False, "fixed-cost prompt budget")],
    "AI agent harness": [
        ("never kill the server before the check", True,
         "check-scoped server lifetime"),
        ("tools fail loud", False, "fail-loud tool results"),
        ("no hallucinated tools", True, "closed tool inventory"),
        ("trust task facts", False, "task-fact precedence"),
        ("no images without filenames", True,
         "filename-labelled image parts"),
        ("kill the whole process group", False, "process-group timeout"),
        ("diff after every edit", False, "diff-returning edits"),
        ("argument names from other harnesses", False, "argument alias map"),
        ("compact system prompt", False, "fixed-cost prompt budget")],
}


def transform(raw, **kw):
    return _transform(raw, index=INDEX, **kw)


def names(phrase):
    return [phrase] + ENTRIES[phrase]["aliases"]


def skill_terms(data, folder=None):
    return [t["term"] for t in compile_brief(data, folder)["techniques"]]


def brief(artifact, clauses):
    return {"request": "%s: %s" % (artifact, ", ".join(c for c, _ in clauses)),
            "artifact": q(artifact),
            "must": [q(c) for c, ban in clauses if not ban],
            "forbidden": [q(c) for c, ban in clauses if ban]}


class TestAdmission(unittest.TestCase):
    """term + target + mechanism + number + constraint + observable test."""

    def test_every_added_term_is_complete(self):
        cue = re.compile(r"\b(%s)\b" % "|".join(NEGATION_CUES))
        for phrase, term in HARNESS.items():
            with self.subTest(term):
                self.assertEqual(
                    [r["term"] for r in ENTRIES[phrase]["replacements"]],
                    [term])
                rep = ENTRIES[phrase]["replacements"][0]
                self.assertGreaterEqual(len(rep["target"].split()), 2)
                self.assertGreaterEqual(len(rep["meaning"].split()), 5)
                mechanism, _, test = rep["description"].partition("; test: ")
                self.assertRegex(mechanism, r"\d")
                self.assertGreaterEqual(len(test.split()), 6)
                self.assertGreaterEqual(
                    len(ENTRIES[phrase]["default_negative_constraints"]), 2)
                # Prohibitions belong in the constraints field.
                self.assertIsNone(cue.search(
                    normalize_text(" . ".join(rep.values()))))

    def test_requested_parameters_are_stated(self):
        for phrase, parts in PARAMETERS.items():
            rep = ENTRIES[phrase]["replacements"][0]
            for part in parts:
                self.assertIn(part, rep["meaning"] + " " + rep["description"],
                              phrase)

    def test_names_and_terms_are_unique_across_the_bank(self):
        every = [normalize_text(n) for p in ENTRIES for n in names(p)]
        terms = [r["term"].lower() for e in ENTRIES.values()
                 for r in e["replacements"]]
        for phrase, term in HARNESS.items():
            self.assertEqual(terms.count(term), 1)
            for name in names(phrase):
                self.assertEqual(every.count(normalize_text(name)), 1, name)

    def test_the_timeout_agrees_with_the_sandbox_entries(self):
        for phrase, part in (("split brain and hands", "120 s timeout"),
                             ("sandbox blast radius", "15 min per command")):
            self.assertIn(part,
                          ENTRIES[phrase]["replacements"][0]["description"])


class TestReachability(unittest.TestCase):
    def test_every_name_asked_for_or_forbidden(self):
        """'Never kill the server before the check' asks for the rule."""
        for phrase, term in HARNESS.items():
            for name in names(phrase):
                # "no only X" rules nothing out, so it is no prohibition.
                bans = () if name.startswith(("only ", "solo ")) else (
                    "no " + name, "niente " + name)
                for text in (name,) + bans:
                    with self.subTest(text):
                        ban = text != name
                        out = compile_brief(
                            brief("AI agent harness", [(text, ban)]))
                        self.assertEqual(out["folder"], "_base")
                        self.assertEqual(out["techniques"][0]["term"], term)
                        raw = "AI agent harness, " + text
                        self.assertIn(term, transform(raw)["techniques"])

    def test_entries_reach_other_folders(self):
        data = brief("AI agent", [("commands without timeout", True)])
        for folder in ("local-inference", "dashboard", "web"):
            self.assertIn("process-group timeout", skill_terms(data, folder))

    def test_each_rule_is_heard_among_all_the_others(self):
        for artifact, rules in RULES.items():
            self.assertEqual(set(t for _, _, t in rules), TERMS)
            whole = brief(artifact, [(c, ban) for c, ban, _ in rules])
            for clause, ban, term in rules:
                key = "forbidden" if ban else "must"
                data = dict(whole, must=[], forbidden=[])
                data[key] = [q(clause)]
                self.assertEqual(skill_terms(data, "_base"), [term], clause)
            self.assertEqual(len(skill_terms(whole, "_base")), 5)
            found = transform(whole["request"])["techniques"]
            self.assertEqual(len(found), 5)
            self.assertLessEqual(set(found), TERMS)

    def test_harness_rules_leave_the_sandbox_entries_alone(self):
        self.assertEqual(set(skill_terms(brief("AI agent backend", [
            ("brain on my own server", False),
            ("never kill the server before the check", True),
            ("ephemeral sandbox", False),
            ("no commands without a timeout", True)]))), {
                "brain-hands process split", "ephemeral sandbox respawn",
                "check-scoped server lifetime", "process-group timeout"})


class TestNoLeak(unittest.TestCase):
    """The entries sit in _base: they must stay out of unrelated work."""

    def test_unrelated_requests(self):
        for raw in (
                "hosting company website, we keep the server running 24/7",
                "museum website about invented tools and strange machines",
                "tool rental shop, only available tools shown, no fake stock",
                "sito di un museo di strumenti inventati nell'Ottocento",
                "photo gallery website with a filename under each image",
                "galleria di immagini con nome del file e didascalia",
                "web form, no bare success message, show missing fields",
                "login page with session timeout and error messages",
                "sito di una squadra di basket con timeout e punteggi",
                "saggio con un argomento mancante nella seconda parte",
                "essay with a missing argument and a counterargument",
                "call center dashboard with the fixed cost per call",
                "offerta telefonica con costo fisso per chiamata",
                "therapy practice website, process group every Tuesday",
                "text editor with a diff view and an edit history",
                "video edit with quick cuts and background music",
                "dashboard of background jobs with timeout and error counts",
                "heist game, kill the server room guards in silence",
                "task manager app with facts about productivity",
                "scrivi solo il prompt, nessuno può rispondere alle domande"):
            for domain in (None, "web", "game", "dashboard", "editor"):
                self.assertFalse(TERMS & set(
                    transform(raw, domain=domain)["techniques"]), raw)
            for folder in ("_base", "web", "editor"):
                self.assertFalse(TERMS & set(skill_terms(
                    {"request": raw, "artifact": q(raw), "must": [q(raw)]},
                    folder)), raw)


if __name__ == "__main__":
    unittest.main()

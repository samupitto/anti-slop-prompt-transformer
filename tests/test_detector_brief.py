"""Detector: the logo-cover test and what a brief changes."""
import contextlib
import io
import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from helpers import q  # noqa: E402
import detect_slop  # noqa: E402

GENERIC = ("<title>Terra & Smalto ceramiche</title><img alt='tornio' src='l.svg'>"
           "<h1>Terra &amp; Smalto</h1><p>Welcome to our studio.</p>")
SPECIFIC = ("<h1>Terra &amp; Smalto</h1><p>Ceramiche al tornio, cotte a 1240 "
            "gradi.</p>")
GRADIENT = "<style>nav{background:linear-gradient(90deg,#8b5cf6,#ec4899)}</style>"
BUTTON = "<nav><button>🏺 Shop</button></nav>"


def scan(html, *args, brief=None):
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "index.html")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(html)
        args = list(args)
        if brief is not None:
            brief_path = os.path.join(tmp, "brief.json")
            with open(brief_path, "w", encoding="utf-8") as fh:
                json.dump(brief, fh)
            args += ["--brief", brief_path]
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = detect_slop.main(["--format", "json"] + args + [path])
        return code, json.loads(out.getvalue()) if out.getvalue() else None


def rules(result):
    return [f["rule"] for f in result["findings"]]


class TestLogoCover(unittest.TestCase):
    facts = ("--identity", "Terra & Smalto", "--fact", "ceramiche",
             "--fact", "tornio")

    def test_generic_page_with_only_the_name_is_caught(self):
        _, out = scan(GENERIC, *self.facts)
        self.assertEqual(rules(out), ["cover-logo"])

    def test_specific_page_passes(self):
        _, out = scan(SPECIFIC, *self.facts)
        self.assertEqual(rules(out), [])
        self.assertEqual(out["identity"]["facts_found"], ["ceramiche", "tornio"])

    def test_html_entity_in_the_name_is_understood(self):
        code, out = scan(SPECIFIC, "--identity", "Terra & Smalto")
        self.assertEqual((code, rules(out)), (0, []))

    def test_without_facts_it_is_reported_as_not_run(self):
        _, out = scan(SPECIFIC, "--identity", "Terra & Smalto")
        self.assertIn("logo-cover test",
                      [n["check"] for n in out["not_profiled"]])
        _, out = scan(SPECIFIC, *self.facts)
        self.assertNotIn("logo-cover test",
                         [n["check"] for n in out["not_profiled"]])


class TestBrief(unittest.TestCase):
    request = "sito web per Terra & Smalto con gradienti viola-rosa, emoji"

    def brief(self, key):
        return {"request": self.request, "artifact": q("website", "sito web"),
                "subject": q("Terra & Smalto"),
                key: [q("gradienti viola-rosa"), q("emoji")]}

    def test_requested_items_are_not_findings_but_are_listed(self):
        _, out = scan(SPECIFIC + GRADIENT + BUTTON, brief=self.brief("must"))
        self.assertEqual(rules(out), [])
        self.assertEqual(sorted(out["user_approved"]),
                         ["emoji-icon", "purple-pink-gradient"])

    def test_approved_emoji_still_cannot_be_the_only_label(self):
        page = SPECIFIC + "<nav><button>🛒</button></nav>"
        _, out = scan(page, brief=self.brief("must"))
        self.assertEqual(rules(out), ["emoji-icon"])
        labelled = page.replace("<button>", "<button aria-label='Cart'>")
        _, out = scan(labelled, brief=self.brief("must"))
        self.assertEqual(rules(out), [])

    def test_mistyped_ignore_suppresses_nothing(self):
        for rule, expected in (("emoji-icon", []),
                               ("emoji-icons", ["emoji-icon"])):
            _, out = scan("<!-- anti-slop-ignore-next-line %s: mascot -->\n%s"
                          % (rule, BUTTON))
            self.assertEqual(rules(out), expected, rule)

    def test_user_requirements_are_reported_as_unchecked(self):
        _, out = scan(SPECIFIC, brief=self.brief("must"))
        self.assertIn("the user's must and forbidden lists",
                      [n["check"] for n in out["not_profiled"]])

    def test_italian_filler(self):
        _, out = scan("<p>Vivi un'esperienza indimenticabile.</p>")
        self.assertEqual(rules(out), ["filler-copy"])

    def test_not_requested_is_still_a_finding(self):
        plain = self.brief("must")
        plain["must"] = []
        _, out = scan(SPECIFIC + GRADIENT + BUTTON, brief=plain)
        self.assertEqual(sorted(rules(out)),
                         ["emoji-icon", "purple-pink-gradient"])

    def test_subject_becomes_the_identity(self):
        code, out = scan("<h1>Studio</h1>", brief=self.brief("must"))
        self.assertEqual((code, rules(out)), (2, ["identity-missing"]))

    def test_a_brief_cannot_approve_dishonest_data(self):
        b = self.brief("must")
        b["request"] += ", recensioni"
        b["must"].append(q("recensioni"))
        code, out = scan(SPECIFIC + "<script>const reviews = Math.random()*5"
                         "</script>", brief=b)
        self.assertEqual((code, rules(out)), (2, ["invented-data"]))

    def test_invalid_brief_is_a_usage_error(self):
        b = self.brief("must")
        b["must"] = [q("Vue", "con Vue")]
        self.assertEqual(scan(SPECIFIC, brief=b)[0], 1)


if __name__ == "__main__":
    unittest.main()

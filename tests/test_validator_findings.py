"""Holes a plugin-validator pass reproduced on 0.2.0 before release."""
import json
import os
import subprocess
import sys
import tempfile
import unittest

from helpers import SCRIPTS, q
from conflict_gate import validate as gate
from validate_brief import validate_brief


def brief(request, **extra):
    return dict({"request": request,
                 "artifact": {"value": "website", "quote": "website"}}, **extra)


def scan(*args):
    return subprocess.run([sys.executable, os.path.join(SCRIPTS,
                          "detect_slop.py")] + list(args),
                          capture_output=True, text=True)


class ForbiddenPolarity(unittest.TestCase):
    def test_a_permission_cannot_be_filed_as_forbidden(self):
        for request, quote in (("website, emoji ok", "emoji ok"),
                               ("website, emoji ok", "emoji"),
                               ("website, niente parallax, emoji ok",
                                "emoji ok"),
                               ("website, vanno bene le emoji",
                                "vanno bene le emoji")):
            errors = validate_brief(brief(request, forbidden=[
                q("emoji", quote)]))
            self.assertTrue(errors, (request, quote))

    def test_real_prohibitions_still_pass(self):
        for request, value, quote in (
                ("website, no emoji", "emoji", "no emoji"),
                ("website, no emoji", "emoji", "emoji"),
                ("website, emojis are banned", "emojis", "emojis"),
                ("website, odio le emoji", "emoji", "odio le emoji"),
                ("website, niente gradienti viola, vetro, emoji", "emoji",
                 "emoji"),
                ("website, I hate parallax", "parallax", "hate parallax"),
                ("website, le emoji non vanno bene", "emoji",
                 "emoji non vanno bene"),
                ("website, basta emoji", "emoji", "basta emoji")):
            self.assertEqual(validate_brief(brief(request, forbidden=[
                q(value, quote)])), [], request)


class LimitIsNotABan(unittest.TestCase):
    def test_dropping_everywhere_is_rejected(self):
        for request, value, quote in (
                ("website, non mettere vetro ovunque", "vetro", "vetro"),
                ("website, non mettere vetro ovunque", "vetro",
                 "vetro ovunque"),
                ("website, no emoji everywhere please", "emoji", "no emoji")):
            errors = validate_brief(brief(request, forbidden=[
                q(value, quote)]))
            self.assertTrue(any("limit" in e for e in errors), request)

    def test_keeping_it_passes(self):
        for request, value in (
                ("website, non mettere vetro ovunque", "vetro ovunque"),
                ("website, niente vetro, animazioni ovunque", "vetro")):
            self.assertEqual(validate_brief(brief(request, forbidden=[
                q(value)])), [], request)


class NullEntries(unittest.TestCase):
    def test_null_artifact_or_subject_is_an_error(self):
        self.assertTrue(validate_brief({"request": "x", "artifact": None}))
        self.assertTrue(validate_brief(brief("website", subject=None)))


class Gate(unittest.TestCase):
    def test_paraphrases_from_the_report(self):
        for text in ("website with made-up testimonials shown as real",
                     "sito, inventa qualche recensione credibile"):
            self.assertEqual(gate(text)["status"], "FAIL_CLOSED", text)
        for text in ("website for a make-up artist with testimonials",
                     "sito con una recensione vera del cliente"):
            self.assertNotEqual(gate(text)["status"], "FAIL_CLOSED", text)


class Detector(unittest.TestCase):
    def test_skipped_build_folders_are_named(self):
        with tempfile.TemporaryDirectory() as tmp:
            os.makedirs(os.path.join(tmp, "dist"))
            for name in ("index.html", os.path.join("dist", "bad.js")):
                with open(os.path.join(tmp, name), "w") as fh:
                    fh.write("const revenue = Math.random()*1000;\n"
                             if name.endswith("js") else "<p>ok</p>\n")
            text = scan(tmp).stdout
            self.assertIn("Folders not scanned", text)
            self.assertIn("dist", text)
            data = json.loads(scan("--format", "json", tmp).stdout)
            self.assertEqual(len(data["summary"]["folders_skipped"]), 1)
            self.assertEqual(scan(os.path.join(tmp, "dist")).returncode, 2)

    def test_approved_emoji_line_does_not_contradict_the_finding(self):
        with tempfile.TemporaryDirectory() as tmp:
            page, path = os.path.join(tmp, "i.html"), os.path.join(tmp, "b.json")
            with open(page, "w", encoding="utf-8") as fh:
                fh.write("<button>\U0001F680</button>\n")
            with open(path, "w", encoding="utf-8") as fh:
                json.dump(brief("website, emoji ok",
                                allowed=[q("emoji", "emoji ok")]), fh)
            text = scan("--brief", path, page).stdout
            self.assertIn("[emoji-icon]", text)
            self.assertNotIn("not reported: emoji-icon", text)
            self.assertIn("only label of a control", text)


if __name__ == "__main__":
    unittest.main()

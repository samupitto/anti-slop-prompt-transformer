"""references/ is the only copy of the bank and templates."""
import json
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from helpers import REFERENCES, ROOT  # noqa: E402
from bank_loader import load_entries, load_templates, sections  # noqa: E402
from index import detect_domain  # noqa: E402
from prompt_builder import transform  # noqa: E402

FILES = ["contract.md", "gate.md", "manifest.json", "techniques.json"]


def load(*parts):
    with open(os.path.join(REFERENCES, *parts), encoding="utf-8") as fh:
        return fh.read() if parts[-1].endswith(".md") else json.load(fh)


class TestStructure(unittest.TestCase):
    folders = {f["id"]: f for f in load("index.json")["folders"]}

    def test_index_matches_disk(self):
        on_disk = [d for d in os.listdir(REFERENCES)
                   if os.path.isdir(os.path.join(REFERENCES, d))]
        self.assertEqual(sorted(self.folders), sorted(on_disk))
        for fid in self.folders:
            self.assertEqual(sorted(os.listdir(os.path.join(REFERENCES, fid))),
                             FILES)

    def test_single_copy(self):
        for name in ("templates.json", "slop_bank.json"):
            self.assertFalse(os.path.exists(os.path.join(ROOT, name)))
        phrases = [e["phrase"] for e in load_entries()]
        self.assertEqual(len(phrases), len(set(phrases)))
        self.assertEqual(load("text", "techniques.json")["techniques"], [])

    def test_contracts_gates_and_variants(self):
        for fid, folder in self.folders.items():
            own = sections(load(fid, "contract.md"))
            self.assertTrue(own["role"] and own["contract"], fid)
            self.assertGreater(len(load(fid, "gate.md")), 40, fid)
            manifest = load(fid, "manifest.json")
            self.assertEqual(manifest["extends"],
                             None if fid == "_base" else "_base")
            self.assertEqual(sorted(manifest["variants"]),
                             sorted(v["id"] for v in folder["variants"]))
            for variant in manifest["variants"].values():
                self.assertTrue(variant["contract"] and variant["gate"])
        base = sections(load("_base", "contract.md"))
        self.assertIn("4.5:1", base["accessibility"])

    def test_artifact_names_are_unambiguous(self):
        names = [a.lower() for f in self.folders.values()
                 for a in f["artifacts"]]
        self.assertEqual(len(names), len(set(names)))

    def test_migrated_bank_size(self):
        self.assertGreaterEqual(len(load_entries()), 127)
        self.assertEqual(len(load_templates()["domains"]), 7)


class TestNewEntries(unittest.TestCase):
    def test_editor_domain(self):
        for raw, term in (
                ("montaggio video dinamico, ritmo serrato", "transcript-first cut"),
                ("video edit for a viral reel", "retention map"),
                ("video edit with clean audio", "-14 LUFS integrated master"),
                ("montaggio con sottotitoli accattivanti", "speech-synced captions")):
            out = transform(raw)
            self.assertEqual(out["domain"], "editor", raw)
            self.assertIn(term, out["techniques"], raw)

    def test_editor_words_do_not_capture_other_artifacts(self):
        for raw, domain in (
                ("code editor web app", "web"),
                ("customer retention dashboard", "dashboard"),
                ("website with a youtube video", "web"),
                ("text editor", "universal"),
                ("video game with loot", "game")):
            self.assertEqual(detect_domain(raw), domain, raw)

    def test_loot(self):
        out = transform("roguelike game with balanced loot")
        self.assertIn("rarity-first cascading roll", out["techniques"])
        entry = next(e for e in load_entries() if e["phrase"] == "fair loot")
        text = json.dumps(entry)
        for idea in ("rarity", "dilution", "drift", "seeded"):
            self.assertIn(idea, text)


if __name__ == "__main__":
    unittest.main()

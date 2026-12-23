"""Bank expansion (research merge): dedup, conflicts, preservation."""
import json
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from prompt_builder import transform  # noqa: E402


def bank():
    with open(os.path.join(ROOT, "slop_bank.json"), encoding="utf-8") as fh:
        return json.load(fh)["entries"]


class TestExpansion(unittest.TestCase):
    def test_counts_and_dedup(self):
        entries = bank()
        self.assertGreaterEqual(len(entries), 88)
        phrases = [e["phrase"] for e in entries]
        self.assertEqual(len(phrases), len(set(phrases)))
        owners = {}
        for e in entries:
            for alias in e.get("aliases", []):
                key = alias.lower()
                self.assertNotIn(key, owners,
                                 "alias %r owned by %s and %s"
                                 % (alias, owners.get(key), e["phrase"]))
                owners[key] = e["phrase"]
        terms = [r["term"].lower() for e in entries
                  for r in e["replacements"]]
        # freshness contract intentionally shared dashboard entries
        self.assertLessEqual(len(terms) - len(set(terms)), 1)

    def test_new_entries_reachable_by_phrase(self):
        cases = [
            ("cinematic lighting for my pirate game", "key/fill ratio"),
            ("fast website for Velvet Roast", "Core Web Vitals budget"),
            ("smart alerts for cluster dashboard", "burn-rate alerts"),
            ("cheap inference on Ryzen 7", "prefix-cache hit rate"),
            ("balanced gameplay tuning", "win/pick-rate brackets"),
            ("seo-friendly landing page website", "indexability contract"),
            ("lightweight model on my laptop", "memory fit budget"),
        ]
        for raw, term in cases:
            self.assertIn(term, transform(raw)["techniques"], raw)

    def test_feature_phrases_preserved_not_scrubbed(self):
        out = transform("website with dark mode and bento grid")
        self.assertIn("dark mode", out["prompt"])
        self.assertIn("bento grid", out["prompt"])

    def test_impactful_hero_is_web_not_game(self):
        out = transform("impactful hero for a coffee website")
        self.assertEqual(out["domain"], "web")
        self.assertTrue(set(out["techniques"]) & {"value-prop headline test", "hero media budget"})

    def test_conflict_harmonization(self):
        entries = {e["phrase"]: e for e in bank()}
        bloom = " ".join(entries["cinematic lighting"]
                         ["default_negative_constraints"])
        self.assertIn("never as art direction", bloom)
        target = entries["accessible website"]["replacements"][1]
        self.assertIn("24px AA", target["description"])
        self.assertIn("44px", target["description"])


if __name__ == "__main__":
    unittest.main()

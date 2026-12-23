"""0.3.1 bank update: real-time 3D scene entries, routing, versions."""
import json
import os
import re
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from helpers import ROOT, q  # noqa: E402
from bank_loader import load_entries  # noqa: E402
from compile import compile_brief  # noqa: E402
from index import (NEGATION_CUES, SlopIndex, detect_domain,  # noqa: E402
                   normalize_text)
from prompt_builder import transform as _transform  # noqa: E402
from route import route_artifact  # noqa: E402

VERSION = "0.3.1"
# phrase: terms added by 0.3.1
NEW = {
    "procedural trees": ["space colonization branching"],
    "cherry blossoms": ["instanced blossom cards"],
    "procedural buildings": ["split shape grammar"],
    "ambient occlusion": ["horizon-based ambient occlusion"],
    "glowing lanterns": ["budgeted lantern lights"],
    "translucency": ["thin-walled translucency"],
    "realistic water": ["depth-tinted water refraction",
                        "Fresnel-weighted water reflection"],
    "water caustics": ["sun-projected water caustics"],
    "koi fish": ["bounded fish steering", "travelling body wave"],
    "god rays": ["raymarched light shafts"],
    "falling petals": ["instanced petal budget"],
    "cinematic finish": ["ordered finishing chain"],
    "color grading": ["bounded grading LUT"],
    "vignette": ["luminance-bounded vignette"],
    "cinematic grain": ["midtone-weighted film grain"],
}
UPDATED = {
    "reduce draw calls": ["seeded per-instance variation"],
    "more pbr": ["height-derived PBR texture set"],
    "softer shadows": ["distance-scaled shadow penumbra"],
}
ADDED_ALIASES = {
    "reduce draw calls": ["instancing", "gpu instancing", "instanced meshes",
                          "mesh istanziate", "istanze gpu"],
    "more pbr": ["procedural textures", "texture procedurali",
                 "procedural pbr", "pbr materials", "materiali pbr"],
    "softer shadows": ["soft shadows", "ombre morbide", "ombre soffuse"],
}
REEL_EN = ("Three.js scene of a cherry blossom valley with instancing, soft "
           "shadows, caustics, falling petals and a cinematic finish")
REEL_IT = ("scena 3D Three.js: valle di ciliegi in fiore, lanterne di carta, "
           "caustiche, petali che cadono, finitura cinematografica")

ENTRIES = {e["phrase"]: e for e in load_entries()}
INDEX = SlopIndex.from_file()


def transform(raw):
    return _transform(raw, index=INDEX)


def scene(words, **lists):
    """A brief for a 3D scene whose one demand is `words`."""
    return dict({"request": "3d scene, " + words, "artifact": q("3d scene"),
                 "must": [q(words)]}, **lists)


def cases():
    for table in (NEW, UPDATED):
        for phrase, terms in table.items():
            for term in terms:
                rep = next(r for r in ENTRIES[phrase]["replacements"]
                           if r["term"] == term)
                yield phrase, rep


class TestAdmission(unittest.TestCase):
    """term + target + mechanism + number + constraint + observable test."""

    def test_every_added_term_is_complete(self):
        for phrase, rep in cases():
            with self.subTest(rep["term"]):
                self.assertGreaterEqual(len(rep["target"].split()), 2)
                self.assertGreaterEqual(len(rep["meaning"].split()), 5)
                mechanism, _, test = rep["description"].partition("; test: ")
                self.assertRegex(mechanism, r"\d")
                self.assertGreaterEqual(len(test.split()), 6)
                self.assertGreaterEqual(
                    len(ENTRIES[phrase]["default_negative_constraints"]), 2)

    def test_prohibitions_stay_in_the_constraints_field(self):
        # A negation word in the other fields hides the entry from itself.
        cue = re.compile(r"\b(%s)\b" % "|".join(NEGATION_CUES))
        for phrase, rep in cases():
            text = normalize_text(" . ".join(rep.values()))
            self.assertIsNone(cue.search(text), rep["term"])

    def test_names_are_unique_across_the_bank(self):
        for phrase in list(NEW) + list(UPDATED):
            mine = [phrase] + ENTRIES[phrase]["aliases"]
            self.assertEqual(len(mine), len(set(mine)), phrase)
            for other, entry in ENTRIES.items():
                if other != phrase:
                    self.assertFalse(
                        set(mine) & set([other] + entry["aliases"]),
                        (phrase, other))
        terms = [r["term"].lower() for e in ENTRIES.values()
                 for r in e["replacements"]]
        for _, rep in cases():
            self.assertEqual(terms.count(rep["term"].lower()), 1)

    def test_feature_names_are_never_scrubbed(self):
        for phrase in NEW:
            self.assertEqual(ENTRIES[phrase]["scrub"], [])
        for phrase, aliases in ADDED_ALIASES.items():
            self.assertFalse(set(aliases) & set(ENTRIES[phrase]["scrub"]))


class TestReachability(unittest.TestCase):
    def test_every_name_reaches_its_entry(self):
        """Each IT/EN name alone, through the skill and the fallback."""
        names = [(p, n) for p in NEW for n in [p] + ENTRIES[p]["aliases"]]
        names += [(p, n) for p, al in ADDED_ALIASES.items() for n in al]
        self.assertGreater(len(names), 100)
        for phrase, name in names:
            terms = set(r["term"] for r in ENTRIES[phrase]["replacements"])
            with self.subTest(name):
                out = compile_brief(scene(name))
                self.assertEqual(out["folder"], "rendering")
                self.assertIn(out["techniques"][0]["term"], terms)
                self.assertTrue(terms & set(
                    transform("3d scene, " + name)["techniques"]))

    def test_every_added_term_is_selectable_in_the_skill(self):
        for phrase, rep in cases():
            brief = scene("%s with %s" % (phrase, rep["term"]))
            terms = [t["term"] for t in compile_brief(brief)["techniques"]]
            self.assertIn(rep["term"], terms)

    def test_reel_request(self):
        for raw in (REEL_EN, REEL_IT):
            out = transform(raw)
            self.assertEqual(out["domain"], "rendering", raw)
            self.assertEqual(len(out["techniques"]), 5)
            self.assertTrue({"sun-projected water caustics",
                             "instanced petal budget",
                             "ordered finishing chain"} & set(
                                 out["techniques"]))

    def test_cinematic_finish_names_every_stage_with_limits(self):
        text = transform("3d scene, cinematic finish")["prompt"]
        # Vignette and grain are optional: a user may have ruled them out.
        for part in ("one tone map", "grade", "only if wanted vignette "
                     "<=0.5 stop", "grain sigma <=1.5%"):
            self.assertIn(part, text)


class TestProhibitions(unittest.TestCase):
    def test_a_forbidden_feature_is_not_offered_back(self):
        for phrase in NEW:
            for name in [phrase] + ENTRIES[phrase]["aliases"]:
                for ban in ("niente " + name, "no " + name):
                    brief = {"request": "3d scene, anti-aliasing, " + ban,
                             "artifact": q("3d scene"),
                             "must": [q("anti-aliasing")],
                             "forbidden": [q(name, ban)]}
                    terms = [t["term"] for t in
                             compile_brief(brief)["techniques"]]
                    self.assertEqual(terms, ["TAA history rejection"], ban)


class TestRouting(unittest.TestCase):
    def test_artifacts(self):
        for artifact, folder in (("Three.js scene", "rendering"),
                                 ("scena 3D", "rendering"),
                                 ("real-time 3D scene", "rendering"),
                                 ("website with a 3D scene", "web"),
                                 ("3D website", "web"), ("3D game", "game")):
            self.assertEqual(route_artifact(artifact)["folder"], folder)

    def test_fallback_keeps_the_artifact_over_the_effects(self):
        for raw, domain in (
                ("website in React with Three.js for Velvet Roast", "web"),
                ("Three.js website with caustics, ambient occlusion and "
                 "volumetric light", "web"),
                ("sito web per un laghetto koi", "web"),
                ("roguelike in three.js with caustics", "game"),
                ("dashboard webgl con tone mapping", "dashboard"),
                ("haiku about falling petals", "universal")):
            self.assertEqual(detect_domain(raw), domain, raw)


class TestRelease(unittest.TestCase):
    def read(self, *parts):
        with open(os.path.join(ROOT, *parts), encoding="utf-8") as fh:
            return fh.read()

    def test_versions_agree(self):
        market = json.loads(self.read(".claude-plugin", "marketplace.json"))
        self.assertEqual(market["name"], "anti-slop-local")
        for data in (json.loads(self.read(".claude-plugin", "plugin.json")),
                     market["plugins"][0],
                     json.loads(self.read("tools_bank.json")),
                     json.loads(self.read("skills", "anti-slop", "references",
                                          "index.json"))):
            self.assertEqual(data["version"], VERSION)
        self.assertIn("Version %s" % VERSION, self.read("README.md"))

    def test_readme_counts_and_commands(self):
        readme = self.read("README.md")
        self.assertIn("%d entries and %d terms" % (
            len(ENTRIES), sum(len(e["replacements"])
                              for e in ENTRIES.values())), readme)
        for text in ("claude plugin marketplace add samupitto/"
                     "anti-slop-prompt-transformer --scope user",
                     "claude plugin install anti-slop@anti-slop-local "
                     "--scope user", "/anti-slop:anti-slop "):
            self.assertIn(text, readme)

    def test_no_open_placeholders(self):
        for name in ("README.md", "REPORT.md", "PLUGIN.md"):
            self.assertNotIn("@@", self.read(name))

    def test_skill_says_how_to_run_python_on_windows(self):
        self.assertIn("py -3 -X utf8",
                      self.read("skills", "anti-slop", "SKILL.md"))


if __name__ == "__main__":
    unittest.main()

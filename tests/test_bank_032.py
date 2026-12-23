"""0.3.2 bank update: snow globe scene and agents that work in a sandbox."""
import os
import re
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from helpers import q  # noqa: E402
from bank_loader import load_entries  # noqa: E402
from compile import compile_brief  # noqa: E402
from index import (NEGATION_CUES, SlopIndex, detect_domain,  # noqa: E402
                   normalize_text)
from prompt_builder import transform as _transform  # noqa: E402

# phrase: terms added by 0.3.2
SCENE = {
    "beveled edges": ["bevel-weighted subdivision"],
    "glass dome": ["thickness-aware glass transmission"],
    "emissive windows": ["calibrated emissive panes"],
    "falling snow": ["bounded snow particle system"],
    "depth of field": ["subject-locked depth of field"],
    "bloom": ["energy-capped HDR bloom"],
}
AGENT = {
    "split brain and hands": ["brain-hands process split"],
    "ephemeral sandbox": ["ephemeral sandbox respawn"],
    "credential proxy": ["credential proxy on the server side"],
    "persistent agent state": ["append-only session log"],
    "sandbox workspace files": ["checkpointed workspace volume"],
    "sandbox cost": ["execution-seconds billing"],
    "sandbox blast radius": ["blast-radius containment"],
}
GUARDS = ("credential proxy", "sandbox cost", "sandbox blast radius")
UPDATED = {"procedural buildings": ["parametric modeling function"]}
ADDED_ALIASES = {
    "more pbr": ["physically based materials",
                 "materiali fisicamente corretti"],
    "softer shadows": ["soft shadow", "ombra morbida", "penumbra",
                       "penombra"],
    "effects pop": ["particle system", "particle systems",
                    "sistema di particelle"],
    "procedural buildings": [
        "procedural modeling", "procedural modelling",
        "modellazione procedurale", "procedural geometry",
        "geometria procedurale"],
}
# What each entry must pin down, as asked for in the brief.
PARAMETERS = {
    "beveled edges": ("bevel width", "subdivision level", "triangles"),
    "glass dome": ("IOR 1.5", "wall 2-4%", "attenuation distance"),
    "emissive windows": ("emissive 2-4x", "bloom threshold 1.0"),
    "falling snow": ("300-1500 flakes", "0.5-1.5%", "lifetime 4-8 s",
                     "gravity"),
    "depth of field": ("focal distance", "f/2.8", "bokeh radius capped",
                       "during play"),
    "bloom": ("threshold 1.0", "strength 0.2-0.5"),
    "split brain and hands": ("run_command", "read_file", "write_file",
                              "agent process stays up"),
    "ephemeral sandbox": ("fill its disk once", "0 lost messages"),
    "credential proxy": ("canary key", "env, files", "0 hits"),
    "persistent agent state": ("0 sandboxes running", "history opens"),
    "sandbox workspace files": ("loss window", "match by hash"),
    "sandbox cost": ("execution seconds and wall seconds",
                     "billed seconds <="),
    "sandbox blast radius": ("second session unaffected",),
}

ENTRIES = {e["phrase"]: e for e in load_entries()}
INDEX = SlopIndex.from_file()
TERMS = {p: set(r["term"] for r in e["replacements"])
         for p, e in ENTRIES.items()}
AGENT_TERMS = set(t for terms in AGENT.values() for t in terms)


def transform(raw, **kw):
    return _transform(raw, index=INDEX, **kw)


def names(phrase):
    return [phrase] + ENTRIES[phrase]["aliases"]


def brief(artifact, words, **lists):
    return dict({"request": "%s, %s" % (artifact, words),
                 "artifact": q(artifact), "must": [q(words)]}, **lists)


def skill_terms(data, folder=None):
    return [t["term"] for t in compile_brief(data, folder)["techniques"]]


def cases():
    for table in (SCENE, AGENT, UPDATED):
        for phrase, terms in table.items():
            for term in terms:
                yield phrase, next(r for r in ENTRIES[phrase]["replacements"]
                                   if r["term"] == term)


class TestAdmission(unittest.TestCase):
    """term + target + mechanism + number + constraint + observable test."""

    def test_every_added_term_is_complete(self):
        cue = re.compile(r"\b(%s)\b" % "|".join(NEGATION_CUES))
        for phrase, rep in cases():
            with self.subTest(rep["term"]):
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
            text = " ".join(r["description"]
                            for r in ENTRIES[phrase]["replacements"])
            for part in parts:
                self.assertIn(part, text, phrase)

    def test_names_and_terms_are_unique_across_the_bank(self):
        every = [normalize_text(n) for p in ENTRIES for n in names(p)]
        for phrase in list(SCENE) + list(AGENT) + list(ADDED_ALIASES):
            for name in names(phrase):
                self.assertEqual(every.count(normalize_text(name)), 1, name)
        terms = [r["term"].lower() for e in ENTRIES.values()
                 for r in e["replacements"]]
        for _, rep in cases():
            self.assertEqual(terms.count(rep["term"].lower()), 1)

    def test_feature_names_are_never_scrubbed(self):
        for phrase in list(SCENE) + list(AGENT):
            self.assertEqual(ENTRIES[phrase]["scrub"], [])
        for phrase, aliases in ADDED_ALIASES.items():
            self.assertFalse(set(aliases) & set(ENTRIES[phrase]["scrub"]))
        out = transform("3d scene, sistema di particelle di neve")["prompt"]
        self.assertIn("sistema di particelle di neve", out)


class TestReachability(unittest.TestCase):
    def check(self, artifact, folder, phrase, name):
        with self.subTest(name):
            out = compile_brief(brief(artifact, name))
            self.assertEqual(out["folder"], folder)
            self.assertIn(out["techniques"][0]["term"], TERMS[phrase])
            self.assertTrue(TERMS[phrase] & set(
                transform("%s, %s" % (artifact, name))["techniques"]))

    def test_every_scene_name(self):
        for phrase in SCENE:
            for name in names(phrase):
                self.check("3d scene", "rendering", phrase, name)
        for phrase, aliases in ADDED_ALIASES.items():
            for name in aliases:
                self.check("3d scene", "rendering", phrase, name)

    def test_every_agent_name(self):
        for phrase in AGENT:
            for name in names(phrase):
                self.check("AI agent backend", "_base", phrase, name)

    def test_every_added_term_is_selectable_in_the_skill(self):
        for phrase, rep in cases():
            artifact = "AI agent backend" if phrase in AGENT else "3d scene"
            self.assertIn(rep["term"], skill_terms(
                brief(artifact, "%s with %s" % (phrase, rep["term"]))))

    def test_agent_entries_reach_other_folders(self):
        data = brief("AI agent", "ephemeral sandbox")
        for folder in ("local-inference", "dashboard", "web"):
            self.assertIn("ephemeral sandbox respawn",
                          skill_terms(data, folder))

    def test_reel_requests(self):
        for raw in ("Three.js scene of a snow globe with a glass dome, "
                    "glowing windows, falling snow, beveled edges and depth "
                    "of field",
                    "scena 3D Three.js: palla di neve con cupola di vetro, "
                    "finestre illuminate, neve che cade, bordi smussati e "
                    "profondità di campo"):
            out = transform(raw)
            self.assertEqual(out["domain"], "rendering")
            self.assertEqual(set(out["techniques"]), set(
                t for p in SCENE if p != "bloom" for t in SCENE[p]))
        for raw in ("AI agent with its brain on my server and an ephemeral "
                    "sandbox, credentials never in the sandbox, history "
                    "readable with the sandbox off",
                    "agente AI con cervello sul mio server e sandbox "
                    "effimera, credenziali mai nella sandbox, storia "
                    "leggibile a sandbox spenta"):
            self.assertEqual(set(transform(raw)["techniques"][:4]), {
                "brain-hands process split", "ephemeral sandbox respawn",
                "credential proxy on the server side",
                "append-only session log"})


class TestProhibitions(unittest.TestCase):
    def test_a_forbidden_feature_is_not_offered_back(self):
        for phrase in list(SCENE) + ["effects pop"]:
            for name in names(phrase):
                for ban in ("niente " + name, "no " + name):
                    terms = skill_terms(
                        {"request": "3d scene, anti-aliasing, " + ban,
                         "artifact": q("3d scene"),
                         "must": [q("anti-aliasing")],
                         "forbidden": [q(name, ban)]})
                    self.assertEqual(terms, ["TAA history rejection"], ban)

    def test_no_bloom_keeps_the_rest_of_the_finish(self):
        out = compile_brief(brief("3d scene", "cinematic finish", **{
            "request": "3d scene, cinematic finish, no bloom",
            "forbidden": [q("bloom", "no bloom")]}))
        self.assertEqual([t["term"] for t in out["techniques"]],
                         ["ordered finishing chain"])
        self.assertIn("bloom if wanted", out["prompt"])

    def test_a_forbidden_risk_gets_its_remedy(self):
        """'No keys in the sandbox' is a request for the credential proxy."""
        for phrase in GUARDS:
            for name in names(phrase):
                for ban in ("niente " + name, "no " + name):
                    self.assertTrue(TERMS[phrase] & set(skill_terms(
                        {"request": "AI agent backend, " + ban,
                         "artifact": q("AI agent backend"),
                         "forbidden": [q(name, ban)]})), ban)
                    self.assertTrue(TERMS[phrase] & set(transform(
                        "AI agent backend, " + ban)["techniques"]), ban)

    def test_the_safety_demand_survives_the_cap_of_five(self):
        """Seen in a live session: six themes, the credentials were cut."""
        must = ["cervello sul mio server", "mani in una sandbox effimera",
                "se la sandbox crasha la sessione continua",
                "storia leggibile a sandbox spenta",
                "costo della sandbox solo durante l'esecuzione"]
        ban = "credenziali mai nella sandbox"
        out = compile_brief({
            "request": "backend per un agente AI con run_command, read_file "
                       "e write_file: " + ", ".join(must + [ban]),
            "artifact": q("backend per un agente AI"),
            "must": [q(m) for m in must], "forbidden": [q(ban)]}, "_base")
        answers = {t["quote"]: t["term"] for t in out["techniques"]}
        self.assertEqual(len(answers), 5)
        self.assertEqual(answers[ban], "credential proxy on the server side")
        self.assertEqual(answers[must[3]], "append-only session log")

    def test_a_ban_inside_the_sandbox_does_not_ban_the_sandbox(self):
        terms = skill_terms(brief("AI agent", "ephemeral sandbox", **{
            "request": "AI agent, ephemeral sandbox, credentials never in "
                       "the sandbox",
            "forbidden": [q("credentials in the sandbox",
                            "credentials never in the sandbox")]}))
        self.assertEqual(set(terms), {"ephemeral sandbox respawn",
                                      "credential proxy on the server side"})
        self.assertFalse(AGENT_TERMS & set(skill_terms(
            {"request": "AI agent, niente sandbox effimera",
             "artifact": q("AI agent"),
             "forbidden": [q("sandbox effimera",
                             "niente sandbox effimera")]})))


class TestNoLeak(unittest.TestCase):
    """Agent entries sit in _base: they must stay out of unrelated work."""

    def test_unrelated_requests(self):
        for raw in (
                "website for yoga sessions with the history of our studio",
                "hosting company website for game servers with uptime",
                "estate agent website with listings and agents contact page",
                "sito della cooperativa: storia, memoria del quartiere, "
                "foto dalla mostra",
                "pagina di accesso con credenziali, chiavi di recupero e "
                "sessione che scade",
                "puzzle game about a brain in a jar, hands on physics",
                "corso di falegnameria, cervello e mani, sito con calendario",
                "tactical game with grenades, blast radius on the grid",
                "gioco di spionaggio, storia dell'agente segreto",
                "sandbox game with crafting", "dashboard of server costs",
                "sessions", "servers"):
            for domain in (None, "web", "game", "dashboard"):
                self.assertFalse(AGENT_TERMS & set(
                    transform(raw, domain=domain)["techniques"]), raw)

    def test_sandbox_games_stay_games(self):
        self.assertEqual(detect_domain("sandbox game with crafting"), "game")
        self.assertIn("landmark sightlines",
                      transform("sandbox game with crafting")["techniques"])


if __name__ == "__main__":
    unittest.main()

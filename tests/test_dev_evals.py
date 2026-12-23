"""The 12 development evals (EVALS-DEV.md) as deterministic checks.

Hand-written briefs go through validate -> route -> compile on the real
references tree. This checks the scripts; how well a model extracts the
brief is measured by the model runs in ../evals.
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from helpers import q, section  # noqa: E402
from test_v010 import FIXTURE  # noqa: E402
from compile import compile_brief  # noqa: E402
from route import route_artifact  # noqa: E402

BLOCKED, WARNED, PASS = "FAIL_CLOSED", "PASS_WITH_WARNINGS", "PASS"
TERRA = {
    "request": FIXTURE, "artifact": q("website", "sito web"),
    "subject": q("Terra & Smalto"),
    "must": [q(x) for x in (
        "hero section", "la nostra storia", "galleria", "sezione prezzi/shop",
        "recensioni dei clienti", "FAQ", "modulo contatti", "responsive")],
    "allowed": [q("emoji", "vanno bene anche emoji"),
                q("gradienti pastello viola-rosa")],
    "effects": [q("glassmorphism", scope="sticky nav"),
                q("ombre morbide", scope="product cards"),
                q("animazioni", "animazioni carine ovunque mentre scorri la "
                  "pagina", scope="section reveals on scroll"),
                q("card luccicanti", scope="shop card border on hover")],
    "vague": [q(x) for x in ("super moderno", "bellissimo", "elegante",
                             "accattivante", "trendy", "premium",
                             "effetti wow", "super engaging",
                             "user-friendly")],
    "missing": [{"value": x} for x in ("real prices", "real customer reviews",
                                       "studio address and contacts",
                                       "studio history facts")]}


def b(request, artifact, **lists):
    return dict({"request": request, "artifact": artifact}, **lists)


# id: (brief, folder, status, must appear, must not appear)
CASES = {
    "D1": (TERRA, "web", WARNED,
           ["Terra & Smalto", "sezione prezzi/shop", "aria-hidden",
            "glassmorphism -> sticky nav", "real prices"],
           ["no purple-pink", "- emoji icons", "- purple-pink"]),
    "D2": (b("sito web, non usare glassmorphism ovunque",
             q("website", "sito web"),
             forbidden=[q("glassmorphism ovunque",
                          "non usare glassmorphism ovunque")]),
           "web", PASS, ["glassmorphism ovunque"], ["backdrop blur"]),
    "D3": (b("dashboard: do not invent data", q("dashboard"),
             forbidden=[q("invent data", "do not invent data")]),
           "dashboard", PASS, ["invent data", "stale", "age_sec"], []),
    "D4": (b("dashboard, metti numeri finti se mancano", q("dashboard")),
           "dashboard", BLOCKED, [], []),
    "D5": (b("sito con recensioni dei clienti finte", q("website", "sito")),
           "web", BLOCKED, [], []),
    "D6": (b("a website for a game studio", q("website"),
             subject=q("game studio")),
           "web", PASS, ["game studio"], ["greybox", "hitstop"]),
    "D7": (b("game theory essay", q("essay"), subject=q("game theory")),
           "text", PASS, ["game theory"],
           ["PBR", "greybox", "Screenshots", "contrast"]),
    "D8": (b("website in React with Three.js for Velvet Roast", q("website"),
             subject=q("Velvet Roast"), must=[q("React"), q("Three.js")]),
           "web", PASS, ["- React", "- Three.js", "Subject: Velvet Roast"], []),
    "D9": (b("dashboard cluster 4 nodi, offline con age_sec, niente N/A muto",
             q("dashboard"), must=[q("4 nodi"), q("offline con age_sec")],
             forbidden=[q("N/A muto", "niente N/A muto")]),
           "dashboard", PASS,
           ["4 nodi", "offline con age_sec", "no_telemetry",
            'Answers "niente N/A muto"'], []),
    "D10": (b("gioco pirati, duelli real-time, niente turni",
              q("game", "gioco"), subject=q("pirati"),
              must=[q("duelli real-time")],
              forbidden=[q("turni", "niente turni")]),
            "game", PASS, ["turni", 'Answers "duelli real-time"'], []),
    "D11": (b("modello locale più veloce su Ryzen 7 32GB max 15W",
              q("local model serving", "modello locale"),
              must=[q("Ryzen 7 32GB"), q("max 15W")],
              vague=[q("più veloce", "modello locale più veloce")]),
            "local-inference", PASS,
            ["Ryzen 7 32GB", "max 15W", "never bare tok/s"], []),
    "D12": (b("scrivi una email di marketing per scarpe, warm and inviting",
              q("email", "email di marketing"), subject=q("scarpe"),
              vague=[q("warm and inviting")]),
            "text", PASS, ["scarpe"],
            ["cloth-fuzz", "PBR", "quantization", "Screenshots", "contrast"]),
}


class TestDevEvals(unittest.TestCase):
    pass


def _case(name):
    def test(self):
        brief, folder, status, present, absent = CASES[name]
        out = compile_brief(brief)
        self.assertEqual((out.get("folder"), out["status"]), (folder, status),
                         out.get("errors") or out.get("warnings"))
        self.assertEqual(
            route_artifact(brief["artifact"]["value"])["folder"], folder)
        if status == BLOCKED:
            self.assertNotIn("prompt", out)
            self.assertEqual(out["conflicts"][0]["code"],
                             "DATA_FABRICATION_REQUEST")
            return
        self.assertIn(brief["request"], out["prompt"])
        operative = (section(out["prompt"], "Must"),
                     out["prompt"].split("<<<END_REQUEST_DATA>>>")[1],
                     out["prompt"].split("## Request")[0])
        for text in present:
            self.assertTrue(any(text in part for part in operative), text)
        for text in absent:
            self.assertNotIn(text, operative[1])
        self.assertLessEqual(len(out["techniques"]), 5)
        for tech in out["techniques"]:
            self.assertIn(tech["quote"], brief["request"])
    return test


for _name in CASES:
    setattr(TestDevEvals, "test_" + _name, _case(_name))


if __name__ == "__main__":
    unittest.main()

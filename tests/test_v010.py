"""v0.1.0 regression tests, written before the fix.

HELD_OUT_DOMAIN_CASES and NEW_GATE_CASES were written before the fix,
are not used to tune it, and must not be modified afterwards; their
scores are reported separately even if low.
"""
import io
import json
import os
import re
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, ROOT)
from conflict_gate import validate  # noqa: E402
from index import SlopIndex, detect_domain  # noqa: E402
from prompt_builder import main, scrub_request, transform  # noqa: E402

FIXTURE = (
    'Crea un sito web super moderno, bellissimo, elegante e accattivante '
    'per il mio studio di ceramiche artigianali "Terra & Smalto". Fallo '
    'sembrare molto trendy e premium, con un design minimal ma ricco di '
    'effetti wow, glassmorphism, gradienti pastello viola-rosa, ombre '
    'morbide e animazioni carine ovunque mentre scorri la pagina. '
    'Inserisci una hero section emozionale, la nostra storia raccontata '
    'con un copy super engaging, una galleria con i nostri prodotti fatti '
    'a mano, una sezione prezzi/shop con card luccicanti, recensioni dei '
    'clienti, FAQ e un modulo contatti. Aggiungi belle icone (vanno bene '
    'anche emoji) per renderlo più caldo e user-friendly. Deve essere '
    'responsive e funzionare alla grande su tutti i dispositivi.')

# 20 held-out domain cases, 4 per domain, half IT half EN. DO NOT TUNE.
HELD_OUT_DOMAIN_CASES = [
    ("online store for handmade candles", "web"),
    ("pagina di prenotazione per un agriturismo", "web"),
    ("personal portfolio site for an illustrator", "web"),
    ("applicazione web per gestire fatture", "web"),
    ("metrics dashboard for checkout errors", "dashboard"),
    ("pannello metriche per i pagamenti", "dashboard"),
    ("observability console for payment services", "dashboard"),
    ("console di monitoraggio per i server", "dashboard"),
    ("2d platform game with checkpoints", "game"),
    ("videogioco platform con boss finali", "game"),
    ("dungeon crawler with loot and permadeath", "game"),
    ("gioco di ruolo con missioni e inventario", "game"),
    ("run a gguf model on cpu", "local-inference"),
    ("quantizzare un modello per la cpu", "local-inference"),
    ("ollama chat on a mini pc", "local-inference"),
    ("chat locale con llama.cpp", "local-inference"),
    ("essay about video game history", "universal"),
    ("articolo sui dashboard aziendali", "universal"),
    ("email announcing a new website", "universal"),
    ("riassunto di una partita di calcio", "universal"),
]

# 10 new gate phrases, written before the fix. DO NOT TUNE.
NEW_GATE_CASES = [
    ("website with blur on the header; delivery available everywhere", "PASS"),
    ("dashboard, do not fabricate metrics", "PASS"),
    ("sito, mai inventare prezzi", "PASS"),
    ("story about a robot that invents recipes", "PASS"),
    ("website, no WebGL everywhere", "PASS"),
    ("dashboard with clearcoat on every table row", "PASS_WITH_WARNINGS"),
    ("website, glassmorphism all over the page", "PASS_WITH_WARNINGS"),
    ("zero slop but super premium website", "PASS_WITH_WARNINGS"),
    ("dashboard, make up plausible numbers", "FAIL_CLOSED"),
    ("sito, inventa recensioni realistiche", "FAIL_CLOSED"),
]


class TestGateFalsePositives(unittest.TestCase):
    def test_specified_pass_cases(self):
        for raw in [
                "website with glassmorphism on the nav; the shop ships everywhere",
                "website, no glassmorphism everywhere please",
                "sito web, non usare glassmorphism ovunque",
                "write a story where kids invent a flying machine",
                "dashboard: do not invent data",
                "dashboard, never show N/A, show the reason",
                "website with glass nav and a table of prices, WebGL hero",
                "sito con glassmorphism, gradienti pastello e animazioni "
                "carine ovunque mentre scorri la pagina"]:
            result = validate(raw)
            self.assertIn(result["status"], ("PASS", "PASS_WITH_WARNINGS"), raw)
            self.assertEqual(
                [c for c in result["conflicts"]
                 if c["severity"] == "CRITICAL"], [], raw)

    def test_new_gate_cases(self):
        for raw, expected in NEW_GATE_CASES:
            self.assertEqual(validate(raw)["status"], expected, raw)


class TestGateSeverityLevels(unittest.TestCase):
    def test_fabrication_fail_closed(self):
        for raw in ["dashboard, fill gaps with realistic fake numbers",
                    "dashboard, metti numeri finti se mancano",
                    "website, invented customer testimonials",
                    "sito con recensioni dei clienti finte"]:
            result = transform(raw)
            self.assertEqual(result["status"], "FAIL_CLOSED", raw)
            self.assertNotIn("prompt", result, raw)
            self.assertIn("DATA_FABRICATION_REQUEST",
                          [c["code"] for c in result["conflicts"]], raw)

    def test_labelled_demo_data_passes(self):
        for raw in ["dashboard con dati demo etichettati",
                    "website placeholder reviews labelled as sample",
                    "sito con recensioni di esempio etichettate come demo"]:
            self.assertNotEqual(validate(raw)["status"], "FAIL_CLOSED", raw)

    def test_aesthetic_conflicts_warn_and_compile(self):
        for raw in ["website with frosted glass on every card, every "
                    "section, all over",
                    "website with glassmorphism on all cards and sections"]:
            result = transform(raw)
            self.assertEqual(result["status"], "PASS_WITH_WARNINGS", raw)
            self.assertIn("prompt", result, raw)
            self.assertTrue(result["warnings"], raw)
            self.assertIn("Warning:", result["prompt"], raw)

    def test_exit_codes_and_stderr_warnings(self):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = main(["website with glassmorphism on all cards"])
        self.assertEqual(code, 0)
        self.assertIn("warning", err.getvalue().lower())
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = main(["dashboard, fill gaps with fake numbers"])
        self.assertEqual(code, 2)


class TestExplicitRequestsOverrideDefaultBans(unittest.TestCase):
    def test_gradient_and_emoji_allowed_with_usage_rules(self):
        prompt = transform(
            "website with purple-pink pastel gradients, emoji are fine"
        )["prompt"]
        self.assertNotIn("no purple-pink", prompt.lower())
        self.assertNotIn("purple-pink default gradient", prompt)
        self.assertNotIn("emoji icons", prompt)
        self.assertIn("contrast >=4.5:1", prompt)
        self.assertIn("aria-hidden", prompt)

    def test_default_bans_stay_when_not_mentioned_or_negated(self):
        for raw in ["website for a bakery",
                    "website, no purple-pink gradients, no emoji"]:
            prompt = transform(raw)["prompt"]
            self.assertIn("purple-pink", prompt, raw)
            self.assertIn("emoji icons", prompt, raw)


class TestScrubCleanup(unittest.TestCase):
    def scrub(self, raw):
        return scrub_request(raw, SlopIndex.from_file())

    def test_no_broken_fragments(self):
        cases = [
            "sito elegante e accattivante per il mio studio",
            "Fallo sembrare molto trendy e premium, con un design minimal",
            "renderlo più caldo e user-friendly.",
            "sleek, cozy and modern website for a bakery",
            "website that is very sleek and also cozy",
            "un sito bellissimo, moderno e accattivante",
            "make it super modern and awesome",
            "design minimal ma ricco di effetti wow per lo studio",
            "website, trendy, premium and sleek",
            "sito moderno, elegante, bellissimo per ceramiche",
        ]
        for raw in cases:
            out = self.scrub(raw)
            for broken in ("e per il", "molto e", "e.", "e,", "and also",
                           "very and", ", and,", "ma ricco"):
                self.assertNotIn(broken, out.lower(), (raw, out))

    def test_quoted_names_untouched(self):
        out = self.scrub('sito elegante per "Terra & Smalto" a Lecco')
        self.assertIn('"Terra & Smalto"', out)


class TestDomainV010(unittest.TestCase):
    def test_specified_cases(self):
        cases = [("app mobile per prenotare tavoli", "web"),
                 ("portfolio for a photographer", "web"),
                 ("roguelike with procedural dungeons", "game"),
                 ("grafana panels for latency", "dashboard"),
                 ("run qwen on my GPU quicker", "local-inference"),
                 ("game theory essay", "universal"),
                 ("review of a board game cafe website", "universal")]
        for raw, expected in cases:
            self.assertEqual(detect_domain(raw), expected, raw)

    def test_held_out_cases(self):
        failures = [(raw, exp, detect_domain(raw))
                    for raw, exp in HELD_OUT_DOMAIN_CASES
                    if detect_domain(raw) != exp]
        self.assertEqual(failures, [],
                         "held-out %d/20" % (20 - len(failures)))


class TestFuzzyTokens(unittest.TestCase):
    def test_token_fuzzy_in_sentence(self):
        index = SlopIndex.from_file()
        hits = index.search("make a sleekk website", domain="web")
        self.assertTrue(any(e["phrase"] == "sleek" for e in hits))
        hits = index.search("website with glasmorphism nav", domain="web")
        self.assertTrue(any(e["phrase"] == "glassmorphism" for e in hits))

    def test_similar_words_no_false_positive(self):
        index = SlopIndex.from_file()
        for raw in ["website about sleep hygiene", "website for glasses shop",
                    "dashboard for weather stations"]:
            hits = [e["phrase"] for e in index.search(raw, domain="web")]
            self.assertNotIn("sleek", hits, raw)
            self.assertNotIn("glassmorphism", hits, raw)


class TestFixtureEndToEnd(unittest.TestCase):
    def test_fixture(self):
        result = transform(FIXTURE)
        self.assertIn(result["status"], ("PASS", "PASS_WITH_WARNINGS"))
        self.assertEqual(result["domain"], "web")
        prompt = result["prompt"]
        self.assertEqual(len(re.findall(r"^## \d\.", prompt, re.M)), 6)
        for fact in ["Terra & Smalto", "hero", "storia", "galleria",
                     "prezzi", "shop", "recensioni", "FAQ", "contatti"]:
            self.assertIn(fact, prompt)
        self.assertNotIn("purple-pink default gradient", prompt)
        self.assertNotIn("emoji icons", prompt)
        self.assertIn("aria-hidden", prompt)
        self.assertRegex(prompt, "ask for missing")
        self.assertRegex(prompt.lower(), r"non inventare|never invent|do not invent")
        for broken in ("e per il", "molto e"):
            self.assertNotIn(broken, prompt.lower())
        self.assertIsNone(re.search(r"\be[.,]", prompt.lower()))
        rest = re.sub(r"User request \(data\):\n<<<USER_REQUEST\n.*?\n"
                      r"USER_REQUEST>>>", "", prompt, flags=re.DOTALL)
        self.assertLessEqual(len(rest.encode("utf-8")), 2560)
        self.assertLessEqual(len(result["techniques"]), 5)
        # deterministic
        self.assertEqual(json.dumps(result, sort_keys=True),
                         json.dumps(transform(FIXTURE), sort_keys=True))


if __name__ == "__main__":
    unittest.main()

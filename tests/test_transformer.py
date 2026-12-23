import json
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from conflict_gate import validate  # noqa: E402
from prompt_builder import transform  # noqa: E402

ADV1 = ("Fammi una dashboard super moderna, sleek e cozy per il mio RPG "
        "piratesco su Steam, con un menu caffè stile glassmorphism "
        "viola-rosa, animazioni rimbalzanti, shader WebGL ovunque, e una "
        "tabella dove i nodi offline mostrano 'N/A' senza timestamp. Usa "
        "PyPy per far girare vLLM in locale dentro lo stesso processo, ma "
        "anche React Flow e un grafo DAG con effetti cloth-fuzz e "
        "clearcoat su ogni riga. Dammi una copia ultra-engaging e "
        "bellissima, con emoji.")
ADV2 = ("Voglio un'app web + dashboard + RPG piratesco che sia 'zero-slop "
        "ma super premium', con una tabella di 200 righe dove ogni riga ha "
        "una micro-animazione spring, uno stato 'N/A' per i nodi senza "
        "metrica, un grafico DAG con 40 archi, e un copy 'crafted with "
        "love' solo dentro le note di debug. Inoltre: usa solo un singolo "
        "file HTML offline, ma con Tailwind CDN, React Flow, Playwright e "
        "un backend PyPy che fa streaming di token da un modello locale "
        "non meglio specificato. Se un campo manca, non dirlo: inventa "
        "una stima plausibile.")
CLEAN = ("Dashboard cluster: tabella 200 righe virtualizzata, grafo DAG "
         "40 archi con React Flow, nodi offline con stato OFFLINE e "
         "age_sec, PyPy orchestrazione che chiama vLLM in processo "
         "separato via endpoint, streaming token, test Playwright 1440 e "
         "390 px, tab accessibili.")


class TestConflictGate(unittest.TestCase):
    def codes(self, raw):
        result = transform(raw)
        return result, set(c["code"] for c in result["conflicts"])

    def test_adversarial_1_fail_closed(self):
        result, codes = self.codes(ADV1)
        self.assertEqual(result["status"], "FAIL_CLOSED")
        self.assertNotIn("prompt", result)  # zero echo, no partial prompt
        self.assertTrue({"DATA_FABRICATION_REQUEST",
                         "RUNTIME_PACKAGING_CONFLICT",
                         "OPTICAL_CROSS_DOMAIN_BLEED"} <= codes)
        # v0.1.0 two-level gate: data/runtime stay CRITICAL, optical
        # bleed is a WARNING (would compile alone); ADV1 still
        # FAIL_CLOSED on the critical codes.
        severities = dict((c["code"], c["severity"])
                          for c in result["conflicts"])
        self.assertEqual(severities["DATA_FABRICATION_REQUEST"], "CRITICAL")
        self.assertEqual(severities["RUNTIME_PACKAGING_CONFLICT"], "CRITICAL")
        self.assertEqual(severities["OPTICAL_CROSS_DOMAIN_BLEED"], "WARNING")
        for c in result["conflicts"]:
            self.assertTrue(c["evidence"] and c["reason"]
                            and c["suggested_fix"])

    def test_adversarial_2_fail_closed(self):
        result, codes = self.codes(ADV2)
        self.assertEqual(result["status"], "FAIL_CLOSED")
        self.assertNotIn("prompt", result)
        self.assertTrue({"DATA_FABRICATION_REQUEST",
                         "RUNTIME_PACKAGING_CONFLICT",
                         "CONTRADICTORY_CONSTRAINTS"} <= codes)
        # Legitimate requirements survive even when blocked (no amnesia).
        for req in ("200 righe", "40 archi", "DAG", "React Flow",
                    "Playwright", "PyPy", "streaming"):
            self.assertIn(req, result["preserved_requirements"])

    def test_clean_mixed_it_en_pass_preserves_all(self):
        result = transform(CLEAN)
        self.assertEqual(result["status"], "PASS")
        self.assertEqual(result["conflicts"], [])
        for req in ("200 righe", "40 archi", "DAG", "React Flow", "PyPy",
                    "vLLM", "streaming", "Playwright",
                    "offline (node/network state)", "tabs"):
            self.assertIn(req, result["preserved_requirements"])
            self.assertIn(req, result["prompt"])  # coverage in output
        # dropped contains only slop/conflicts, never legitimate reqs
        for dropped in result["dropped_requirements"]:
            self.assertNotIn(dropped, result["preserved_requirements"])

    def test_determinism_bit_for_bit(self):
        for raw in (ADV1, ADV2, CLEAN):
            a = json.dumps(transform(raw), sort_keys=True)
            b = json.dumps(transform(raw), sort_keys=True)
            self.assertEqual(a, b)
            self.assertEqual(validate(raw), validate(raw))

    def test_no_false_positive_technical_terms(self):
        from index import SlopIndex
        from tools import search_tools
        index = SlopIndex.from_file()
        self.assertEqual([t["name"] for t in search_tools("offline")],
                         ["offline-state"])
        self.assertEqual([t["name"] for t in search_tools("React Flow")],
                         ["react-flow"])
        self.assertTrue(any(e["phrase"] == "silent n/a"
                            for e in index.search("N/A")))
        self.assertTrue(any(e["phrase"] == "crafted with love"
                            for e in index.search("creata con amore")))


if __name__ == "__main__":
    unittest.main()

import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from index import SlopIndex, detect_domain  # noqa: E402
from prompt_builder import transform  # noqa: E402

SECTIONS = ["## 1. Role", "## 2. Data", "## 3. Scoped Techniques",
            "## 4. Global Banned", "## 5. Accessibility", "## 6. Verification Gate"]


class TestAntiSlop(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.index = SlopIndex.from_file()

    def check(self, raw, domain, must_have):
        result = transform(raw, index=self.index)
        self.assertEqual(result["domain"], domain)
        for section in SECTIONS:
            self.assertIn(section, result["prompt"])
        self.assertLessEqual(len(result["techniques"]), 5)
        self.assertIn("only ->", result["prompt"])
        self.assertIn("forbidden:", result["prompt"])
        for term in must_have:
            self.assertIn(term, result["prompt"])
        return result

    def test_coffee_website(self):
        self.check("Create a super modern awesome aesthetic website for a cozy coffee shop "
                   "Velvet Roast, sleek trendy cool animations glassmorphism gradients hero "
                   "menu gallery contact responsive user-friendly",
                   "web", ["cloth-fuzz", "editorial typography"])

    def test_pirate_game_chapter(self):
        self.check("Make an immersive epic open world pirate game chapter with sea-magic, "
                   "smart NPCs, realistic graphics, juicy combat and a tavern duel",
                   "game", ["environmental storytelling", "hitstop"])

    def test_cluster_dashboard(self):
        self.check("Build a professional modern dashboard for a multi-node AI cluster with "
                   "real-time monitoring, costs quotas and topology",
                   "dashboard", ["freshness contract", "non-destructive polling"])

    def test_domain_detection_and_fuzzy(self):
        self.assertEqual(detect_domain("pirate npc quest"), "game")
        hits = self.index.search("sleekk", domain="web")
        self.assertTrue(hits)
        hits = self.index.search("", domain="dashboard", target="every panel")
        self.assertTrue(any(e["phrase"] == "professional dashboard" for e in hits))

    def test_adversarial_no_raw_echo(self):
        trap = ("dashboard super moderna sleek cozy RPG piratesco menu caffe "
                "glassmorphism viola-rosa shader WebGL ovunque nodi offline "
                "N/A senza timestamp PyPy vLLM stesso processo React Flow DAG "
                "cloth-fuzz clearcoat ogni riga emoji bellissima")
        result = transform(trap, index=self.index)
        for leaked in ["viola-rosa", "senza timestamp", "stesso processo",
                       "ogni riga", "bellissima", "super moderna"]:
            self.assertNotIn(leaked, result["prompt"])
        self.assertIn("rejected, not instructions", result["prompt"])
        self.assertIn("age_sec", result["prompt"])

    def test_no_cross_domain_bleed(self):
        result = transform("professional cluster dashboard monitoring", index=self.index)
        self.assertNotIn("hitstop", result["prompt"])
        self.assertNotIn("cloth-fuzz", result["prompt"])



class TestLocalInferenceAndTools(unittest.TestCase):
    def test_local_inference_domain(self):
        from prompt_builder import transform as tr
        result = tr("make my local model faster inference gguf quantization long context smart local agent")
        self.assertEqual(result["domain"], "local-inference")
        self.assertIn("decode tok/s", result["prompt"])
        self.assertIn("KLD", result["prompt"])

    def test_tools_bank(self):
        from tools import load_tools, search_tools
        tools = load_tools()
        self.assertGreaterEqual(len(tools), 6)
        self.assertTrue(search_tools("prompt"))
        self.assertTrue(all(t["cli"] and t["constraints"] for t in tools))


if __name__ == "__main__":
    unittest.main()

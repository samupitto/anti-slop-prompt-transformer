"""Defects a plugin-validator pass reproduced on 0.3.0."""
import json
import os
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from helpers import SCRIPTS, q
from check_prompt import _orders_todo
from validate_brief import validate_brief


def rules(name, text):
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, name)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
        out = subprocess.run([sys.executable, os.path.join(
            SCRIPTS, "detect_slop.py"), path], capture_output=True, text=True)
    return out.stdout


class Detector(unittest.TestCase):
    def test_scroll_and_metric_card_do_not_excuse_invented_data(self):
        for code in ('addEventListener("scroll",()=>{ revenue.textContent = Math.random()*1000 })',
                     'document.querySelector(".metric-card").textContent = Math.random()*100',
                     'critical.textContent = "revenue " + Math.random()'):
            self.assertIn("[invented-data]", rules("a.js", code), code)

    def test_real_game_randomness_is_left_alone(self):
        for code in ("function rollDice(users){ return Math.random()*6 }",
                     "const drawCard = users => deck[Math.random()*52|0]",
                     "spawnEnemy(Math.random(), rating)",
                     "if (Math.random() < criticalHit) growth++"):
            self.assertNotIn("[invented-data]", rules("a.js", code), code)

    def test_row_is_a_whole_name_part(self):
        for sel in (".arrow", ".browser-frame", ".narrow-panel", ".growth"):
            self.assertNotIn("[glass-on-table-row]", rules(
                "a.css", sel + " { backdrop-filter: blur(4px); }"), sel)
        for sel in (".row", ".table-row", ".row-item", ".tableRow", "tr"):
            self.assertIn("[glass-on-table-row]", rules(
                "a.css", sel + " { backdrop-filter: blur(4px); }"), sel)

    def test_colour_transitions_do_not_move_layout(self):
        for prop in ("border-top-color", "border-left-color"):
            self.assertNotIn("[layout-shifting-animation]", rules(
                "a.css", ".a { transition: %s .2s; }" % prop), prop)
        for prop in ("max-height", "margin-top", "border-top-width", "left"):
            self.assertIn("[layout-shifting-animation]", rules(
                "a.css", ".a { transition: %s .2s; }" % prop), prop)


class Brief(unittest.TestCase):
    def errors(self, request, value, quote):
        return validate_brief({"request": request, "artifact": {
            "value": "website", "quote": "website"}, "must": [q(value, quote)]})

    def test_figures_currency_and_other_alphabets_are_compared(self):
        for case in (("website, version 1.5", "version 5.1", "version 1.5"),
                     ("website, menu 10€", "menu $10", "menu 10€"),
                     ("website, галерея", "магазин", "галерея")):
            self.assertTrue(self.errors(*case), case)

    def test_faithful_values_still_pass(self):
        for case in (("website, version 1.5", "version 1.5", "version 1.5"),
                     ("website, open at 19:30", "open 19.30", "open at 19:30"),
                     ("website, menu 10€", "menu €10", "menu 10€"),
                     ("website, галерея", "галерея", "галерея")):
            self.assertFalse(self.errors(*case), case)


class Prompt(unittest.TestCase):
    def test_a_negation_elsewhere_does_not_excuse_a_todo(self):
        for text in ("Write TODO where the price is not known.",
                     "Scrivi TODO dove il prezzo non è noto.",
                     "If the price is not known, write TODO.",
                     "Se il prezzo non è noto: scrivi «da completare»."):
            self.assertTrue(_orders_todo(text), text)
        for text in ("No TODO on the page.", "TODO never appears.",
                     "Nessun TODO visibile.", "Never write TODO.",
                     # word for word shapes from three real sessions
                     "Non mostrare mai un vuoto: niente trattini, «da completare», TODO o riquadri vuoti.",
                     "Never show a gap: no TODO, \"to be completed\", dashes or empty frames."):
            self.assertFalse(_orders_todo(text), text)


if __name__ == "__main__":
    unittest.main()

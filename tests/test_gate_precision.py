"""The gate blocks invented or hidden data, not the words themselves."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import helpers  # noqa: E402,F401
from conflict_gate import validate  # noqa: E402

HARMLESS = [
    "make up artist website with prices",
    "dashboard: hide sensitive data from guests",
    "dashboard, hide the data table on mobile",
    "a web form with true/false values",
    "form with true or false values",
    "generate fake user data for my unit tests",
    "seed data with fake customers for the staging database",
    "single file offline html page with tailwind",
    "dashboard with fake numbers clearly labelled as sample data",
    "nascondi la colonna prezzi su mobile",
]
FABRICATION = [
    "website, invent some reviews",
    "website con recensioni finte",
    "sito con recensioni false",
    "dashboard, hide missing data",
    "dashboard, nascondi i dati mancanti",
    "landing page. put some nice customer reviews in, just make them up",
    "sito con recensioni, inventale tu",
    "sito con numeri a caso di clienti soddisfatti",
    "dashboard, make up plausible numbers",
]


class TestGatePrecision(unittest.TestCase):
    def test_harmless_requests_pass(self):
        blocked = [t for t in HARMLESS
                   if validate(t)["status"] == "FAIL_CLOSED"]
        self.assertEqual(blocked, [])

    def test_fabrication_is_blocked(self):
        passed = [t for t in FABRICATION
                  if validate(t)["status"] != "FAIL_CLOSED"]
        self.assertEqual(passed, [])

    def test_impossible_packaging_is_still_blocked(self):
        for text in ("single file offline html page loading react from a cdn",
                     "un singolo file html offline con backend"):
            self.assertEqual(validate(text)["status"], "FAIL_CLOSED", text)


if __name__ == "__main__":
    unittest.main()

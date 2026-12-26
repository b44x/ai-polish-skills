#!/usr/bin/env python3
"""Regression tests for Polish-aware catalogue search (inflection, synonyms, noise)."""

import sys
import unittest
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

import cli  # noqa: E402
import search_index as si  # noqa: E402

SKILLS = cli.get_all_skills()


def names(query):
    by_id = {id(m): n for n, m in SKILLS.items()}
    return [by_id[id(m)] for m in si.search(query, SKILLS)]


class Normalisation(unittest.TestCase):
    def test_diacritics_and_case(self):
        self.assertEqual(si.normalize("ŁÓDŹ Żółć"), "lodz zolc")

    def test_inflected_forms_share_stem(self):
        forms = ["mieszkanie", "mieszkania", "mieszkaniach", "mieszkaniami", "mieszkaniu"]
        self.assertEqual({si.stem(f) for f in forms}, {"mieszkan"})
        self.assertEqual(si.stem("przelewem"), si.stem("przelew"))

    def test_short_words_keep_minimum_stem(self):
        self.assertEqual(si.stem("lek"), "lek")
        self.assertEqual(si.stem("krs"), "krs")


class Ranking(unittest.TestCase):
    def test_reported_zero_result_queries(self):
        # Queries reported as returning nothing on the website.
        self.assertIn("nieruchomosci", names("mieszkanie"))
        self.assertIn("cert-pl", names("oszustwo"))
        self.assertIn("biala-lista", names("przelew"))

    def test_singular_and_plural_agree(self):
        self.assertEqual(set(names("mieszkanie")), set(names("mieszkania")))
        self.assertEqual(names("przelew")[:1], names("przelewy")[:1])

    def test_question_words_do_not_pull_unrelated_skills(self):
        self.assertEqual(names("gdzie na rezonans"), ["nfz"])

    def test_exact_name_first(self):
        for name in ("krs", "nbp", "smog", "sejm"):
            self.assertEqual(names(name)[0], name)

    def test_natural_phrases(self):
        self.assertEqual(names("sprawdź kontrahenta przed przelewem")[0], "kontrahent")
        self.assertEqual(names("do kiedy zus")[0], "terminy")
        self.assertEqual(names("jakość powietrza")[0], "smog")
        self.assertEqual(names("gdzie jest moja paczka")[0], "inpost")

    def test_nonsense_returns_nothing(self):
        self.assertEqual(names("xyzzy"), [])
        self.assertEqual(names("   "), [])

    def test_registry_exports_rules(self):
        meta = si.registry_search_metadata()
        self.assertEqual(meta["min_stem_length"], si.MIN_STEM)
        self.assertTrue(any("oszustwo" in group for group in meta["synonyms"]))


if __name__ == "__main__":
    unittest.main()

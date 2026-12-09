"""Outside theories' stated predictions (data/external_theories/) and their live scoring."""

import json
import re
import unittest
from fractions import Fraction

from tests.helpers import connect
from toedata import external, store
from toedata.exact import parse_printed

SHA = re.compile(r"^[0-9a-f]{40}$")
NAME = re.compile(r"^(?:[A-Za-z0-9._-]+__[A-Za-z0-9._-]+|literature__[a-z0-9-]+)\.jsonl$")


class Rows(unittest.TestCase):
    def test_shape(self):
        seen = set()
        for path, r in store.files("external_theories"):
            with self.subTest(r["id"]):
                self.assertRegex(path.name, NAME)
                self.assertEqual(tuple(r.keys()), store.EXTERNAL_KEYS)
                self.assertEqual(tuple(r["origin"].keys()), store.ORIGIN_KEYS)
                self.assertNotIn(r["id"], seen)
                seen.add(r["id"])
                self.assertTrue(r["id"].startswith(f"ext.{path.stem}."))
                self.assertIn(r["genuineness"], store.GENUINENESS)
                self.assertEqual(r["redistribution"], "referenced")
                self.assertTrue(r["value_text"] and r["quote"] and r["url"])
                self.assertLessEqual(len(r["quote"]), 300, "short excerpts only")
                self.assertIsInstance(r["flags"], list)
                if r["origin"]["repo"] != "literature":
                    self.assertRegex(r["origin"]["commit"], SHA)
                    self.assertIn(r["origin"]["commit"], r["permalink"], "permalink is pinned to the commit")
                    self.assertTrue(r["permalink"].startswith("https://github.com/" + r["candidate"] + "/blob/"))
                else:
                    self.assertRegex(r["paper"], r"arXiv:|doi")

    def test_nothing_scored_is_stored(self):
        for _, r in store.files("external_theories"):
            text = json.dumps(r)
            for key in ("\"z\"", "\"z_min\"", "classification", "raw_class", "comparisons"):
                self.assertNotIn(key, text, r["id"])

    def test_exact_value_is_the_parse_of_the_reading(self):
        for _, r in store.files("external_theories"):
            v, status = parse_printed(r["value_reading"])
            self.assertEqual(status, r["value_exact_status"], r["id"])
            self.assertEqual(status, "ok", r["id"])
            self.assertEqual(Fraction(r["value_exact"]), v, r["id"])
            if r["value_reading_basis"] == "as printed":
                clean = r["value_text"].replace("!", " ").replace("≈", "").strip().strip('"')
                self.assertEqual(r["value_reading"], clean, r["id"])

    def test_compared_measurements_exist_and_are_active(self):
        meas = external.measurements()
        for _, r in store.files("external_theories"):
            for ref in r["compares_to"]:
                self.assertIn(ref, meas, f"{r['id']} -> {ref}")

    def test_survey_flags_are_kept(self):
        rows = store.external_theories()
        def flagged(cand, qty, word):
            return any(r["candidate"] == cand and r["quantity"] == qty and any(word in f for f in r["flags"]) for r in rows)
        self.assertTrue(flagged("Panta-Rhei-Research/site", "D/H", "internal_inconsistency"))
        self.assertTrue(flagged("MettaMazza/SFT-v3", "Omega_m", "internal_inconsistency"))
        self.assertTrue(flagged("NachoPeinador/Arithmetic-Vacuum-Alpha", "1/alpha(0)", "CODATA 2022"))
        self.assertTrue(flagged("Trinity-S-AI-DNA/trinity", "m_p/m_e", "6π⁵"))

    def test_db_holds_every_row(self):
        conn = connect()
        rows = store.external_theories()
        self.assertEqual(conn.execute("SELECT COUNT(*) FROM external_theory").fetchone()[0], len(rows))
        self.assertEqual(conn.execute("SELECT COUNT(*) FROM external_theory_match").fetchone()[0],
                         sum(len(r["compares_to"]) for r in rows))
        self.assertEqual(conn.execute(
            "SELECT COUNT(*) FROM external_theory_side_by_side WHERE measured_printed IS NULL").fetchone()[0], 0)


class Scoring(unittest.TestCase):
    M = {"value": Fraction(10), "plus": Fraction(2), "minus": Fraction(1), "limit": None}

    def test_side_facing_the_prediction(self):
        self.assertEqual(external.score_one(Fraction(12), None, self.M)["z"], 1)
        self.assertEqual(external.score_one(Fraction(8), None, self.M)["z"], -2)

    def test_exact_boundaries_sit_in_the_lower_class(self):
        self.assertEqual(external.score_one(Fraction(12), None, self.M)["raw_class"], "verified_1sigma")
        self.assertEqual(external.score_one(Fraction(8), None, self.M)["raw_class"], "verified_2sigma")
        self.assertEqual(external.score_one(Fraction(7), None, self.M)["raw_class"], "tension_2to3sigma")
        self.assertEqual(external.classify_z(Fraction(3) + Fraction(1, 10 ** 30)), "falsified")

    def test_circular_cannot_verify_but_can_be_falsified(self):
        for g in ("fit", "input", "selected_relation"):
            self.assertEqual(external.apply_rule("verified_1sigma", g), "not_testable_circular")
            self.assertEqual(external.apply_rule("tension_2to3sigma", g), "not_testable_circular")
            self.assertEqual(external.apply_rule("falsified", g), "falsified")
        for g in ("output_claimed", "conditional"):
            self.assertEqual(external.apply_rule("verified_1sigma", g), "verified_1sigma")

    def test_print_precision(self):
        self.assertEqual(external.half_ulp("137.036"), Fraction(1, 2000))
        self.assertEqual(external.half_ulp("2.52 × 10⁻⁵"), Fraction(1, 2) * Fraction(1, 10 ** 7))
        self.assertIsNone(external.half_ulp("137"))
        self.assertIsNone(external.half_ulp("3/13"))
        m = {"value": Fraction("137.035999177"), "plus": Fraction("0.000000021"),
             "minus": Fraction("0.000000021"), "limit": None}
        self.assertEqual(external.score_one(Fraction("137.036"), Fraction(1, 2000), m)["raw_class"],
                         "not_testable_print_precision")

    def test_limits(self):
        up = {"value": Fraction(12, 100), "plus": None, "minus": None, "limit": "upper"}
        self.assertEqual(external.score_one(Fraction(6, 100), None, up)["raw_class"], "within_upper_limit")
        self.assertEqual(external.score_one(Fraction(13, 100), None, up)["raw_class"], "above_upper_limit")

    def test_report_is_current(self):
        self.assertEqual(external.main(["--check"]), 0)


if __name__ == "__main__":
    unittest.main()

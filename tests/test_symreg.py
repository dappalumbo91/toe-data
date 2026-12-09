"""symreg: code-correctness checks only (parser, unit check, scoring, splits, nulls, lock). Results never fail a test."""
import math
import random
import unittest
from pathlib import Path

from symreg import config as C
from symreg import design as DS
from symreg import expr as E
from symreg import stats as S

ROOT = Path(__file__).resolve().parent.parent
CFG = ROOT / "symreg" / "configs" / "pilot_fast_v1.json"
VD = {"F": {"F": 1}, "W": {"T": 1}, "N": {}}


class Parser(unittest.TestCase):
    def test_parse_and_eval(self):
        n = E.parse("(F * 0.5) + exp(W / 2.0) - -1e-1")
        self.assertAlmostEqual(E.evaluate(n, {"F": 2.0, "W": 2.0}), 1.0 + math.e + 0.1)

    def test_precedence_and_power(self):
        self.assertAlmostEqual(E.evaluate(E.parse("2 + 3 * 4 ^ 2"), {}), 50.0)
        self.assertAlmostEqual(E.evaluate(E.parse("-2 ^ 2"), {}), -4.0)
        self.assertAlmostEqual(E.evaluate(E.parse("square(sqrt(9.0))"), {}), 9.0)

    def test_constants_and_replacement(self):
        n = E.parse("1.5 * F + 2.5")
        self.assertEqual(E.constants(n), [1.5, 2.5])
        self.assertAlmostEqual(E.evaluate(n, {"F": 2.0}, params=[1.0, 0.0]), 2.0)

    def test_complexity_matches_pysr_count(self):
        self.assertEqual(E.complexity(E.parse("F_prev / 19.26073")), 3)
        self.assertEqual(E.complexity(E.parse("(exp(W / 21.4) * F) / 20.7")), 8)
        self.assertEqual(E.variables(E.parse("F * exp(W)")), {"F", "W"})

    def test_bad_input(self):
        with self.assertRaises(ValueError):
            E.parse("F +* 2")


class Units(unittest.TestCase):
    def test_unlike_sum_rejected(self):
        self.assertFalse(E.units_ok(E.parse("F + W"), VD, {"T": 1}))

    def test_constant_absorbs_units(self):
        self.assertTrue(E.units_ok(E.parse("F / 19.2"), VD, {"T": 1}))
        self.assertTrue(E.units_ok(E.parse("0.3 * F + W"), VD, {"T": 1}))

    def test_wrong_output_unit(self):
        self.assertFalse(E.units_ok(E.parse("F * W"), VD, {"T": 1}))
        self.assertFalse(E.units_ok(E.parse("exp(0.2 * F)"), VD, {"T": 1}))
        self.assertTrue(E.units_ok(E.parse("W * exp(0.2 * F)"), VD, {"T": 1}))

    def test_transcendental_needs_dimensionless(self):
        self.assertFalse(E.units_ok(E.parse("W * exp(F)"), VD, {"T": 1}))
        self.assertTrue(E.units_ok(E.parse("W * log(F / 3.0)"), VD, {"T": 1}))
        self.assertTrue(E.units_ok(E.parse("W * exp(N)"), VD, {"T": 1}))

    def test_powers(self):
        self.assertTrue(E.units_ok(E.parse("sqrt(W * W)"), VD, {"T": 1}))
        self.assertTrue(E.units_ok(E.parse("square(sqrt(W))"), VD, {"T": 1}))
        self.assertFalse(E.units_ok(E.parse("square(W)"), VD, {"T": 1}))
        self.assertFalse(E.units_ok(E.parse("W ^ N"), VD, {"T": 1}))


class Stats(unittest.TestCase):
    def test_mdl_prefers_simple_when_fit_equal(self):
        a = S.mdl_bic(100.0, 500, 1, 3, 12)
        b = S.mdl_bic(100.0, 500, 3, 9, 12)
        self.assertLess(a, b)
        self.assertEqual(S.select([{"score": b, "complexity": 9}, {"score": a, "complexity": 3}])["complexity"], 3)

    def test_neg2loglik(self):
        self.assertAlmostEqual(S.neg2loglik("log_gauss", [1.0, math.e], [math.e, 1.0]), 2 * math.log(1.0))
        self.assertEqual(S.neg2loglik("log_gauss", [1.0], [-1.0]), math.inf)
        self.assertAlmostEqual(S.neg2loglik("poisson", [0.0, 2.0], [1.0, 2.0]), 2 * (1 + 2 - 2 * math.log(2) + math.log(2)))

    def test_skill(self):
        self.assertAlmostEqual(S.skill_log([1, 2, 4], [1, 2, 4], [2, 2, 2]), 1.0)
        self.assertAlmostEqual(S.skill_log([1, 2, 4], [2, 2, 2], [2, 2, 2]), 0.0)

    def test_null_p_and_holm(self):
        self.assertAlmostEqual(S.null_p(0.5, [0.1] * 99), 0.01)
        self.assertAlmostEqual(S.null_p(0.0, [0.1, None, -1.0]), 0.5)
        h = S.holm({"a": 0.01, "b": 0.04, "c": 0.03})
        self.assertAlmostEqual(h["a"], 0.03)
        self.assertAlmostEqual(h["c"], 0.06)
        self.assertAlmostEqual(h["b"], 0.06)


class Design(unittest.TestCase):
    def test_time_split_and_folds(self):
        days = [1, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
        tr, te = DS.time_split(days, 0.6)
        self.assertEqual(tr, {1, 2, 3, 4, 5, 6})
        self.assertEqual(te, {7, 8, 9, 10})
        folds = DS.day_folds(days, 5)
        self.assertEqual(set().union(*folds), set(days))
        self.assertEqual(sum(len(f) for f in folds), 10)

    def test_permutation_keeps_each_days_waits(self):
        rows = [{"day": d, "X": {}, "y": float(i)} for i, d in enumerate([1, 1, 1, 2, 2, 3])]
        p = DS.permute_within_day(rows, 3)
        for d in (1, 2, 3):
            self.assertEqual(sorted(r["y"] for r in rows if r["day"] == d), sorted(r["y"] for r in p if r["day"] == d))
        self.assertEqual(p, DS.permute_within_day(rows, 3))

    def test_injection_share(self):
        rng = random.Random(0)
        rows = [{"day": i % 10, "X": {"F": math.exp(rng.gauss(0, 1))}, "y": math.exp(rng.gauss(0, 1))} for i in range(20000)]
        inj = DS.inject(rows, set(range(10)), "F", 0.5, 1)
        lx = [math.log(r["X"]["F"]) for r in inj]
        ly = [math.log(r["y"]) for r in inj]
        mx, my = S.mean(lx), S.mean(ly)
        r = sum((a - mx) * (b - my) for a, b in zip(lx, ly)) / math.sqrt(sum((a - mx) ** 2 for a in lx) * sum((b - my) ** 2 for b in ly))
        self.assertAlmostEqual(r * r, 0.5, delta=0.02)

    def test_powerlaw_fit_recovers_index(self):
        rng = random.Random(5)
        f = DS.powerlaw_sample(2.0, 0.05, 50.0, 20000, rng)
        self.assertAlmostEqual(DS.powerlaw_fit(f, 0.05, 50.0), 2.0, delta=0.03)

    def test_histogram(self):
        cfg = {"fluence_lo_Jyms": 0.1, "bin_width_dex": 1.0, "n_bins": 2}
        c, n = DS.histogram(cfg, [0.1, 0.5, 2.0, 50.0])
        self.assertEqual(n, [2, 1])
        self.assertAlmostEqual(c[0], math.sqrt(0.1 * 1.0))

    def test_real_tables_shape(self):
        cfg = C.load(CFG)["data"]
        t = DS.wait_tables(cfg)
        self.assertTrue(all(r["y"] < 1.0 for r in t["wait_inside"]))
        self.assertTrue(all(r["y"] >= 1.0 and r["X"]["N_open"] >= 1 for r in t["wait_between"]))
        self.assertGreater(len(t["wait_inside"]) + len(t["wait_between"]), 1500)


class Lock(unittest.TestCase):
    def test_config_is_locked_and_unchanged(self):
        ent = C.lock_entries()
        for name, e in ent.items():
            self.assertEqual(C.sha256(ROOT / "symreg" / "configs" / name), e["sha256"], name)
            self.assertTrue(e["locked"] and e["reason"], name)

    def test_config_keys(self):
        cfg = C.load(CFG)
        for k in ("data", "targets", "split", "search", "units", "selection", "nulls", "survival_rule", "injection", "llm"):
            self.assertIn(k, cfg)
        self.assertFalse(cfg["llm"]["used"])


if __name__ == "__main__":
    unittest.main()


class Report(unittest.TestCase):
    def test_results_match_locked_config_and_data(self):
        from symreg import report as R
        from symreg import run_pysr as RP
        res = R.load_results()
        self.assertIsNotNone(res)
        self.assertEqual(res["config_sha256"], C.lock_entries()["pilot_fast_v1.json"]["sha256"])
        self.assertEqual(res["design_sha256"], RP.design_hash(C.load(CFG)))
        self.assertEqual(len(res["runs"]), len(RP.tasks(C.load(CFG))))

    def test_report_is_current(self):
        from symreg import __main__ as M
        self.assertEqual(M.main(["--check"]), 0, "run `python -m symreg` and commit reports/symreg_pilot.*")

    def test_marked_report_only(self):
        self.assertIn("REPORT-ONLY", (ROOT / "reports" / "symreg_pilot.md").read_text(encoding="utf-8"))


class Residuals(unittest.TestCase):
    ROWS = [{"group": g, "z": float(i), "inputs": {"a": float(i % 3), "b": (None if i == 4 else 1.0)}} for i, g in
            enumerate(["A", "A", "A", "B", "B", "C", "D", "D", "E", "F"])]

    def test_folds(self):
        from symreg import residuals as RS
        each = RS.group_folds(self.ROWS, "each", 0)
        self.assertEqual(len(each), 6)
        bal = RS.group_folds(self.ROWS, "balanced", 3)
        self.assertEqual(set().union(*bal), {"A", "B", "C", "D", "E", "F"})
        self.assertEqual(sum(len(f) for f in bal), 6)

    def test_missing_inputs_never_filled(self):
        from symreg import residuals as RS
        self.assertEqual(len(RS.complete(self.ROWS, ["a", "b"])), 9)
        self.assertEqual(len(RS.complete(self.ROWS, ["a"])), 10)

    def test_shuffle_keeps_residuals(self):
        from symreg import residuals as RS
        s = RS.shuffle_z(self.ROWS, 1)
        self.assertEqual(sorted(r["z"] for r in s), sorted(r["z"] for r in self.ROWS))
        self.assertEqual([r["inputs"] for r in s], [r["inputs"] for r in self.ROWS])

    def test_chi2(self):
        self.assertAlmostEqual(S.neg2loglik("chi2", [1.0, -2.0], [0.0, 0.0]), 5.0)

    def test_v2_snapshot_locked(self):
        e = C.lock_entries()["resid_v2.json"]
        self.assertEqual(C.sha256(ROOT / "symreg" / "results" / "resid_v2_tables.json"), e["tables_sha256"])
        cfg = C.load(ROOT / "symreg" / "configs" / "resid_v2.json")
        self.assertRegex(cfg["origin_main_sha_at_lock"], r"^[0-9a-f]{40}$")

    def test_sources_registered(self):
        from symreg.sources import SOURCES
        for k, s in SOURCES.items():
            self.assertTrue(s["cite"] and s["url"] and s["printed"], k)

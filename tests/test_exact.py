import unittest
from fractions import Fraction

from tests.helpers import ROOT  # noqa: F401
from toedata.exact import parse_printed


class ParsePrinted(unittest.TestCase):
    def check(self, text, expected, status="ok"):
        value, st = parse_printed(text)
        self.assertEqual(st, status, text)
        self.assertEqual(value, None if expected is None else Fraction(expected), text)

    def test_forms(self):
        self.check("7294.299 541 71", "7294.29954171")
        self.check("6.644 657 3450 e-27", "6.6446573450e-27")
        self.check("879.4 ± 0.6 s", "879.4")
        self.check("(25.47 ± 0.29) × 10^-6", "25.47e-6")
        self.check("1165920705(148) × 10^-12", "1165920705e-12")
        self.check("−1.00(12) × 10^-19 mm^-1", "-1.00e-19")
        self.check("> 2.4 × 10^34 yr", "2.4e34")
        self.check("299_792_458", "299792458")
        self.check("10 973 731.568 157", "10973731.568157")
        self.check("+2.513 +0.021 −0.019 × 10^-3 eV^2", "2.513e-3")
        self.check("(1.6 ± 0.3) × 10⁻¹⁰", "1.6e-10")
        self.check("22/7", "22/7")
        self.check("1.054 571 817... e-34", None, "printed_truncated")
        self.check("", None, "empty")
        self.check("n/a", None, "no_number")

    def test_ledger_exact_agrees_with_stored_float(self):
        from tests.helpers import connect
        conn = connect()
        rows = conn.execute(
            "SELECT m.value_real, e.value_exact, e.value_exact_status FROM measurement m JOIN measurement_exact e ON e.measurement_id = m.id"
        ).fetchall()
        self.assertEqual(len(rows), conn.execute("SELECT COUNT(*) FROM measurement").fetchone()[0])
        for real, exact, status in rows:
            if status == "ok":
                self.assertTrue(abs(float(Fraction(exact)) - real) <= 1e-12 * abs(real) or real == exact == 0)
            else:
                self.assertIn(status, {"printed_truncated"})


if __name__ == "__main__":
    unittest.main()

"""Recompute every ledger number from a named rule.

These functions are written again, on purpose. They read measurements,
quotes, closures, and failures. They do not import established.py or the
degree variables in failures.py. A mismatch raises before the build commits.

This is the ledger's verification gate. It checks the arithmetic that is
stored. It does not derive a new constant, and it does not write prediction.
"""

from __future__ import annotations

import math
import sqlite3

RULES: tuple[tuple[int, str, str, str], ...] = (
    (
        1,
        "quadrature",
        "Uncorrelated difference",
        "z = (a − b) / sqrt(σa² + σb²). Each σ is unc_plus. The inputs of every stored use of this rule are symmetric, so unc_minus would give the same σ. This is the rule for two stored numbers. It is not the v_score side choice.",
    ),
    (
        2,
        "one-sided",
        "Residual against one bar",
        "z = (measured − comparison) / σ_measured, with σ_measured = unc_plus. The comparison is the stored solution result: 3.046, 1, or 0. The comparison carries no extra uncertainty in this rule.",
    ),
    (
        3,
        "ckm-propagation",
        "First-row sum of squares",
        "S = |Vud|² + |Vus|² + |Vub|². σ(x²) = 2 |x| σx, then σS is the root-sum-square of those three terms, with no correlations. z = (S − 1) / σS.",
    ),
    (
        4,
        "score-side",
        "Candidate against one bar",
        "For a later prediction, z = (predicted − center) / unc_plus when the prediction is at or above the center, and z = (predicted − center) / unc_minus when it is below. |z| ≤ 1 is inside. Exact rows and zero-width rows are unscored. This rule is not used to separate two dial bars.",
    ),
    (
        5,
        "relative",
        "Identity residual",
        "For a closure, residual = (computed − reference) / reference. The fresh evaluation uses h / (2π) wherever the formula says ℏ. Truncated listings whose residual is below 10^−8 stay truncated_listing. A residual below 10^−9, or an absolute difference inside the reference uncertainty, closes. Anything else is off. A required closure may not be off.",
    ),
    (
        6,
        "fraction",
        "Count ratio",
        "The SPARC degree is the number of science-sample outermost points with shortfall = 1, divided by the number of those points that have a real V_bar and a real ratio. The R_bar count is a different ratio and is not this degree.",
    ),
    (
        7,
        "rational",
        "Copied rational",
        "A coefficient degree equals the rational printed in the opened equation: 209/2880, 203/80, 1/120, 7/20, 1/60, 7/10, or 0. The value is copied. It is not a z.",
    ),
    (
        8,
        "double-writing",
        "Two one-loop writings",
        "2 × (1/120) = 1/60 and 2 × (7/20) = 7/10. This identity is checked. It does not replace equation (5.24) with Alvarez equation (3), or the reverse.",
    ),
    (
        9,
        "copy",
        "Printed claim",
        "A sigma_quoted, orders_quoted, GeV4_quoted, or delta_CKM_quoted degree equals the number printed in the cited passage. It is not recomputed from the dials. The lithium review's 4.4 and the dial-bar separation stay on different rows. The local paper's 7.1 and the dial-bar separation stay on different rows.",
    ),
    (
        10,
        "one-unit",
        "One unit on a degree",
        "Each failure degree has one unit from the allowed set, or no degree. Degrees in different units are not added into a further degree.",
    ),
    (
        11,
        "pass-bar",
        "Inside the bar",
        "A one-bar residual with |z| ≤ 1 is not_a_failure. A one-bar residual with |z| > 1 is ledger_reading. Two dial bars of one observable are measurement_tension. A vanishing on-shell counterterm copied as 0 is not_a_failure and is not a clearance of any other coefficient.",
    ),
    (
        12,
        "missing-form",
        "What the identities do not emit",
        "Every checked formula is an identity between stored numbers, a residual of two stored numbers, a count ratio, or a copied rational. None of them emits α, G, a nucleon mass, a mixing, or a ΛCDM parameter from a smaller expression. Closures that mention those quantities use them as inputs, or, for α, rewrite it from other measured constants. The not_derived rows stay degree-null. FSOT-2.1-Lean leaves are stored in prediction only when they land inside a dial bar, and they are replayed by the catalog-leaf and gap-leaf rules. A miss is a hypothesis, not a prediction. That replay does not give a not_derived row a degree. A prediction must point at a hypothesis that names one real break, the assumption it drops, the assumption it uses, and an expression. This rule does not invent an expression.",
    ),
    (
        13,
        "catalog-leaf",
        "Replay of the two Lean-hub leaves",
        "The inverse-alpha leaf and the proton-electron ratio are read from the FSOT-2.1-Lean catalog script and evaluated on the pinned engine. The stored predictions for those three numbers must equal that replay. The engine constant ALPHA and seed_alpha_inv are not this leaf. Later bars are a separate rule. The replay does not clear a not_derived row.",
    ),
    (
        14,
        "gap-leaf",
        "Replay of the later inside leaves",
        "Later hub leaves are stored only when |z| <= 1 on one use_for_dial measurement. The closer of two inside leaves is the one stored. A miss stays a hypothesis note. The stored values must equal a fresh replay of the pinned engine. H0, |Vud|, and sin^2 theta_23 are outside and are not predictions. D/H is stored and flagged outside (Damian, Dec 9, 2026). Delta m^2_3l is the engine's atmospheric splitting read as Delta m^2_32 plus the engine's Delta m^2_21 (Damian, Dec 9, 2026; the reading was chosen after the data were seen). This replay does not clear a not_derived row. The hub's confirmed held-out count stays 0.",
    ),
    (
        15,
        "derived-leaf",
        "Replay of the derived Li-7 leaf",
        "FSOT's Li-7 prediction is its η leaf POOF^11/(π·γ) run through standard BBN (PRyMordial, PRIMAT key rates), not an engine leaf (Damian, Dec 9, 2026, 3:45 PM EST). The stored value must equal PRyMordial's stored output in vendor/bbn-prymordial/results.json, that file's η must equal a fresh evaluation of the pinned engine's η leaf, and the leaf is scored one-sided against the PDG 2026 lower bound (ledger row 5555): z = 0 at or above the bound, (predicted − bound) / unc_minus below it. NACRE II is noted beside it and is not stored. This replay does not clear fields-lithium and does not touch the engine or the Lean freezes. Approved by Damian, Dec 9, 2026 (4:05 PM EST: keep this check). Since 4:05 PM EST the derived Li-7 value is stored twice, against the lower bound #5555 (prediction 34, one-sided) and against the two-sided row #422 (prediction 35, normal side rule, z = +16.188), and both dial rows count; the one-dial-row-per-observable gate is loosened only for this pair, where each row is a separate approved reading mapped by approved mapping row 6. Justification: independent measurements of different kinds (a direct measurement and a bound) are both evidence, and the discard rule says genuine disagreements stay side by side.",
    ),
)

ALLOWED_UNITS = {
    None,
    "sigma",
    "sigma_quoted",
    "orders_quoted",
    "GeV4_quoted",
    "fraction_ledger",
    "coefficient_quoted",
    "delta_CKM_quoted",
}

NOT_DERIVED = (
    "qed-alpha",
    "electroweak-inputs",
    "qcd-nucleon",
    "flavor-angles",
    "gravity-G",
    "lcdm-parameters",
    "sm-parameter-count",
)


def _fail(message: str) -> None:
    raise SystemExit(f"math rule failed: {message}")


def _codata(conn: sqlite3.Connection, quantity: str) -> sqlite3.Row:
    row = conn.execute(
        """
        SELECT value_real, unc_plus, truncated
        FROM measurement
        WHERE source_id = 'codata-2022' AND quantity = ?
        """,
        (quantity,),
    ).fetchone()
    if row is None or row["value_real"] is None:
        _fail(f"missing CODATA value {quantity}")
    return row


# One-dial-row-per-observable gate, loosened (approved by Damian, Dec 9, 2026, 4:05 PM EST): several dial rows for one observable
# are allowed only for the observables listed here, and only if each dial row is a separate approved source/mapping row (checked in
# _derived_dial_pair). Each such row is scored as its own leaf. Justification: independent measurements of different kinds (a direct
# measurement and a bound) are both evidence, and the discard rule says genuine disagreements stay side by side.
# For Li7_H the two dial rows are #422 (PDG 2026 eq. 24.4, two-sided) and #5555 (the same printed value read as a lower bound, approved
# 3:33 PM EST); mapping row 6 maps both (pdg-2026, 1sigma). The quadrature check below uses the two-sided row, whose stored residual it reproduces.
MULTI_DIAL = {"Li7_H": "pdg_2026_recommended"}


def _dial(conn: sqlite3.Connection, observable: str, variant: str | None = None) -> sqlite3.Row:
    if variant is None and observable in MULTI_DIAL:
        variant = MULTI_DIAL[observable]
    if variant is None:
        sql = """
            SELECT value_real, unc_plus, unc_minus FROM measurement
            WHERE observable_id = ? AND use_for_dial = 1
        """
        args: tuple = (observable,)
    else:
        sql = """
            SELECT value_real, unc_plus, unc_minus FROM measurement
            WHERE observable_id = ? AND variant = ? AND use_for_dial = 1
        """
        args = (observable, variant)
    rows = conn.execute(sql, args).fetchall()
    if len(rows) != 1:
        _fail(f"{observable} {variant}: {len(rows)} dial rows")
    row = rows[0]
    if row["unc_plus"] != row["unc_minus"]:
        _fail(
            f"{observable} {variant} is asymmetric ({row['unc_plus']} vs {row['unc_minus']}). "
            "A quadrature or one-sided residual needs an explicit side rule before it can use this bar."
        )
    if not row["unc_plus"]:
        _fail(f"{observable} has no dial uncertainty")
    return row


def _quote(conn: sqlite3.Connection, quote_id: str) -> sqlite3.Row:
    row = conn.execute(
        "SELECT value_real, unc FROM theory_quote WHERE id = ?",
        (quote_id,),
    ).fetchone()
    if row is None:
        _fail(f"missing quote {quote_id}")
    return row


def _degree(conn: sqlite3.Connection, failure_id: str) -> sqlite3.Row:
    row = conn.execute(
        "SELECT degree_value, degree_unit, kind FROM failure WHERE id = ?",
        (failure_id,),
    ).fetchone()
    if row is None:
        _fail(f"missing failure {failure_id}")
    return row


def _close_enough(left: float, right: float, tol: float = 1e-9) -> bool:
    return abs(left - right) <= tol


def _judge(computed: float, reference: float | None, unc: float | None, truncated: int) -> tuple[str, float | None]:
    if reference is None:
        return "computed_only", None
    residual = (computed - reference) / reference
    if truncated and abs(residual) < 1e-8:
        return "truncated_listing", residual
    if abs(residual) < 1e-9:
        return "closes", residual
    if unc not in (None, 0) and abs(computed - reference) <= unc:
        return "closes", residual
    return "off", residual


def _quadrature(a: float, sa: float, b: float, sb: float) -> float:
    return (a - b) / math.sqrt(sa * sa + sb * sb)


def _fresh_closures(conn: sqlite3.Connection) -> dict[str, tuple[float, str]]:
    h = _codata(conn, "Planck constant")["value_real"]
    c = _codata(conn, "speed of light in vacuum")["value_real"]
    e = _codata(conn, "elementary charge")["value_real"]
    k = _codata(conn, "Boltzmann constant")["value_real"]
    n_a = _codata(conn, "Avogadro constant")["value_real"]
    alpha = _codata(conn, "fine-structure constant")["value_real"]
    m_e = _codata(conn, "electron mass")["value_real"]
    g = _codata(conn, "Newtonian constant of gravitation")["value_real"]
    eps0 = _codata(conn, "vacuum electric permittivity")["value_real"]
    anomaly = _codata(conn, "electron mag. mom. anomaly")["value_real"]
    wz = _codata(conn, "W to Z mass ratio")["value_real"]
    m_n = _codata(conn, "neutron mass")["value_real"]
    m_p = _codata(conn, "proton mass")["value_real"]
    m_n_mev = _codata(conn, "neutron mass energy equivalent in MeV")["value_real"]
    m_p_mev = _codata(conn, "proton mass energy equivalent in MeV")["value_real"]
    g_f = _codata(conn, "Fermi coupling constant")["value_real"]
    hbar = h / (2 * math.pi)
    return {
        "rydberg": (alpha**2 * m_e * c / (2 * h), "Rydberg constant"),
        "compton": (h / (m_e * c), "Compton wavelength"),
        "bohr": (hbar / (m_e * c * alpha), "Bohr radius"),
        "klitzing": (h / e**2, "von Klitzing constant"),
        "josephson": (2 * e / h, "Josephson constant"),
        "alpha-from-eps0": (e**2 / (4 * math.pi * eps0 * hbar * c), "fine-structure constant"),
        "electron-g": (-2 * (1 + anomaly), "electron g factor"),
        "weak-angle": (1 - wz**2, "weak mixing angle"),
        "stefan": (2 * math.pi**5 * k**4 / (15 * c**2 * h**3), "Stefan-Boltzmann constant"),
        "faraday": (n_a * e, "Faraday constant"),
        "gas-constant": (n_a * k, "molar gas constant"),
        "electron-volt": (e, "electron volt"),
        "np-mass": (m_n - m_p, "neutron-proton mass difference"),
        "np-split": (m_n_mev - m_p_mev, "neutron-proton mass difference energy equivalent in MeV"),
        "planck-length": (math.sqrt(hbar * g / c**3), "Planck length"),
        "schwinger": (alpha / (2 * math.pi), "electron mag. mom. anomaly"),
        "higgs-vev": ((math.sqrt(2) * g_f) ** -0.5, "Fermi coupling constant"),
    }


def _replay_catalog(conn: sqlite3.Connection, hold) -> None:
    from lean_anchors import leaves

    leaf = leaves()
    run = conn.execute("SELECT COUNT(*) AS n, MIN(pin) AS pin FROM theory_run WHERE id = 1").fetchone()
    if run["n"] != 1 or run["pin"] != leaf["engine_sha256"]:
        _fail("theory run pin is not the Lean hub engine")
    expected = {
        "alpha": (leaf["alpha"], leaf["alpha_expression"], "qed-alpha"),
        "alpha_inv": (leaf["alpha_inv"], leaf["alpha_inv_expression"], "qed-alpha"),
        "mp_me": (leaf["ratio"], leaf["ratio_expression"], "qcd-nucleon"),
    }
    found: dict[str, sqlite3.Row] = {}
    for row in conn.execute(
        """
        SELECT p.observable_id, p.value_real, p.expression, h.failure_id
        FROM prediction p
        JOIN hypothesis h ON h.id = p.hypothesis_id
        WHERE p.run_id = 1
        """
    ):
        if row["observable_id"] in found:
            _fail(f"duplicate prediction {row['observable_id']}")
        found[row["observable_id"]] = row
    for observable_id, (value, expression, failure_id) in expected.items():
        row = found.get(observable_id)
        if row is None:
            _fail(f"missing {observable_id} prediction")
        if row["expression"] != expression or row["failure_id"] != failure_id:
            _fail(f"{observable_id} expression or hypothesis")
        hold(
            "catalog-leaf",
            observable_id,
            float(value),
            row["value_real"],
            "pinned engine replay of the catalog leaf",
            tol=0.0,
        )
    for failure_id, expression in (
        ("qed-alpha", leaf["alpha_inv_expression"]),
        ("qcd-nucleon", leaf["ratio_expression"]),
    ):
        rows = conn.execute(
            "SELECT expression FROM hypothesis WHERE failure_id = ?",
            (failure_id,),
        ).fetchall()
        if len(rows) != 1 or rows[0]["expression"] != expression:
            _fail(f"{failure_id} hypothesis expression")
    hold(
        "catalog-leaf",
        "alpha-inv-digits",
        abs(float(leaf["alpha_inv"]) - float(leaf["alpha_inv_mp"])),
        0.0,
        "float catalog leaf versus the 50-digit engine",
        tol=1e-12,
    )
    hold(
        "catalog-leaf",
        "ratio-digits",
        abs(float(leaf["ratio"]) - float(leaf["ratio_mp"])),
        0.0,
        "float catalog leaf versus the 50-digit engine",
        tol=1e-9,
    )


def _derived_dial_pair(conn: sqlite3.Connection) -> None:
    """Multi-dial gate for the observables in MULTI_DIAL (approved by Damian, Dec 9, 2026, 4:05 PM EST): each dial row must be a separate approved
    source/mapping, i.e. its own source label mapped by exactly one approved mapping row, or its own approved limit reading. Exactly the Li-7 pair
    is allowed: #422 two-sided and #5555 lower bound, both from pdg-2026 and mapped by row 6. Any other observable with several dial rows fails."""
    from toedata import labels

    for obs in [r["observable_id"] for r in conn.execute(
            "SELECT observable_id FROM measurement WHERE use_for_dial = 1 AND observable_id IS NOT NULL GROUP BY observable_id HAVING COUNT(*) > 1")]:
        if obs not in MULTI_DIAL and obs != "H0":
            _fail(f"{obs}: several dial rows, not approved")
    rows = conn.execute(
        """
        SELECT m.id, m.source_id, m.limit_kind, m.confidence, e.value_exact_status
        FROM measurement m JOIN measurement_exact e ON e.measurement_id = m.id
        WHERE m.observable_id = 'Li7_H' AND m.use_for_dial = 1 ORDER BY m.id
        """
    ).fetchall()
    if [r["id"] for r in rows] != [422, 5555] or [r["limit_kind"] for r in rows] != [None, "lower"]:
        _fail(f"Li7_H dial rows {[(r['id'], r['limit_kind']) for r in rows]}")
    for r in rows:
        hits = labels.match("measurement", r["source_id"], r["confidence"], {"value_exact_status": r["value_exact_status"], "limit": r["limit_kind"] is not None})
        if len(hits) != 1 or not (hits[0]["approved"] or "").startswith("Approved by Damian"):
            _fail(f"Li7_H dial row {r['id']}: {len(hits)} approved mapping rows apply")


def _replay_derived(conn: sqlite3.Connection, hold) -> None:
    """Rule 15: the derived Li-7 leaf (Damian, Dec 9, 2026, 3:45 PM EST). The stored value must equal PRyMordial's stored output for FSOT's
    engine η leaf, that η must equal a fresh evaluation on the pinned engine, and the one-sided score against the lower bound must hold."""
    from lean_more import _engine
    from toedata import derived

    rows = conn.execute(
        """
        SELECT p.id, p.run_id, p.observable_id, p.value_real, p.expression, m.value_real AS bound, m.unc_plus, m.unc_minus, m.limit_kind,
               m.use_for_dial, r.pin
        FROM prediction p
        JOIN measurement m ON m.id = p.measurement_id
        JOIN theory_run r ON r.id = p.run_id
        WHERE p.run_id != 1
        """
    ).fetchall()
    if sorted(r["observable_id"] for r in rows) != ["Li7_H", "Li7_H"]:
        _fail(f"derived predictions {[r['observable_id'] for r in rows]}")
    by_limit = {r["limit_kind"]: r for r in rows}
    if set(by_limit) != {"lower", None}:
        _fail(f"derived Li-7 leaves are not one lower-bound row and one two-sided row: {sorted(map(str, by_limit))}")
    row, two = by_limit["lower"], by_limit[None]
    leaf = derived.li7_leaf()
    F = _engine()[0]
    eta = float(F.POOF ** 11 / (F.PI * F.GAMMA))
    for r in rows:
        if r["expression"] != leaf["expression"] or abs(r["value_real"] - leaf["value"]) > 0.0:
            _fail("Li7_H derived expression or value")
        if r["use_for_dial"] != 1:
            _fail("Li7_H derived leaf is not scored against a dial row")
    hold("derived-leaf", "Li7_H-eta-leaf", eta, leaf["eta"], "engine eta leaf POOF^11/(pi*gamma) against the eta given to PRyMordial", tol=1e-9)
    hold("derived-leaf", "Li7_H-replay", leaf["value"], row["value_real"], "PRyMordial output (PRIMAT rates) at the engine eta leaf; stored value equals results.json", tol=0.0)
    z = derived.one_sided_z(row["value_real"], row["bound"], row["unc_plus"], row["unc_minus"], row["limit_kind"])
    hold("derived-leaf", "Li7_H-one-sided-z", float(z), 0.0,
         "lower bound #5555: z = 0 at or above 1.45e-10, (pred - bound)/unc_minus below it; the stored prediction is at or above the bound, so z = 0", tol=0.0)
    z2 = derived.one_sided_z(two["value_real"], two["bound"], two["unc_plus"], two["unc_minus"], two["limit_kind"])
    hold("derived-leaf", "Li7_H-two-sided-z", float(z2), 16.188011096922796,
         "two-sided row #422, normal side rule (Damian, Dec 9, 2026, 4:05 PM EST: both lithium rows count, each as its own leaf)", tol=5e-4)
    hold("derived-leaf", "leaf-count", float(len(rows)), 2.0, "two derived Li-7 leaves beside the 34 engine leaves: 36 leaves in the total", tol=0.0)
    _derived_dial_pair(conn)


def _replay_gap(conn: sqlite3.Connection, hold) -> None:
    from lean_more import EXPECTED_OUTSIDE, bundle

    packed = bundle(conn)
    found: dict[str, sqlite3.Row] = {}
    for row in conn.execute(
        """
        SELECT p.observable_id, p.value_real, p.expression, p.notes, h.failure_id
        FROM prediction p
        JOIN hypothesis h ON h.id = p.hypothesis_id
        WHERE p.run_id = 1
        """
    ):
        if row["observable_id"] in found:
            _fail(f"duplicate prediction {row['observable_id']}")
        found[row["observable_id"]] = row
    extra = packed["predictions"]
    # D/H kept stored, flagged outside, approved by Damian Dec 9, 2026: the funnel refines from it.
    # A stored prediction whose notes say "Flagged outside:" is accepted on the outside list and is
    # not counted among the inside leaves.
    flagged_outside = {k for k, r in found.items() if "Flagged outside:" in (r["notes"] or "")}
    if len(found) - len(flagged_outside) != 3 + len(extra):
        _fail(f"prediction count {len(found)}")
    key_failure = {
        "leptons": "electroweak-inputs",
        "ratio": "qcd-nucleon",
        "G": "gravity-G",
        "W": "electroweak-inputs",
        "Z": "electroweak-inputs",
        "H": "electroweak-inputs",
        "top": "electroweak-inputs",
        "flavor": "flavor-angles",
        "lcdm": "lcdm-parameters",
    }
    for item in extra:
        row = found.get(item["observable_id"])
        if row is None:
            _fail(f"missing {item['observable_id']} prediction")
        if row["expression"] != item["expression"] or row["failure_id"] != key_failure[item["hypothesis_key"]]:
            _fail(f"{item['observable_id']} expression or hypothesis")
        if abs(item["z"]) > 1:
            _fail(f"{item['observable_id']} left the bar")
        hold(
            "gap-leaf",
            item["observable_id"],
            float(item["value"]),
            row["value_real"],
            "pinned engine replay of a later leaf that lands inside the dial bar",
            tol=0.0,
        )
    for observable_id, _variant in EXPECTED_OUTSIDE:
        if observable_id in found and observable_id not in flagged_outside:
            _fail(f"{observable_id} is outside the bar and was stored")
    # Hypotheses that only a derived (non-engine) run uses are replayed by _replay_derived.
    n_hyp = conn.execute(
        "SELECT COUNT(*) AS n FROM hypothesis WHERE id NOT IN (SELECT hypothesis_id FROM prediction WHERE run_id != 1)"
    ).fetchone()["n"]
    if n_hyp != 2 + len(packed["hypotheses"]):
        _fail(f"hypothesis count {n_hyp}")
    for hyp in packed["hypotheses"]:
        row = conn.execute(
            "SELECT failure_id, expression FROM hypothesis WHERE name = ?",
            (hyp["name"],),
        ).fetchone()
        if row is None or row["failure_id"] != hyp["failure_id"] or row["expression"] != hyp["expression"]:
            _fail(f"hypothesis {hyp['name']}")
    hold(
        "gap-leaf",
        "inside-count",
        float(len(extra)),
        float(len(found) - 3 - len(flagged_outside)),
        "later leaves stored only when inside a dial bar",
        tol=0.0,
    )


def verify(conn: sqlite3.Connection) -> None:
    conn.executemany(
        "INSERT INTO math_rule (sort_order, id, name, statement) VALUES (?, ?, ?, ?)",
        RULES,
    )
    checks: list[tuple] = []

    def hold(
        rule_id: str,
        subject: str,
        recomputed: float | None,
        stored: float | None,
        detail: str,
        tol: float = 1e-9,
    ) -> None:
        diff = None
        if recomputed is not None and stored is not None:
            diff = abs(recomputed - stored)
            scale = max(1.0, abs(stored), abs(recomputed))
            if diff > tol * scale and diff > tol:
                _fail(f"{rule_id} {subject}: recomputed {recomputed!r} stored {stored!r} ({detail})")
        checks.append((f"{rule_id}:{subject}", rule_id, subject, recomputed, stored, diff, "holds", detail))

    planck = _dial(conn, "H0", "planck_2018_lcdm")
    local = _dial(conn, "H0", "h0dn_2026_local")
    h0_z = _quadrature(local["value_real"], local["unc_plus"], planck["value_real"], planck["unc_plus"])
    h0_row = _degree(conn, "h0-dial-bars")
    hold("quadrature", "h0-dial-bars", h0_z, h0_row["degree_value"], "local minus Planck, quadrature")
    if h0_row["kind"] != "measurement_tension" or h0_row["degree_unit"] != "sigma":
        _fail("h0-dial-bars kind")
    if not (abs(h0_z) > 1):
        _fail("h0 dial bars are inside one sigma")

    for subject, observable, quote_id in (
        ("fields-lithium", "Li7_H", "fields-li7"),
        ("fields-deuterium", "D_H", "fields-dh"),
        ("fields-helium", "Y_p", "fields-yp"),
    ):
        measured = _dial(conn, observable)
        quote = _quote(conn, quote_id)
        if quote["unc"] is None:
            _fail(f"{quote_id} has no uncertainty")
        z = _quadrature(quote["value_real"], quote["unc"], measured["value_real"], measured["unc_plus"])
        row = _degree(conn, subject)
        hold("quadrature", subject, z, row["degree_value"], f"{quote_id} minus the dial")
        expect_kind = "not_a_failure" if abs(z) <= 1 else "ledger_reading"
        if row["kind"] != expect_kind or row["degree_unit"] != "sigma":
            _fail(f"{subject} kind {row['kind']} for z {z}")

    # Lithium guard removed, approved by Damian Dec 9, 2026. toe-data is the refinement
    # funnel toward unification, so the recomputed PDG 2026 lithium residual (4.2904,
    # fields-lithium) is kept as data for refinement rather than blocked by a guard.
    review = _degree(conn, "lithium-review")
    if review["degree_value"] != 4.4 or review["degree_unit"] != "sigma_quoted":
        _fail("lithium review copy")
    hold("copy", "lithium-review", 4.4, review["degree_value"], "printed 4.4σ, not the ledger residual")

    for subject, observable, solution_id in (
        ("neff-sm", "N_eff", "N-eff"),
        ("lensing-amplitude", "lensing", "lensing"),
        ("llr-earth-moon", "llr_ep", "llr"),
        ("redshift-skytree", "redshift", "redshift"),
    ):
        measured = _dial(conn, observable)
        solution = conn.execute(
            "SELECT result_real FROM solution WHERE id = ?",
            (solution_id,),
        ).fetchone()
        if solution is None or solution["result_real"] is None:
            _fail(f"{solution_id} has no result")
        z = (measured["value_real"] - solution["result_real"]) / measured["unc_plus"]
        row = _degree(conn, subject)
        hold("one-sided", subject, z, row["degree_value"], f"dial minus solution {solution_id}")
        if abs(z) > 1 or row["kind"] != "not_a_failure" or row["degree_unit"] != "sigma":
            _fail(f"{subject} left the bar or changed kind: z {z}")

    vud, vus, vub = (_dial(conn, "Vud"), _dial(conn, "Vus"), _dial(conn, "Vub"))
    for name, row in (("Vud", vud), ("Vus", vus), ("Vub", vub)):
        if row["value_real"] <= 0:
            _fail(f"{name} is not positive")
    ckm_sum = vud["value_real"] ** 2 + vus["value_real"] ** 2 + vub["value_real"] ** 2
    ckm_sigma = math.sqrt(
        (2 * vud["value_real"] * vud["unc_plus"]) ** 2
        + (2 * vus["value_real"] * vus["unc_plus"]) ** 2
        + (2 * vub["value_real"] * vub["unc_plus"]) ** 2
    )
    ckm_z = (ckm_sum - 1.0) / ckm_sigma
    ckm = _degree(conn, "ckm-uncorrelated")
    hold("ckm-propagation", "ckm-uncorrelated", ckm_z, ckm["degree_value"], f"sum of squares {ckm_sum}")
    if abs(ckm_z) <= 1 or ckm["kind"] != "ledger_reading" or ckm["degree_unit"] != "sigma":
        _fail("ckm uncorrelated kind")

    side_z = (local["value_real"] - planck["value_real"]) / planck["unc_plus"]
    if _close_enough(side_z, h0_z, tol=1e-6):
        _fail("scoring the local value against only the Planck bar matched the quadrature separation")
    hold(
        "score-side",
        "h0-not-this-rule",
        side_z,
        None,
        "v_score of the local center against the Planck bar alone. Stored degree of h0-dial-bars stays the quadrature value.",
    )
    low = (0.85 - 1.0) / 0.1
    high_side = (0.85 - 1.0) / 0.2
    if _close_enough(low, high_side):
        _fail("asymmetric side choice did nothing")
    hold("score-side", "asymmetric-example", low, -1.5, "prediction 0.85 against center 1 with unc_minus 0.1")

    fresh = _fresh_closures(conn)
    stored_closures = {
        row["id"]: row
        for row in conn.execute(
            """
            SELECT id, computed_real, reference_real, reference_quantity,
                   relative_residual, verdict
            FROM closure_check
            """
        )
    }
    if set(fresh) != set(stored_closures):
        _fail(f"closure id set {sorted(set(fresh) ^ set(stored_closures))}")
    for check_id, (computed, quantity) in fresh.items():
        row = stored_closures[check_id]
        if row["reference_quantity"] != quantity:
            _fail(f"{check_id} reference {row['reference_quantity']}")
        hold("relative", check_id, computed, row["computed_real"], quantity, tol=1e-12)
        ref = _codata(conn, quantity) if check_id != "higgs-vev" else None
        if check_id == "higgs-vev":
            if row["verdict"] != "computed_only" or row["relative_residual"] is not None:
                _fail("higgs vev verdict")
            continue
        if check_id == "schwinger":
            residual = (computed - ref["value_real"]) / ref["value_real"]
            if row["verdict"] != "leading_term_only":
                _fail("schwinger verdict")
            if not _close_enough(residual, row["relative_residual"], tol=1e-12):
                _fail("schwinger residual")
            continue
        verdict, residual = _judge(computed, ref["value_real"], ref["unc_plus"], ref["truncated"])
        if verdict != row["verdict"]:
            _fail(f"{check_id} verdict {verdict} stored {row['verdict']}")
        if residual is not None and not _close_enough(residual, row["relative_residual"], tol=1e-12):
            _fail(f"{check_id} residual")
        if row["verdict"] == "off":
            _fail(f"{check_id} is off")

    outer = conn.execute(
        """
        SELECT shortfall FROM sparc_baryon
        WHERE outermost = 1 AND v_bar IS NOT NULL AND ratio IS NOT NULL
        """
    ).fetchall()
    if not outer:
        _fail("SPARC outermost sample is empty")
    fraction = sum(row["shortfall"] for row in outer) / len(outer)
    science = conn.execute(
        "SELECT COUNT(DISTINCT galaxy) AS n FROM sparc_baryon WHERE in_science = 1"
    ).fetchone()["n"]
    if science != 153:
        _fail(f"SPARC science sample {science}")
    sparc = _degree(conn, "sparc-baryons")
    hold("fraction", "sparc-baryons", fraction, sparc["degree_value"], f"{len(outer)} outermost points")
    if sparc["degree_unit"] != "fraction_ledger" or sparc["kind"] != "ledger_reading":
        _fail("SPARC degree kind")
    rbar = conn.execute(
        """
        SELECT galaxy, radius_kpc, v_bar, ratio, shortfall FROM sparc_baryon
        WHERE in_science = 1 AND v_bar IS NOT NULL AND ratio IS NOT NULL
        """
    ).fetchall()
    best: dict[str, sqlite3.Row] = {}
    for point in rbar:
        current = best.get(point["galaxy"])
        if current is None or point["v_bar"] > current["v_bar"] or (
            point["v_bar"] == current["v_bar"] and point["radius_kpc"] > current["radius_kpc"]
        ):
            best[point["galaxy"]] = point
    if len(best) != science:
        _fail("SPARC R_bar sample")
    rbar_fraction = sum(point["shortfall"] for point in best.values()) / len(best)
    if _close_enough(rbar_fraction, fraction, tol=1e-9):
        _fail("R_bar fraction collided with the outermost degree")
    hold(
        "fraction",
        "sparc-rbar-not-the-degree",
        rbar_fraction,
        None,
        "Peak-radius shortfall fraction. The stored SPARC degree remains the outermost fraction.",
    )

    rationals = {
        "goroff-coefficient": 209 / 2880,
        "thooft-scalar": 203 / 80,
        "thooft-onshell": 0.0,
        "thooft-r2": 1 / 120,
        "thooft-ricci": 7 / 20,
        "alvarez-r2": 1 / 60,
        "alvarez-ricci": 7 / 10,
        "gies-gs": 209 / 2880,
        "alvarez-gs": 209 / 2880,
        "goroff-thesis-610": 209 / 2880,
        "vandeven-630": 209 / 2880,
    }
    for subject, value in rationals.items():
        if subject in ("goroff-coefficient", "thooft-scalar", "thooft-onshell"):
            row = _degree(conn, subject)
            hold("rational", subject, value, row["degree_value"], "copied rational", tol=1e-15)
        else:
            quote = _quote(conn, subject)
            hold("rational", subject, value, quote["value_real"], "copied rational", tol=1e-15)
    onshell = _degree(conn, "thooft-onshell")
    scalar = _degree(conn, "thooft-scalar")
    if onshell["kind"] != "not_a_failure" or scalar["kind"] != "quoted_discrepancy":
        _fail("one-loop coefficient kinds")
    if onshell["degree_value"] == scalar["degree_value"]:
        _fail("on-shell zero was copied onto the scalar coefficient")

    hold("double-writing", "r2", 2 * (1 / 120), _quote(conn, "alvarez-r2")["value_real"], "arithmetic only", tol=1e-15)
    hold(
        "double-writing",
        "ricci",
        2 * (7 / 20),
        _quote(conn, "alvarez-ricci")["value_real"],
        "arithmetic only",
        tol=1e-15,
    )
    if _quote(conn, "thooft-r2")["value_real"] == _quote(conn, "alvarez-r2")["value_real"]:
        _fail("equation (5.24) was replaced by Alvarez equation (3)")

    copies = {
        "h0-paper-early": (7.1, "sigma_quoted"),
        "ckm-abstract": (3.0, "sigma_quoted"),
        "ckm-pdg-2024": (2.0, "sigma_quoted"),
        "vacuum-energy": (120.0, "orders_quoted"),
        "vacuum-mass-scale": (30.0, "orders_quoted"),
        "vacuum-ew": (55.0, "orders_quoted"),
        "vacuum-qcd": (45.0, "orders_quoted"),
        "vacuum-renormalized": (-2e8, "GeV4_quoted"),
    }
    for subject, (value, unit) in copies.items():
        row = _degree(conn, subject)
        if row["degree_unit"] != unit:
            _fail(f"{subject} unit {row['degree_unit']}")
        hold("copy", subject, value, row["degree_value"], unit, tol=1e-12)
    cited = _degree(conn, "ckm-cited-delta")
    cited_quote = _quote(conn, "cirigliano-delta")
    if cited["degree_unit"] != "delta_CKM_quoted":
        _fail("cited delta unit")
    hold("copy", "ckm-cited-delta", cited_quote["value_real"], cited["degree_value"], "printed Δ_CKM", tol=1e-15)
    paper_h0 = _degree(conn, "h0-paper-early")
    if abs(h0_row["degree_value"] - paper_h0["degree_value"]) < 0.5:
        _fail("dial-bar separation collided with the printed 7.1")

    sigma_ids = {
        row["id"]
        for row in conn.execute("SELECT id FROM failure WHERE degree_unit = 'sigma'")
    }
    covered = {
        "h0-dial-bars",
        "fields-lithium",
        "fields-deuterium",
        "fields-helium",
        "neff-sm",
        "lensing-amplitude",
        "llr-earth-moon",
        "redshift-skytree",
        "ckm-uncorrelated",
    }
    if sigma_ids != covered:
        _fail(f"sigma degree without a rule: {sorted(sigma_ids ^ covered)}")

    for row in conn.execute("SELECT id, degree_unit FROM failure"):
        if row["degree_unit"] not in ALLOWED_UNITS:
            _fail(f"{row['id']} unit {row['degree_unit']}")

    for failure_id in NOT_DERIVED:
        row = _degree(conn, failure_id)
        if row["kind"] != "not_derived" or row["degree_value"] is not None:
            _fail(f"{failure_id} acquired a degree")
    for quantity in ("Newtonian constant of gravitation", "proton mass"):
        n = conn.execute(
            "SELECT COUNT(*) AS n FROM closure_check WHERE reference_quantity = ?",
            (quantity,),
        ).fetchone()["n"]
        if n != 0:
            _fail(f"{quantity} is the output of a closure")
    alpha_row = _degree(conn, "qed-alpha")
    alpha_closure = stored_closures["alpha-from-eps0"]
    if alpha_closure["verdict"] != "closes" or alpha_row["kind"] != "not_derived":
        _fail("alpha identity was treated as a derivation")
    outputs = {
        row["observable_id"]
        for row in conn.execute("SELECT observable_id FROM dial_target WHERE kind = 'output'")
    }
    if outputs != {"alpha", "mp_me"}:
        _fail(f"anchor outputs {sorted(outputs)}")
    for observable_id, variant, center, tol in (
        ("alpha", "codata_2022", 0.0072973525643, 1e-16),
        ("mp_me", "codata_2022", 1836.152673426, 1e-9),
    ):
        pointed = conn.execute(
            """
            SELECT COUNT(*) AS n FROM dial_target
            WHERE kind = 'output' AND observable_id = ? AND variant = ?
            """,
            (observable_id, variant),
        ).fetchone()["n"]
        if pointed != 1:
            _fail(f"{observable_id} is not the locked anchor")
        measured = conn.execute(
            """
            SELECT value_real, use_for_dial FROM measurement
            WHERE observable_id = ? AND variant = ?
            """,
            (observable_id, variant),
        ).fetchone()
        if measured is None or measured["use_for_dial"] != 1:
            _fail(f"{observable_id} dial bar moved")
        if abs(measured["value_real"] - center) > tol:
            _fail(f"{observable_id} center moved")
    h0_faces = {
        row["variant"]
        for row in conn.execute(
            "SELECT variant FROM dial_target WHERE observable_id = 'H0' AND kind = 'face'"
        )
    }
    if h0_faces != {"planck_2018_lcdm", "h0dn_2026_local"}:
        _fail(f"H0 face targets {sorted(h0_faces)}")
    limits = {
        row["limit_id"]
        for row in conn.execute("SELECT limit_id FROM dial_target WHERE kind = 'limit'")
    }
    if limits != {"h-to-0", "slow", "high-energy", "r-to-0", "unitarity"}:
        _fail(f"limit targets {sorted(limits)}")
    hold(
        "missing-form",
        "anchor-outputs",
        float(len(outputs)),
        2.0,
        "The first outputs are alpha and m_p/m_e. The catalog leaf is a separate rule.",
    )
    n_hyp = conn.execute("SELECT COUNT(*) AS n FROM hypothesis").fetchone()["n"]
    if n_hyp:
        bad_hyp = conn.execute(
            """
            SELECT COUNT(*) AS n FROM hypothesis h
            JOIN failure f ON f.id = h.failure_id
            WHERE f.kind NOT IN (
              'measurement_tension', 'ledger_reading', 'quoted_discrepancy',
              'stated_miss', 'not_derived'
            )
               OR length(trim(h.name)) = 0
               OR length(trim(h.assumption_dropped)) = 0
               OR length(trim(h.assumption_used)) = 0
               OR length(trim(h.expression)) = 0
            """
        ).fetchone()["n"]
        if bad_hyp:
            _fail("a hypothesis misses its break, its assumptions, or its expression")
    n_pred = conn.execute("SELECT COUNT(*) AS n FROM prediction").fetchone()["n"]
    if n_pred:
        blank = conn.execute(
            """
            SELECT COUNT(*) AS n FROM prediction
            WHERE expression IS NULL OR trim(expression) = ''
            """
        ).fetchone()["n"]
        if blank:
            _fail("a prediction has no expression")
        unanchored = conn.execute(
            "SELECT COUNT(*) AS n FROM prediction WHERE hypothesis_id IS NULL"
        ).fetchone()["n"]
        if unanchored:
            _fail("a prediction does not point at a hypothesis")
        off_dial = conn.execute(
            """
            SELECT COUNT(*) AS n FROM prediction p
            JOIN measurement m ON m.id = p.measurement_id
            WHERE m.use_for_dial != 1
            """
        ).fetchone()["n"]
        if off_dial:
            _fail("a prediction targets a row that is not a dial bar")
        predicted = {
            row["observable_id"]
            for row in conn.execute("SELECT DISTINCT observable_id FROM prediction")
        }
        if not {"alpha", "mp_me"} <= predicted:
            _fail("a prediction was written before alpha and m_p/m_e")
    _replay_catalog(conn, hold)
    _replay_gap(conn, hold)
    _replay_derived(conn, hold)
    cov = conn.execute(
        "SELECT n, n_entries FROM pantheon_cov WHERE id = 'stat+sys'"
    ).fetchone()
    if cov is None:
        _fail("Pantheon covariance row is missing")
    hold(
        "copy",
        "pantheon-cov-entries",
        float(cov["n"] * cov["n"]),
        float(cov["n_entries"]),
        "N times N entries in the hashed STAT+SYS file. This check does not fit w0.",
        tol=0.0,
    )
    agreements = {
        row["agreement"]: row["n"]
        for row in conn.execute("SELECT agreement, COUNT(*) AS n FROM solution GROUP BY agreement")
    }
    if agreements.get("input", 0) < max((n for key, n in agreements.items() if key != "input"), default=0):
        _fail(f"input is no longer the largest solution class: {agreements}")
    tension = {
        row["observable_id"]
        for row in conn.execute("SELECT DISTINCT observable_id FROM v_tension")
    }
    # Tension set: H0 (two dial bars) and, since 2026-12-09 4:05 PM EST (Damian: loosen the one-row rule so both lithium rows count),
    # Li7_H with its two-sided row and its lower-bound row.
    if tension != {"H0"} | set(MULTI_DIAL):
        _fail(f"tension set {sorted(tension)}")
    hold(
        "missing-form",
        "not-derived-still-null",
        float(len(NOT_DERIVED)),
        float(len(NOT_DERIVED)),
        "Seven not_derived rows remain degree-null. "
        f"Solution classes: {agreements}. Tension observables: {sorted(tension)}.",
    )

    conn.executemany(
        """
        INSERT INTO math_check (
          id, rule_id, subject, recomputed, stored, abs_diff, verdict, detail
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        checks,
    )
    bad = conn.execute("SELECT COUNT(*) AS n FROM math_check WHERE verdict != 'holds'").fetchone()["n"]
    if bad:
        _fail(f"{bad} checks did not hold")

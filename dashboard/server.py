"""Read-only viewer for the ToE ledger.

Serves the dial board, SPARC curves, and the stored quadrature residual from
toe.sqlite. It does not insert predictions, fit a halo, or average the Hubble
bars. A miss that was left out of prediction is recomputed here only so the
view can place it, and the payload marks that value as not stored.
"""

from __future__ import annotations

import json
import math
import sqlite3
import sys
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from pathlib import Path
from urllib.parse import parse_qs, quote, urlparse

sys.path.insert(0, str(Path(__file__).resolve().parent))

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "toe.sqlite"
STATIC = Path(__file__).resolve().parent / "static"
HUB_GAPS: list[dict] | None = None
HUB_ERROR: str | None = None
SHAPE: dict | None = None
KPC_M = 3.085677581e19
MYR_S = 365.25 * 24 * 3600 * 1e6
KM_S_TO_KPC_MYR = MYR_S / (KPC_M / 1000.0)
SI_TO_KPC_MYR2 = (MYR_S ** 2) / KPC_M
# Lognormal hump fit on even-sorted science-sample names only.
# The odd half is the check. It did not clear the outermost error bar.
PHI_MAX = 8.038135e-11
PHI_G_PEAK = 2.253934e-10
PHI_S_DEX = 1.0


def connect() -> sqlite3.Connection:
    posix = DB_PATH.resolve().as_posix()
    uri = "file:///" + quote(posix, safe="/:") + "?mode=ro"
    conn = sqlite3.connect(uri, uri=True)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA query_only = ON")
    return conn


def _row(row: sqlite3.Row) -> dict:
    return {key: row[key] for key in row.keys()}


def replay_gaps() -> list[dict]:
    """Outside leaves from the pinned engine. Not written to prediction."""
    global HUB_GAPS, HUB_ERROR
    if HUB_GAPS is not None:
        return HUB_GAPS
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    conn = connect()
    try:
        from lean_more import bundle

        packed = bundle(conn)
    except (SystemExit, Exception) as exc:  # engine missing or a survey stop: the board shows stored values only
        HUB_ERROR = f"engine replay unavailable: {exc}"
        print(HUB_ERROR, file=sys.stderr, flush=True)
        HUB_GAPS = []
        return HUB_GAPS
    finally:
        conn.close()
    HUB_GAPS = [
        {
            "observable_id": item["observable_id"],
            "variant": item["variant"],
            "value": item["value"],
            "expression": item["expression"],
            "z": item["z"],
            "stored": False,
        }
        for item in packed["gaps"]
    ]
    return HUB_GAPS


def board() -> dict:
    conn = connect()
    try:
        run = _row(conn.execute("SELECT name, pin, notes FROM theory_run").fetchone())
        domains = [
            _row(row)
            for row in conn.execute("SELECT id, name, why, sort_order FROM domain ORDER BY sort_order")
        ]
        scores = {
            row["measurement_id"]: _row(row)
            for row in conn.execute(
                """
                SELECT measurement_id, observable_id, variant, measured, predicted,
                       z, bar, expression, symbol
                FROM v_score
                """
            )
        }
        dials = []
        for row in conn.execute(
            """
            SELECT d.id AS domain_id, d.name AS domain_name, d.sort_order AS domain_order,
                   o.sort_order, o.id AS observable_id, o.symbol, o.name,
                   m.id AS measurement_id, m.variant, m.value_real, m.unc_plus, m.unc_minus,
                   m.value_text, m.uncertainty_text, m.unit, m.limit_kind, m.bar_role,
                   p.expression AS stored_expression, p.notes AS prediction_notes,
                   h.id AS hypothesis_id, h.name AS hypothesis_name,
                   h.notes AS hypothesis_notes, h.expression AS hypothesis_expression,
                   h.assumption_dropped, h.assumption_used
            FROM measurement m
            JOIN observable o ON o.id = m.observable_id
            JOIN domain d ON d.id = o.domain_id
            LEFT JOIN prediction p ON p.measurement_id = m.id
            LEFT JOIN hypothesis h ON h.id = p.hypothesis_id
            WHERE m.use_for_dial = 1
            ORDER BY d.sort_order, o.sort_order, m.variant
            """
        ):
            item = _row(row)
            scored = scores.get(item["measurement_id"])
            if scored is not None:
                item["status"] = scored["bar"]
                item["z"] = scored["z"]
                item["predicted"] = scored["predicted"]
                item["stored"] = True
            else:
                item["status"] = "unscored"
                item["z"] = None
                item["predicted"] = None
                item["stored"] = False
            dials.append(item)
        hypotheses = [
            _row(row)
            for row in conn.execute(
                """
                SELECT id, name, failure_id, failure_kind, degree_value, degree_unit,
                       assumption_dropped, assumption_used, expression, notes
                FROM v_hypothesis
                ORDER BY id
                """
            )
        ]
        faces = [
            _row(row)
            for row in conn.execute(
                """
                SELECT t.id, t.kind, t.observable_id, t.variant, t.statement,
                       t.failure_id, f.kind AS failure_kind, f.degree_value, f.degree_unit,
                       f.degree_text, f.formula, f.would_pass_if
                FROM v_dial_target t
                LEFT JOIN failure f ON f.id = t.failure_id
                ORDER BY t.step_order, t.sort_order
                """
            )
        ]
        counts = {
            "dials": conn.execute(
                "SELECT COUNT(*) AS n FROM measurement WHERE use_for_dial = 1"
            ).fetchone()["n"],
            "predictions": conn.execute("SELECT COUNT(*) AS n FROM prediction").fetchone()["n"],
            "hypotheses": len(hypotheses),
        }
    finally:
        conn.close()

    by_name = {row["name"]: row for row in hypotheses}
    hubble = next((row for row in hypotheses if row["failure_id"] == "h0-dial-bars"), None)
    flavor = next((row for name, row in by_name.items() if "flavor" in name.lower()), None)
    gap_index = {(item["observable_id"], item["variant"]): item for item in replay_gaps()}
    for item in dials:
        gap = gap_index.get((item["observable_id"], item["variant"]))
        if item["stored"] or gap is None:
            continue
        host = hubble if item["observable_id"] == "H0" else flavor
        item["status"] = "replay_outside"
        item["z"] = gap["z"]
        item["predicted"] = gap["value"]
        item["stored"] = False
        item["stored_expression"] = gap["expression"]
        if host is not None:
            item["hypothesis_id"] = host["id"]
            item["hypothesis_name"] = host["name"]
            item["hypothesis_notes"] = host["notes"]
            item["hypothesis_expression"] = host["expression"]
            item["assumption_dropped"] = host["assumption_dropped"]
            item["assumption_used"] = host["assumption_used"]
    return {
        "run": run,
        "domains": domains,
        "dials": dials,
        "hypotheses": hypotheses,
        "faces": faces,
        "counts": counts,
        "held_out": 0,
    }


def galaxies() -> dict:
    conn = connect()
    try:
        rows = [
            _row(row)
            for row in conn.execute(
                """
                SELECT g.galaxy, g.distance_mpc, g.inclination_deg, g.quality,
                       g.vflat, g.distance_method, b.radius_kpc, b.v_bar, b.ratio,
                       b.shortfall, p.v_obs, p.v_obs_err,
                       (SELECT COUNT(*) FROM sparc_point sp WHERE sp.galaxy = g.galaxy) AS n_points
                FROM sparc_galaxy g
                JOIN sparc_baryon b
                  ON b.galaxy = g.galaxy AND b.outermost = 1 AND b.in_science = 1
                JOIN sparc_point p
                  ON p.galaxy = g.galaxy AND p.radius_kpc = b.radius_kpc
                WHERE b.v_bar IS NOT NULL AND p.v_obs > 0 AND p.v_obs_err > 0
                ORDER BY g.galaxy
                """
            )
        ]
        failure = _row(
            conn.execute(
                """
                SELECT degree_value, degree_unit, degree_text, formula, would_pass_if
                FROM failure WHERE id = 'sparc-baryons'
                """
            ).fetchone()
        )
    finally:
        conn.close()
    ranked = [row for row in rows if row["n_points"] >= 10]
    pool = ranked or rows
    suggested = max(pool, key=lambda row: (row["v_obs"] - row["v_bar"]) / row["v_obs_err"])
    return {"galaxies": rows, "suggested": suggested["galaxy"], "failure": failure}


def galaxy_curve(name: str) -> dict | None:
    conn = connect()
    try:
        meta = conn.execute(
            """
            SELECT galaxy, distance_mpc, distance_err_mpc, distance_method,
                   inclination_deg, quality, vflat, vflat_err, rdisk_kpc
            FROM sparc_galaxy WHERE galaxy = ?
            """,
            (name,),
        ).fetchone()
        if meta is None:
            return None
        points = [
            _row(row)
            for row in conn.execute(
                """
                SELECT p.radius_kpc, p.v_obs, p.v_obs_err, p.v_gas, p.v_disk, p.v_bulge,
                       b.v_bar, b.ratio, b.shortfall, b.outermost, b.in_science,
                       b.upsilon_disk, b.upsilon_bulge
                FROM sparc_point p
                JOIN sparc_baryon b
                  ON b.galaxy = p.galaxy AND b.radius_kpc = p.radius_kpc
                WHERE p.galaxy = ?
                ORDER BY p.radius_kpc
                """,
                (name,),
            )
        ]
    finally:
        conn.close()
    for point in points:
        _attach_gap(point)
    return {"galaxy": _row(meta), "points": points}


def _attach_gap(point: dict) -> None:
    """Quadrature remainder of the stored curve. Not a halo and not a fit."""
    radius = point["radius_kpc"]
    v_obs = point["v_obs"]
    v_bar = point["v_bar"]
    point["v_miss"] = None
    point["g_bar"] = None
    point["g_obs"] = None
    point["g_miss"] = None
    point["g_bar_dyn"] = None
    point["g_obs_dyn"] = None
    point["v_phi"] = None
    if radius is None or radius <= 0 or v_bar is None or v_obs is None or v_obs <= 0:
        return
    extra = v_obs * v_obs - v_bar * v_bar
    v_miss = math.sqrt(extra) if extra > 0 else 0.0
    g_bar = (v_bar * 1000.0) ** 2 / (radius * KPC_M)
    g_obs = (v_obs * 1000.0) ** 2 / (radius * KPC_M)
    point["v_miss"] = v_miss
    point["g_bar"] = g_bar
    point["g_obs"] = g_obs
    point["g_miss"] = g_obs - g_bar
    point["g_bar_dyn"] = g_bar * SI_TO_KPC_MYR2
    point["g_obs_dyn"] = g_obs * SI_TO_KPC_MYR2
    extra_phi = _phi(g_bar) * radius * KPC_M / 1.0e6
    rad_phi = v_bar * v_bar + extra_phi
    point["v_phi"] = math.sqrt(rad_phi) if rad_phi > 0 else None


def _phi(g_bar: float) -> float:
    """Frozen phase-response test. Not a stored prediction."""
    if g_bar <= 0 or PHI_S_DEX <= 0 or PHI_G_PEAK <= 0:
        return 0.0
    zed = math.log10(g_bar / PHI_G_PEAK) / PHI_S_DEX
    return PHI_MAX * math.exp(-0.5 * zed * zed)


def _phi_test() -> dict:
    """Score the frozen hump. Even names trained it. Odd names are the check."""
    conn = connect()
    try:
        rows = conn.execute(
            """
            SELECT p.galaxy, p.radius_kpc, p.v_obs, p.v_obs_err, b.v_bar, b.outermost
            FROM sparc_point p
            JOIN sparc_baryon b
              ON b.galaxy = p.galaxy AND b.radius_kpc = p.radius_kpc
            WHERE b.in_science = 1 AND b.v_bar > 0
              AND p.v_obs > 0 AND p.radius_kpc > 0 AND p.v_obs_err > 0
            """
        ).fetchall()
    finally:
        conn.close()
    names = sorted({row["galaxy"] for row in rows})
    test_names = {name for index, name in enumerate(names) if index % 2 == 1}

    def tally(chosen: set[str]) -> dict:
        short = over = inside = 0
        outer_short = outer_over = outer_inside = outer_n = 0
        abs_z: list[float] = []
        for row in rows:
            if row["galaxy"] not in chosen:
                continue
            g_bar = (row["v_bar"] * 1000.0) ** 2 / (row["radius_kpc"] * KPC_M)
            extra = _phi(g_bar) * row["radius_kpc"] * KPC_M / 1.0e6
            pred = math.sqrt(row["v_bar"] ** 2 + extra)
            zed = (row["v_obs"] - pred) / row["v_obs_err"]
            abs_z.append(abs(zed))
            if zed > 1:
                bucket = "short"
            elif zed < -1:
                bucket = "over"
            else:
                bucket = "inside"
            if bucket == "short":
                short += 1
            elif bucket == "over":
                over += 1
            else:
                inside += 1
            if row["outermost"]:
                outer_n += 1
                if bucket == "short":
                    outer_short += 1
                elif bucket == "over":
                    outer_over += 1
                else:
                    outer_inside += 1
        abs_z.sort()
        mid = len(abs_z) // 2
        median = abs_z[mid] if len(abs_z) % 2 else 0.5 * (abs_z[mid - 1] + abs_z[mid])
        return {
            "galaxies": len(chosen),
            "points": short + over + inside,
            "short": short,
            "inside": inside,
            "over": over,
            "outer_n": outer_n,
            "outer_short": outer_short,
            "outer_inside": outer_inside,
            "outer_over": outer_over,
            "median_abs_z": median,
        }

    train_names = {name for index, name in enumerate(names) if index % 2 == 0}
    held = tally(test_names)
    return {
        "family": "lognormal hump of g_bar",
        "phi_max": PHI_MAX,
        "g_peak": PHI_G_PEAK,
        "s_dex": PHI_S_DEX,
        "split": "sorted science-sample name, even index fit, odd index check",
        "train": tally(train_names),
        "test": held,
        "passed": held["outer_short"] == 0 and held["outer_over"] == 0 and held["outer_n"] == held["outer_inside"],
    }


def _median(values: list[float]) -> float | None:
    if not values:
        return None
    ordered = sorted(values)
    mid = len(ordered) // 2
    if len(ordered) % 2:
        return ordered[mid]
    return 0.5 * (ordered[mid - 1] + ordered[mid])


def _corr(xs: list[float], ys: list[float]) -> float | None:
    n = len(xs)
    if n < 3:
        return None
    mx = sum(xs) / n
    my = sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    syy = sum((y - my) ** 2 for y in ys)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    if sxx <= 0 or syy <= 0:
        return None
    return sxy / math.sqrt(sxx * syy)


def missing_shape() -> dict:
    """Sample-wide shape of the stored SPARC residual. Read-only."""
    global SHAPE
    if SHAPE is not None:
        return SHAPE
    # A circular speed and the acceleration v^2/r are the same number after
    # the unit change. The viewer integrates with these constants.
    v_dyn = 100.0 * KM_S_TO_KPC_MYR
    g_dyn = ((100_000.0) ** 2 / (10.0 * KPC_M)) * SI_TO_KPC_MYR2
    if abs((v_dyn * v_dyn) / 10.0 - g_dyn) / g_dyn > 1e-9:
        raise SystemExit("gap acceleration units do not match v^2/r")
    conn = connect()
    try:
        rows = conn.execute(
            """
            SELECT p.galaxy, p.radius_kpc, p.v_obs, p.v_gas, p.v_disk, p.v_bulge,
                   b.v_bar, b.shortfall, b.outermost
            FROM sparc_point p
            JOIN sparc_baryon b
              ON b.galaxy = p.galaxy AND b.radius_kpc = p.radius_kpc
            WHERE b.in_science = 1 AND b.v_bar IS NOT NULL
              AND p.v_obs > 0 AND p.radius_kpc > 0
            """
        ).fetchall()
    finally:
        conn.close()
    outer_r = {}
    for row in rows:
        if row["outermost"]:
            outer_r[row["galaxy"]] = row["radius_kpc"]
    points = []
    for row in rows:
        radius_outer = outer_r.get(row["galaxy"])
        if not radius_outer:
            continue
        item = {
            "radius_kpc": row["radius_kpc"],
            "v_obs": row["v_obs"],
            "v_bar": row["v_bar"],
            "v_gas": row["v_gas"],
            "v_disk": row["v_disk"],
            "v_bulge": row["v_bulge"],
        }
        _attach_gap(item)
        if item["g_bar"] is None or item["g_bar"] <= 0 or item["g_obs"] is None or item["g_obs"] <= 0:
            continue
        gas2 = abs(row["v_gas"]) * row["v_gas"]
        points.append({
            "x": row["radius_kpc"] / radius_outer,
            "r": row["radius_kpc"],
            "outer": bool(row["outermost"]),
            "short": int(row["shortfall"]),
            "frac": item["v_miss"] / row["v_obs"],
            "g_bar": item["g_bar"],
            "g_obs": item["g_obs"],
            "g_miss": item["g_miss"],
            "gas_share": gas2 / (row["v_bar"] * row["v_bar"]) if row["v_bar"] else 0.0,
        })
    galaxies_n = len({row["galaxy"] for row in rows if row["galaxy"] in outer_r})
    outers = [point for point in points if point["outer"]]
    radius_bins = []
    for index in range(8):
        lo = index / 8
        hi = (index + 1) / 8
        group = [
            point for point in points
            if lo <= point["x"] < hi or (index == 7 and point["x"] == 1)
        ]
        ratios = [
            point["g_miss"] / point["g_bar"]
            for point in group if point["g_miss"] > 0
        ]
        radius_bins.append({
            "lo": lo,
            "hi": hi,
            "n": len(group),
            "vmiss_over_vobs": _median([point["frac"] for point in group]),
            "g_miss": _median([point["g_miss"] for point in group]),
            "g_miss_over_g_bar": _median(ratios),
        })
    gbar_bins = []
    for decade in range(-13, -8):
        group = [
            point for point in points
            if decade <= math.log10(point["g_bar"]) < decade + 1
        ]
        if len(group) < 20:
            continue
        gbar_bins.append({
            "lo": decade,
            "hi": decade + 1,
            "n": len(group),
            "g_obs_over_g_bar": _median([point["g_obs"] / point["g_bar"] for point in group]),
            "g_miss": _median([point["g_miss"] for point in group]),
        })
    usable = [point for point in points if point["g_miss"] > 0]
    inner = [point for point in usable if point["x"] <= 0.25]
    outer = [point for point in usable if point["x"] >= 0.75]
    corr_bar = _corr(
        [math.log10(point["g_bar"]) for point in usable],
        [math.log10(point["g_miss"]) for point in usable],
    )
    corr_r = _corr(
        [math.log10(point["r"]) for point in usable],
        [math.log10(point["g_miss"]) for point in usable],
    )
    gas_rich = [point for point in outers if point["gas_share"] >= 0.5]
    star_rich = [point for point in outers if point["gas_share"] < 0.5]

    def ratio(group: list[dict]) -> float | None:
        return _median([point["g_obs"] / point["g_bar"] for point in group if point["g_bar"] > 0])

    weak = gbar_bins[0] if gbar_bins else None
    strong = gbar_bins[-1] if gbar_bins else None
    statements = [
        (
            f"Science sample, {galaxies_n} galaxies and {len(points)} points with a real V_bar. "
            f"The outermost shortfall is {sum(point['short'] for point in outers)}/{len(outers)}."
        ),
        (
            "The missing shape is the quadrature remainder "
            "sqrt(max(V_obs^2 - V_bar^2, 0)). "
            "It enters the motion as an inward acceleration, (V_obs^2 - V_bar^2)/r."
        ),
        (
            f"Log correlation of that acceleration with the baryonic acceleration is {corr_bar:.2f}. "
            f"Log correlation with radius is {corr_r:.2f}."
        ),
    ]
    if weak and strong:
        statements.append(
            f"In the decade 10^{weak['lo']} to 10^{weak['hi']} m/s^2 of baryonic acceleration, "
            f"the median V_obs^2/V_bar^2 is {weak['g_obs_over_g_bar']:.2f} across {weak['n']} points. "
            f"In the decade 10^{strong['lo']} to 10^{strong['hi']} m/s^2 it is {strong['g_obs_over_g_bar']:.2f} "
            f"across {strong['n']} points."
        )
    if inner and outer:
        statements.append(
            f"Inner quarter of each disk: median baryonic acceleration {_median([point['g_bar'] for point in inner]):.2e} m/s^2, "
            f"median missing acceleration {_median([point['g_miss'] for point in inner]):.2e} m/s^2. "
            f"Outer quarter: baryonic {_median([point['g_bar'] for point in outer]):.2e}, "
            f"missing {_median([point['g_miss'] for point in outer]):.2e}."
        )
    statements.append(
        f"At the outermost point, gas share of V_bar^2 at least one half: "
        f"median V_obs^2/V_bar^2 is {ratio(gas_rich):.2f} on {len(gas_rich)} galaxies. "
        f"Below one half: {ratio(star_rich):.2f} on {len(star_rich)} galaxies."
    )
    statements.append(
        "Υ_disk = 0.5 and Υ_bul = 0.7, the ratios stored on the rows. No halo is fit."
    )
    SHAPE = {
        "galaxies": galaxies_n,
        "points": len(points),
        "outer_short": sum(point["short"] for point in outers),
        "outer_n": len(outers),
        "corr_log_gmiss_gbar": corr_bar,
        "corr_log_gmiss_radius": corr_r,
        "radius_bins": radius_bins,
        "gbar_bins": gbar_bins,
        "km_s_to_kpc_myr": KM_S_TO_KPC_MYR,
        "statements": statements,
        "phi_test": _phi_test(),
    }
    return SHAPE


class DashboardServer(ThreadingHTTPServer):
    # On Windows, SO_REUSEADDR lets a second process bind this port and
    # reset the connections. One listener only.
    allow_reuse_address = False


class Handler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path
        if path == "/api/health":
            self._send(200, {"ok": True, "db": str(DB_PATH), "engine_replay": HUB_ERROR or "ok"})
            return
        if path == "/api/board":
            self._send(200, board())
            return
        if path == "/api/galaxies":
            self._send(200, galaxies())
            return
        if path == "/api/shape":
            self._send(200, missing_shape())
            return
        if path == "/api/audit":
            from audit import payload

            self._send(200, payload())
            return
        if path == "/api/galaxy":
            name = (parse_qs(parsed.query).get("name") or [""])[0]
            payload = galaxy_curve(name) if name else None
            if payload is None:
                self._send(404, {"error": "unknown galaxy"})
                return
            self._send(200, payload)
            return
        self._static(path)

    def _static(self, path: str) -> None:
        rel = "index.html" if path in {"", "/"} else path.lstrip("/")
        if ".." in rel or rel.startswith(("/", "\\")):
            self._send(404, {"error": "not found"})
            return
        file_path = (STATIC / rel).resolve()
        if STATIC.resolve() not in file_path.parents and file_path != STATIC.resolve():
            self._send(404, {"error": "not found"})
            return
        if not file_path.is_file():
            self._send(404, {"error": "not found"})
            return
        kind = {
            ".html": "text/html; charset=utf-8",
            ".js": "text/javascript; charset=utf-8",
            ".css": "text/css; charset=utf-8",
            ".json": "application/json; charset=utf-8",
        }.get(file_path.suffix, "application/octet-stream")
        body = file_path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _send(self, status: int, payload: dict) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt: str, *args) -> None:
        sys.stderr.write("%s\n" % (fmt % args))


def main() -> None:
    if not DB_PATH.is_file():
        raise SystemExit(f"Missing ledger: {DB_PATH}")
    replay_gaps()
    missing_shape()
    server = DashboardServer(("127.0.0.1", 8765), Handler)
    print(f"ToE dashboard http://127.0.0.1:8765/  (read-only {DB_PATH})", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()

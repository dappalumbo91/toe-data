"""Load the four observables that were still empty.

SPARC curves and Pantheon+ distances are catalogs. Each point is stored in
its own table and copied into measurement with use_for_dial = 0, so v_score
can name a row and v_tension does not fire. The Z hadronic pole cross section
is the one new dial bar. The GW150914 ringdown frequency is a 90% credible
interval from Carullo, Del Pozzo, and Veitch, not a 1σ dial bar.
"""

from __future__ import annotations

import hashlib
import math
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VENDOR = ROOT / "vendor"
SPARC_GALAXIES = VENDOR / "SPARC_Lelli2016c.mrt"
SPARC_CURVES = VENDOR / "MassModels_Lelli2016c.mrt"
PANTHEON = VENDOR / "Pantheon+SH0ES.dat"
PANTHEON_COV = VENDOR / "Pantheon+SH0ES_STAT+SYS.cov"
PANTHEON_COV_SHA256 = "abf806d966485e64afdb359c87bffc0ecc00d05eff0a31ced66f247385df0fdc"
PANTHEON_COV_BYTES = 33284960
PANTHEON_COV_N = 1701

PANTHEON_FIELDS = (
    ("CID", "cid", "text"),
    ("IDSURVEY", "idsurvey", "int"),
    ("zHD", "z_hd", "real"),
    ("zHDERR", "z_hd_err", "real"),
    ("zCMB", "z_cmb", "real"),
    ("zCMBERR", "z_cmb_err", "real"),
    ("zHEL", "z_hel", "real"),
    ("zHELERR", "z_hel_err", "real"),
    ("m_b_corr", "m_b_corr", "real"),
    ("m_b_corr_err_DIAG", "m_b_corr_err_diag", "real"),
    ("MU_SH0ES", "mu", "real"),
    ("MU_SH0ES_ERR_DIAG", "mu_err", "real"),
    ("CEPH_DIST", "ceph_dist", "real"),
    ("IS_CALIBRATOR", "is_calibrator", "int"),
    ("USED_IN_SH0ES_HF", "used_in_shoes_hf", "int"),
    ("c", "salt_c", "real"),
    ("cERR", "salt_c_err", "real"),
    ("x1", "salt_x1", "real"),
    ("x1ERR", "salt_x1_err", "real"),
    ("mB", "m_b", "real"),
    ("mBERR", "m_b_err", "real"),
    ("x0", "salt_x0", "real"),
    ("x0ERR", "salt_x0_err", "real"),
    ("COV_x1_c", "cov_x1_c", "real"),
    ("COV_x1_x0", "cov_x1_x0", "real"),
    ("COV_c_x0", "cov_c_x0", "real"),
    ("RA", "ra", "real"),
    ("DEC", "dec", "real"),
    ("HOST_RA", "host_ra", "real"),
    ("HOST_DEC", "host_dec", "real"),
    ("HOST_ANGSEP", "host_angsep", "real"),
    ("VPEC", "vpec", "real"),
    ("VPECERR", "vpec_err", "real"),
    ("MWEBV", "mw_ebv", "real"),
    ("HOST_LOGMASS", "host_logmass", "real"),
    ("HOST_LOGMASS_ERR", "host_logmass_err", "real"),
    ("PKMJD", "pkmjd", "real"),
    ("PKMJDERR", "pkmjd_err", "real"),
    ("NDOF", "ndof", "real"),
    ("FITCHI2", "fit_chi2", "real"),
    ("FITPROB", "fit_prob", "real"),
    ("m_b_corr_err_RAW", "m_b_corr_err_raw", "real"),
    ("m_b_corr_err_VPEC", "m_b_corr_err_vpec", "real"),
    ("biasCor_m_b", "bias_cor_m_b", "real"),
    ("biasCorErr_m_b", "bias_cor_err_m_b", "real"),
    ("biasCor_m_b_COVSCALE", "bias_cor_covscale", "real"),
    ("biasCor_m_b_COVADD", "bias_cor_covadd", "real"),
)


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise SystemExit(message)


def _galaxy_rows(path: Path) -> list[list[str]]:
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        parts = line.split()
        if len(parts) == 19 and parts[1].isdigit() and int(parts[1]) <= 11:
            rows.append(parts)
    _require(len(rows) == 175, f"SPARC galaxy table has {len(rows)} rows, expected 175")
    names = [row[0] for row in rows]
    _require(len(set(names)) == 175, "SPARC galaxy names are not unique")
    return rows


def _curve_rows(path: Path, galaxies: set[str]) -> list[list[str]]:
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        parts = line.split()
        if len(parts) != 10 or parts[0] not in galaxies:
            continue
        try:
            [float(item) for item in parts[1:]]
        except ValueError:
            continue
        rows.append(parts)
    _require(len(rows) == 3391, f"SPARC curve file has {len(rows)} points, expected 3391")
    return rows


def _load_sparc(conn: sqlite3.Connection, add_measurement) -> None:
    galaxies = _galaxy_rows(SPARC_GALAXIES)
    names = {row[0] for row in galaxies}
    curves = _curve_rows(SPARC_CURVES, names)
    conn.executemany(
        """
        INSERT INTO sparc_galaxy (
          galaxy, hubble_t, distance_mpc, distance_err_mpc, distance_method,
          inclination_deg, inclination_err_deg, lum_36, lum_36_err, reff_kpc,
          sbeff, rdisk_kpc, sbdisk, mhi, rhi_kpc, vflat, vflat_err, quality, reference
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        [
            (
                row[0],
                int(row[1]),
                float(row[2]),
                float(row[3]),
                int(row[4]),
                float(row[5]),
                float(row[6]),
                float(row[7]),
                float(row[8]),
                float(row[9]),
                float(row[10]),
                float(row[11]),
                float(row[12]),
                float(row[13]),
                float(row[14]),
                float(row[15]),
                float(row[16]),
                int(row[17]),
                row[18],
            )
            for row in galaxies
        ],
    )
    galaxy_distance = {row[0]: float(row[2]) for row in galaxies}
    point_rows = []
    for row in curves:
        distance = float(row[1])
        _require(
            abs(distance - galaxy_distance[row[0]]) <= 0.051,
            f"SPARC distance mismatch for {row[0]}: table {galaxy_distance[row[0]]}, curve {distance}",
        )
        point_rows.append(
            (
                row[0],
                distance,
                float(row[2]),
                float(row[3]),
                float(row[4]),
                float(row[5]),
                float(row[6]),
                float(row[7]),
                float(row[8]),
                float(row[9]),
            )
        )
    conn.executemany(
        """
        INSERT INTO sparc_point (
          galaxy, distance_mpc, radius_kpc, v_obs, v_obs_err, v_gas, v_disk, v_bulge, sb_disk, sb_bulge
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        point_rows,
    )
    for galaxy, distance, radius, v_obs, v_err, v_gas, v_disk, v_bulge, _sb_disk, _sb_bulge in point_rows:
        radius_text = f"{radius:.2f}"
        add_measurement(
            conn,
            dict(
                observable_id="rotation",
                source_id="sparc",
                quantity="Vobs",
                variant=f"{galaxy}@{radius_text}",
                value_text=f"{v_obs}",
                uncertainty_text=f"{v_err}",
                value_real=v_obs,
                unc_plus=v_err,
                unc_minus=v_err,
                unit="km s^-1",
                exact=0,
                truncated=0,
                confidence="1sigma",
                bar_role="experiment",
                use_for_dial=0,
                table_ref=f"SPARC mass model {galaxy} R={radius_text} kpc",
                notes=(
                    f"D={distance} Mpc. Vgas={v_gas}, Vdisk={v_disk}, Vbul={v_bulge} km/s, "
                    "with Vdisk and Vbul quoted at M/L = 1 solar mass per solar luminosity at 3.6 μm. "
                    "The uncertainty is the table's random error and does not include inclination. "
                    "Not a dial bar. Signed velocity contributions are stored as printed."
                ),
            ),
        )
    _load_sparc_baryons(conn, galaxies, point_rows)


def _load_sparc_baryons(
    conn: sqlite3.Connection,
    galaxies: list[list[str]],
    point_rows: list[tuple],
) -> None:
    """Equation (2) at Υ_disk = 0.5 and Υ_bul = 0.7.

    Equation (7) sets Υ_bul = 1.4 Υ_disk for galaxies with a bulge, and the
    paper then uses Υ⋆ for the disk. Figure 5 uses these two numbers. The
    ratio is this ledger's arithmetic. It is not a mean read off section 5.3.
    """
    upsilon_disk = 0.5
    upsilon_bulge = 0.7
    meta = {row[0]: (float(row[5]), int(row[17])) for row in galaxies}
    quality_counts: dict[int, int] = {}
    for row in galaxies:
        quality = int(row[17])
        quality_counts[quality] = quality_counts.get(quality, 0) + 1
    _require(
        quality_counts.get(1) == 99 and quality_counts.get(2) == 64 and quality_counts.get(3) == 12,
        f"SPARC quality counts {quality_counts}; the paper states 99, 64, and 12",
    )
    provisional = []
    for galaxy, _distance, radius, v_obs, v_err, v_gas, v_disk, v_bulge, _sb_disk, _sb_bulge in point_rows:
        inclination, quality = meta[galaxy]
        radicand = (
            abs(v_gas) * v_gas
            + upsilon_disk * abs(v_disk) * v_disk
            + upsilon_bulge * abs(v_bulge) * v_bulge
        )
        in_science = int(quality < 3 and inclination >= 30.0)
        provisional.append((galaxy, radius, radicand, v_obs, v_err, in_science))
    outermost_radius: dict[str, float] = {}
    for galaxy, radius, _radicand, _v_obs, _v_err, in_science in provisional:
        if not in_science:
            continue
        current = outermost_radius.get(galaxy)
        if current is None or radius > current:
            outermost_radius[galaxy] = radius
    _require(len(outermost_radius) > 0, "SPARC science sample is empty")
    rows = []
    for galaxy, radius, radicand, v_obs, v_err, in_science in provisional:
        if radicand < 0:
            v_bar = None
            ratio = None
            shortfall = 0
        else:
            v_bar = math.sqrt(radicand)
            if v_obs > 0:
                ratio = v_bar / v_obs
                shortfall = int((v_obs - v_bar) > v_err)
            else:
                ratio = None
                shortfall = 0
        outermost = int(in_science == 1 and outermost_radius.get(galaxy) == radius)
        rows.append(
            (
                galaxy,
                radius,
                upsilon_disk,
                upsilon_bulge,
                v_bar,
                radicand,
                ratio,
                shortfall,
                in_science,
                outermost,
            )
        )
    conn.executemany(
        """
        INSERT INTO sparc_baryon (
          galaxy, radius_kpc, upsilon_disk, upsilon_bulge, v_bar, radicand,
          ratio, shortfall, in_science, outermost
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        rows,
    )


def _load_pantheon(conn: sqlite3.Connection, add_measurement) -> None:
    lines = PANTHEON.read_text(encoding="utf-8").splitlines()
    header = lines[0].split()
    expected = [item[0] for item in PANTHEON_FIELDS]
    _require(header == expected, "Pantheon+SH0ES.dat header does not match the loader")
    parsed = []
    for line in lines[1:]:
        fields = line.split()
        _require(len(fields) == len(PANTHEON_FIELDS), f"Pantheon row has {len(fields)} columns")
        values = []
        for raw, (_src, _name, kind) in zip(fields, PANTHEON_FIELDS):
            if kind == "text":
                values.append(raw)
            elif kind == "int":
                values.append(int(float(raw)))
            else:
                values.append(float(raw))
        parsed.append(values)
    _require(len(parsed) == 1701, f"Pantheon+ has {len(parsed)} rows, expected 1701")
    columns = ", ".join(item[1] for item in PANTHEON_FIELDS)
    marks = ", ".join("?" for _ in PANTHEON_FIELDS)
    conn.executemany(f"INSERT INTO pantheon_sn ({columns}) VALUES ({marks})", parsed)
    cid_at = 0
    survey_at = 1
    z_at = 2
    mu_at = 10
    mu_err_at = 11
    cal_at = 13
    hf_at = 14
    for values in parsed:
        cid = values[cid_at]
        survey = values[survey_at]
        mu = values[mu_at]
        mu_err = values[mu_err_at]
        add_measurement(
            conn,
            dict(
                observable_id="snia",
                source_id="pantheon",
                quantity="MU_SH0ES",
                variant=f"{cid}:{survey}",
                value_text=f"{mu}",
                uncertainty_text=f"{mu_err}",
                value_real=mu,
                unc_plus=mu_err,
                unc_minus=mu_err,
                unit="mag",
                exact=0,
                truncated=0,
                confidence="1sigma",
                bar_role="experiment",
                use_for_dial=0,
                table_ref="Pantheon+SH0ES.dat MU_SH0ES",
                notes=(
                    f"zHD={values[z_at]}. IS_CALIBRATOR={values[cal_at]}. "
                    f"USED_IN_SH0ES_HF={values[hf_at]}. "
                    "The uncertainty is the diagonal MU_SH0ES error only. "
                    "The STAT+SYS covariance file is stored and hashed. "
                    "This row does not use it, and w0 is not recomputed. Not a dial bar. "
                    "Host fields of -999 or -9 are stored as printed."
                ),
            ),
        )


def _load_scalars(conn: sqlite3.Connection, add_measurement) -> None:
    add_measurement(
        conn,
        dict(
            observable_id="cross_section",
            source_id="pdg-2024",
            quantity="sigma0_had",
            variant="z_hadronic_pole",
            value_text="41.4802 ± 0.0325",
            uncertainty_text="0.0325",
            value_real=41.4802,
            unc_plus=0.0325,
            unc_minus=0.0325,
            unit="nb",
            exact=0,
            truncated=0,
            confidence="1sigma",
            bar_role="experiment",
            use_for_dial=1,
            table_ref="PDG Z boson listing, hadronic pole cross section, OUR EVALUATION",
            notes=(
                "σ0_h = 12π / M_Z² × Γ(e+e−) Γ(hadrons) / Γ_Z², in nb. "
                "The 2024 Z listing extracts as 41.4802 ± 0.0325 OUR EVALUATION. "
                "The 2025 listing page prints the same cell and cites S. Navas et al., "
                "Phys. Rev. D 110, 030001 (2024). This is the Z pole, not an energy-dependent "
                "hadronic series, and not the ATLAS fiducial cross section. CERN Open Data is not loaded."
            ),
        ),
    )
    # Carullo, Del Pozzo, and Veitch, Phys. Rev. D 99, 123029 (2019).
    # The paper states that, unless noted, bounds are 90% credible regions.
    # f = 234 +11 / -12 Hz, tau = 4.0 +1.5 / -1.0 ms, from the single damped sinusoid.
    ringdown_rows = (
        (
            "frequency",
            "234 +11 −12",
            "+11 / −12",
            234.0,
            11.0,
            12.0,
            "Hz",
            "Agnostic single-damped-sinusoid central frequency. The paper cannot assign a unique (ℓ,m,n) label at this signal-to-noise ratio.",
        ),
        (
            "damping_time",
            "4.0 +1.5 −1.0",
            "+1.5 / −1.0",
            4.0,
            1.5,
            1.0,
            "ms",
            "Damping time from the same single-damped-sinusoid posterior as the frequency.",
        ),
        (
            "amplitude",
            "(3.22 +1.4 −1.1) × 10^-21",
            "+1.4 / −1.1 × 10^-21",
            3.22e-21,
            1.4e-21,
            1.1e-21,
            "1",
            "Strain amplitude from the same paragraph as the frequency. The detector strain series is not copied.",
        ),
        (
            "start_time",
            "3.9 ± 0.3",
            "0.3",
            3.9,
            0.3,
            0.3,
            "ms",
            "Start time after the waveform peak, inferred with the prior uniform on 10 to 20 remnant masses. The paper says this posterior depends on that prior.",
        ),
    )
    for variant, value_text, unc_text, value, plus, minus, unit, detail in ringdown_rows:
        add_measurement(
            conn,
            dict(
                observable_id="ringdown",
                source_id="carullo-2019",
                quantity="gw150914_ringdown",
                variant=variant,
                value_text=value_text,
                uncertainty_text=unc_text,
                value_real=value,
                unc_plus=plus,
                unc_minus=minus,
                unit=unit,
                exact=0,
                truncated=0,
                confidence="90pct",
                bar_role="experiment",
                use_for_dial=0,
                table_ref="Phys. Rev. D 99, 123029 (2019), agnostic damped sinusoid",
                notes=(
                    "Carullo, Del Pozzo, and Veitch. Not the LIGO/Virgo detection-paper table. "
                    "The detection papers describe a sweep from 35 to 250 Hz and do not quote this fit. "
                    "Bounds are 90% credible intervals, so this row is not a 1σ dial bar. "
                    "An erratum, Phys. Rev. D 100, 089903 (2019), exists and was not separately ingested. "
                    + detail
                ),
            ),
        )


def _load_pantheon_cov(conn: sqlite3.Connection) -> None:
    data = PANTHEON_COV.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    _require(len(data) == PANTHEON_COV_BYTES, f"Pantheon covariance is {len(data)} bytes")
    _require(digest == PANTHEON_COV_SHA256, "Pantheon covariance SHA-256 does not match the pin")
    tokens = data.decode("utf-8").split()
    n = int(tokens[0])
    entries = tokens[1:]
    _require(n == PANTHEON_COV_N, f"Pantheon covariance N is {n}")
    _require(len(entries) == n * n, f"Pantheon covariance has {len(entries)} entries")
    for token in entries:
        float(token)
    conn.execute(
        """
        INSERT INTO pantheon_cov (id, n, n_entries, nbytes, sha256, layout)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            "stat+sys",
            n,
            len(entries),
            len(data),
            digest,
            "First line N, then N*N row-major entries from "
            "Pantheon+SH0ES_STAT+SYS.cov. GitHub git blob "
            "d1a1498154e7ba826df14bdbef35ebcb7f5efba1 is the contents API id, "
            "not this SHA-256. The matrix was not used to recompute w0.",
        ),
    )


def seed_catalogs(conn: sqlite3.Connection, add_measurement) -> None:
    for path in (SPARC_GALAXIES, SPARC_CURVES, PANTHEON, PANTHEON_COV):
        if not path.exists():
            raise SystemExit(f"Missing catalog file: {path}")
    _load_sparc(conn, add_measurement)
    _load_pantheon(conn, add_measurement)
    _load_pantheon_cov(conn)
    _load_scalars(conn, add_measurement)

"""Build toe.sqlite, the reference ledger for the ToE dial.

Published numbers stay in measurement, pdg_particle, and the CODATA import.
FSOT-2.1-Lean leaves that land inside a dial bar are written to theory_run and prediction. v_score reads them. A miss stays a hypothesis.
"""

from __future__ import annotations

import math
import shutil
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VENDOR = ROOT / "vendor"
DB_PATH = ROOT / "toe.sqlite"
SCHEMA = ROOT / "schema.sql"
CODATA_SRC = Path(r"K:\FSOT-PublicData\open_science_large\codata\allascii.txt")
CODATA_DST = VENDOR / "allascii.txt"
PDG_PATH = VENDOR / "mass_width_2024.txt"


def parse_codata_token(token: str) -> tuple[float | None, bool]:
    truncated = "..." in token
    cleaned = token.replace("...", "").replace(" ", "")
    if cleaned == "":
        return None, truncated
    return float(cleaned), truncated


def load_codata(conn: sqlite3.Connection) -> int:
    text = CODATA_DST.read_text(encoding="utf-8")
    rows = []
    started = False
    for line in text.splitlines():
        if line.startswith("---"):
            started = True
            continue
        if not started or not line.strip():
            continue
        padded = line.ljust(110)
        quantity = padded[0:60].strip()
        value_text = padded[60:85].strip()
        uncertainty_text = padded[85:110].strip()
        unit = padded[110:].strip()
        if not quantity or not value_text:
            continue
        exact = uncertainty_text == "(exact)"
        truncated = False
        value_real = None
        unc = None
        if exact:
            value_real, truncated = parse_codata_token(value_text)
            unc = 0.0
        else:
            value_real, truncated = parse_codata_token(value_text)
            unc, _ = parse_codata_token(uncertainty_text)
        rows.append(
            (
                None,
                "codata-2022",
                quantity,
                "codata_2022",
                value_text,
                uncertainty_text,
                value_real,
                unc,
                unc,
                None,
                None,
                unit or None,
                1 if exact else 0,
                1 if truncated else 0,
                None,
                "exact" if exact else "1sigma",
                "codata_table",
                0,
                "NIST CODATA 2022 allascii",
                "Full NIST listing. A truncated exact value keeps the printed digits only.",
            )
        )
    conn.executemany(
        """
        INSERT INTO measurement (
          observable_id, source_id, quantity, variant, value_text, uncertainty_text,
          value_real, unc_plus, unc_minus, range_low, range_high, unit, exact,
          truncated, limit_kind, confidence, bar_role, use_for_dial, table_ref, notes
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        rows,
    )
    return len(rows)


def blank_float(field: str) -> float | None:
    token = field.strip()
    if token == "":
        return None
    return float(token)


def load_pdg(conn: sqlite3.Connection) -> int:
    count = 0
    for line in PDG_PATH.read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("*") or line.startswith(" Particle"):
            continue
        if len(line) < 108:
            continue
        ids = [line[i : i + 8].strip() for i in (0, 8, 16, 24)]
        ids = [item for item in ids if item]
        if not ids:
            continue
        mass = blank_float(line[33:51])
        mass_plus = blank_float(line[52:60])
        mass_minus = blank_float(line[61:69])
        width = blank_float(line[70:88])
        width_plus = blank_float(line[89:97])
        width_minus = blank_float(line[98:106])
        name_field = line[107:128]
        parts = name_field.rstrip().rsplit(None, 1)
        if len(parts) == 2:
            name, charges = parts
        else:
            name, charges = name_field.strip(), ""
        if mass_minus is not None:
            mass_minus = abs(mass_minus)
        if width_minus is not None:
            width_minus = abs(width_minus)
        conn.execute(
            """
            INSERT INTO pdg_particle (
              pdg_ids, name, charges, mass_GeV, mass_unc_plus, mass_unc_minus,
              width_GeV, width_unc_plus, width_unc_minus, name_field
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                " ".join(ids),
                name,
                charges,
                mass,
                mass_plus,
                mass_minus,
                width,
                width_plus,
                width_minus,
                name_field.rstrip(),
            ),
        )
        count += 1
    return count


def add_measurement(conn: sqlite3.Connection, row: dict) -> None:
    columns = [
        "observable_id",
        "source_id",
        "quantity",
        "variant",
        "value_text",
        "uncertainty_text",
        "value_real",
        "unc_plus",
        "unc_minus",
        "range_low",
        "range_high",
        "unit",
        "exact",
        "truncated",
        "limit_kind",
        "confidence",
        "bar_role",
        "use_for_dial",
        "table_ref",
        "notes",
    ]
    values = [row.get(name) for name in columns]
    conn.execute(
        f"INSERT INTO measurement ({', '.join(columns)}) VALUES ({', '.join('?' for _ in columns)})",
        values,
    )


def link_codata(conn: sqlite3.Connection, quantity: str, observable_id: str, use_for_dial: int, bar_role: str, notes: str) -> None:
    cur = conn.execute(
        """
        UPDATE measurement
        SET observable_id = ?, use_for_dial = ?, bar_role = ?, notes = ?
        WHERE source_id = 'codata-2022' AND quantity = ?
        """,
        (observable_id, use_for_dial, bar_role, notes, quantity),
    )
    if cur.rowcount != 1:
        raise SystemExit(f"CODATA link failed for {quantity!r}: {cur.rowcount} rows")


def insert_sources(conn: sqlite3.Connection) -> None:
    conn.executemany(
        "INSERT INTO source (id, title, citation, url, version, published) VALUES (?, ?, ?, ?, ?, ?)",
        [
            (
                "codata-2022",
                "CODATA recommended values of the fundamental physical constants: 2022",
                "Tiesinga, Mohr, Newell, and Taylor, Rev. Mod. Phys. 97, 025002 (2025); NIST allascii listing of the 2022 adjustment",
                "https://physics.nist.gov/cuu/Constants/Table/allascii.txt",
                "2022 adjustment, Web Version 9.0",
                "2025-04-30",
            ),
            (
                "pdg-2024",
                "Review of Particle Physics",
                "S. Navas et al. (Particle Data Group), Phys. Rev. D 110, 030001 (2024)",
                "https://pdg.lbl.gov/2024/",
                "2024",
                "2024-08-01",
            ),
            (
                "pdg-2024-mc",
                "PDG Monte Carlo mass and width table",
                "Particle Data Group mass_width_2024.txt, generated 31 May 2024 from the 2024 Review. For Monte Carlo programs.",
                "https://pdg.lbl.gov/2024/mcdata/mass_width_2024.txt",
                "2024",
                "2024-05-31",
            ),
            (
                "pdg-ckm-2024",
                "PDG CKM magnitudes",
                "Magnitudes attributed to PDG 2024 in arXiv:2408.07407 Table 1. |Vud| = 0.97367 ± 0.00032 is also eq. (12.7) of the PDG CKM review dated 1 Dec 2025.",
                "https://pdg.lbl.gov/2025/reviews/rpp2025-rev-ckm-matrix.pdf",
                "PDG 2024 magnitudes",
                "2024",
            ),
            (
                "nufit-6.0",
                "NuFIT 6.0",
                "Esteban et al., JHEP 12 (2024) 216, arXiv:2410.05380. Parameter table NuFIT 6.0 (2024).",
                "http://www.nu-fit.org/sites/default/files/v60.tbl-parameters.pdf",
                "6.0",
                "2024-10",
            ),
            (
                "planck-2018",
                "Planck 2018 results. VI. Cosmological parameters",
                "Planck Collaboration, Astron. Astrophys. 641, A6 (2020), arXiv:1807.06209. Base-ΛCDM column TT,TE,EE+lowE+lensing also printed in arXiv:1807.06211 Table 2.",
                "https://arxiv.org/abs/1807.06209",
                "2018",
                "2020",
            ),
            (
                "h0dn-2026",
                "The Local Distance Network",
                "H0DN Collaboration, Astron. Astrophys. 708, A166 (2026)",
                "https://doi.org/10.1051/0004-6361/202557993",
                "A&A 708, A166",
                "2026",
            ),
            (
                "muon-g2-2025",
                "Muon g-2 final measurement and the 2025 theory update",
                "Aguillard et al. (Muon g−2 Collaboration), Phys. Rev. Lett. 135, 101802 (2025). Standard Model update: Aliberti et al., Phys. Rep. 1143, 1 (2025), arXiv:2505.21476.",
                "https://muon-gm2-theory.illinois.edu/white-paper-25/",
                "E989 final + WP25",
                "2025",
            ),
            (
                "fixsen-2009",
                "CMB monopole temperature",
                "D. J. Fixsen, Astrophys. J. 707, 916 (2009)",
                "https://doi.org/10.1088/0004-637X/707/2/916",
                "2009",
                "2009",
            ),
            (
                "lambda",
                "NASA LAMBDA and ESA Planck Legacy Archive",
                "Planck Legacy Archive PR3 maps, spectra, and likelihoods",
                "https://lambda.gsfc.nasa.gov/product/planck/",
                "PR3",
                "2018",
            ),
            (
                "desi",
                "DESI data releases",
                "Dark Energy Spectroscopic Instrument public BAO releases",
                "https://data.desi.lbl.gov/",
                "DR1/DR2",
                None,
            ),
            (
                "pantheon",
                "Pantheon+ and SH0ES",
                "D. Brout et al., Astrophys. J. 938, 110 (2022). SH0ES: A. G. Riess et al., Astrophys. J. Lett. 934, L7 (2022). Distance vector file Pantheon+SH0ES.dat.",
                "https://github.com/PantheonPlusSH0ES/DataRelease",
                "Pantheon+",
                "2022",
            ),
            (
                "sparc",
                "SPARC galaxy rotation curves",
                "F. Lelli, S. S. McGaugh, and J. M. Schombert, Astron. J. 152, 157 (2016)",
                "https://doi.org/10.3847/0004-6256/152/6/157",
                "SPARC",
                "2016",
            ),
            (
                "carullo-2019",
                "Observational black hole spectroscopy of GW150914",
                "G. Carullo, W. Del Pozzo, and J. Veitch, Phys. Rev. D 99, 123029 (2019). Erratum: Phys. Rev. D 100, 089903 (2019).",
                "https://arxiv.org/abs/1902.07527",
                "Phys. Rev. D 99, 123029",
                "2019-06-28",
            ),
            (
                "gwosc",
                "Gravitational Wave Open Science Center",
                "LIGO/Virgo/KAGRA strain and event catalogs, including black-hole ringdown events",
                "https://gwosc.org/",
                None,
                None,
            ),
            (
                "eotwash",
                "Eöt-Wash torsion-balance tests",
                "Short-range inverse-square tests. Anchor paper: Kapner et al., Phys. Rev. Lett. 98, 021101 (2007). Later runs are in the group publications.",
                "https://www.npl.washington.edu/eotwash/",
                None,
                "2007",
            ),
            (
                "llr",
                "Lunar laser ranging",
                "Apollo, Lunokhod, and APOLLO normal points. Equivalence-principle and Ġ/G constraints.",
                "https://ilrs.gsfc.nasa.gov/",
                None,
                None,
            ),
            (
                "cern-open",
                "CERN Open Data and PDG cross-section listings",
                "Scattering cross sections are a compilation, not one number. PDG listings plus CERN Open Data.",
                "https://opendata.cern.ch/",
                None,
                None,
            ),
            (
                "clocks",
                "Atomic-clock gravitational redshift",
                "Pound–Rebka and modern optical-clock redshift tests.",
                "https://physics.nist.gov/",
                None,
                None,
            ),
            (
                "sk-proton-2020",
                "Super-Kamiokande proton decay, two-body pion modes",
                "Takenaka et al., Phys. Rev. D 102, 112011 (2020)",
                "https://doi.org/10.1103/PhysRevD.102.112011",
                "SK I–IV",
                "2020",
            ),
            (
                "sk-proton-2024",
                "Super-Kamiokande proton decay, eta modes",
                "Super-Kamiokande Collaboration, Phys. Rev. D 110, 112011 (2024)",
                "https://doi.org/10.1103/PhysRevD.110.112011",
                "0.373 Mton·years",
                "2024",
            ),
            (
                "sk-proton-2026",
                "Super-Kamiokande proton decay, three-body pion modes",
                "Super-Kamiokande Collaboration, Phys. Rev. D 114, 072009 (2026)",
                "https://doi.org/10.1103/frxr-pk3t",
                "0.401 Mton·years",
                "2026",
            ),
            (
                "lee-2020",
                "Eöt-Wash inverse-square test at 52 μm",
                "J. G. Lee, E. G. Adelberger, T. S. Cook, S. M. Fleischer, and B. R. Heckel, Phys. Rev. Lett. 124, 101101 (2020)",
                "https://doi.org/10.1103/PhysRevLett.124.101101",
                "2020",
                "2020-03-13",
            ),
            (
                "llr-2026",
                "Lunar laser ranging equivalence-principle residuals",
                "J. Ke, J. Luo, Q. Li, Y.-J. Tan, and C.-G. Shao, Phys. Rev. D 114, 084008 (2026)",
                "https://arxiv.org/abs/2609.15303",
                "EPM21, INPOP21, DE430",
                "2026",
            ),
            (
                "takamoto-2020",
                "Tokyo Skytree optical-clock redshift",
                "Takamoto et al., Nature Photonics 14, 411 (2020)",
                "https://doi.org/10.1038/s41566-020-0619-8",
                "450 m",
                "2020",
            ),
            (
                "bothwell-2022",
                "Millimetre-scale gravitational redshift",
                "Bothwell et al., Nature 602, 420 (2022)",
                "https://doi.org/10.1038/s41586-021-04349-7",
                "2022",
                "2022-02-16",
            ),
            (
                "desi-dr2",
                "DESI DR2 baryon acoustic oscillations",
                "DESI Collaboration, Phys. Rev. D 112, 083515 (2025), arXiv:2503.14738, Table IV",
                "https://arxiv.org/abs/2503.14738",
                "DR2",
                "2025",
            ),
            (
                "gw150914",
                "GW150914 source parameters",
                "Abbott et al., Phys. Rev. Lett. 116, 061102 (2016); GWOSC event summary",
                "https://gwosc.org/events/GW150914/",
                "detection paper",
                "2016",
            ),
        ],
    )


def seed(conn: sqlite3.Connection) -> None:
    conn.executemany(
        "INSERT INTO domain (id, name, why, sort_order) VALUES (?, ?, ?, ?)",
        [
            ("constants", "Fundamental constants", "The geometry has to land on the measured baselines, starting with the dimensionless ratios.", 1),
            ("particle", "Quantum and particle physics", "Electromagnetism, the strong force, and the weak force, including the known mixing matrices.", 2),
            ("early", "Early universe and cosmology", "The regime where quantum mechanics and gravity overlap: CMB, BAO, and primordial abundances.", 3),
            ("late", "Late-universe expansion and gravity", "Dark matter, dark energy, the Hubble tension, rotation curves, lensing, and black-hole ringdown.", 4),
            ("precision", "Precision gravity and equivalence", "Sub-millimeter inverse-square tests, lunar laser ranging, and gravitational redshift.", 5),
        ],
    )

    conn.executemany(
        "INSERT INTO criterion (id, name, statement, failure_mode, sort_order) VALUES (?, ?, ?, ?, ?)",
        [
            (
                "consistency",
                "Mathematical consistency",
                "Gravitational loops must stay finite without a renormalization patch, and quantum probabilities must sum to 1.",
                "An uncanceled infinity, or a probability that leaks or exceeds 1.",
                1,
            ),
            (
                "correspondence",
                "Reduction to known physics",
                "Massive slow motion must recover general relativity. High-energy scattering with gravity turned off must recover the Standard Model, including ordinary chemistry.",
                "Newton, Einstein, or the Standard Model fails in the regime where it is already measured.",
                2,
            ),
            (
                "no-free-parameters",
                "Derivation of the constants",
                "The measured constants, above all the dimensionless ones, have to come out of the geometry. Pasting a lab number into the formula is not a derivation.",
                "A constant is an input instead of an output.",
                3,
            ),
            (
                "falsifiable",
                "Falsifiability",
                "The equation has to name a new measurement it could fail: proton decay, a short-distance gravity deviation, or a primordial-wave signature.",
                "The formula is adjusted until it only retells existing data.",
                4,
            ),
        ],
    )

    conn.executemany(
        "INSERT INTO dial_step (id, name, statement, sort_order) VALUES (?, ?, ?, ?)",
        [
            (
                "anchors",
                "Lock the anchor ratios",
                "Score dimensionless ratios first. The proton-to-electron mass ratio and the fine-structure constant do not depend on the choice of meter or second.",
                1,
            ),
            (
                "limits",
                "Run the limit checks",
                "Take h to 0, speed far below c, and radius toward 0. Classical mechanics, general relativity, and a finite density each have to appear on their own.",
                2,
            ),
            (
                "cross-domain",
                "Cross-domain stress test",
                "One adjustment is scored against the particle table and the cosmological parameters together. A fit that fixes quarks and tears up galaxies is a miss.",
                3,
            ),
        ],
    )


    conn.executemany(
        "INSERT INTO limit_check (id, name, variable, limit_description, must_recover, criterion_id) VALUES (?, ?, ?, ?, ?, ?)",
        [
            ("h-to-0", "Classical limit", "h", "Planck constant taken to 0.", "Classical mechanics.", "correspondence"),
            ("slow", "Weak slow motion", "v/c", "Speeds far below c and weak fields.", "Newtonian gravity and, at the next order, general relativity.", "correspondence"),
            ("high-energy", "Particle limit", "energy", "Gravity negligible against the Standard Model scales.", "The Standard Model, including chemistry.", "correspondence"),
            ("r-to-0", "Short-distance gravity", "r", "Radius taken toward 0 inside a horizon.", "Density and curvature stay finite. No divide-by-zero.", "consistency"),
            ("unitarity", "Probability sum", "probabilities", "Every outcome of one event.", "The probabilities sum to 1.", "consistency"),
        ],
    )

    conn.executemany(
        "INSERT INTO correspondence (id, regime, must_recover, breaks_if) VALUES (?, ?, ?, ?)",
        [
            ("newton", "Planets and laboratories", "Newtonian inverse-square gravity.", "Orbits or the Cavendish experiment move off the measured G."),
            ("einstein", "Massive slow bodies and light deflection", "Einstein gravity.", "Light deflection, perihelion, or gravitational redshift misses the measured effect."),
            ("standard-model", "Collider energies with gravity negligible", "The Standard Model particle content, masses, and mixings.", "A cross section, a mass, or a mixing angle leaves its published bar."),
            ("chemistry", "Atoms and molecules", "The Rydberg structure and ordinary chemistry.", "The electron mass or the fine-structure constant is off its bar."),
        ],
    )

    observables = [
        ("alpha", "constants", "Fine-structure constant", "α", "anchor", 1, "1", "Dimensionless electromagnetic anchor.", 1, 10),
        ("alpha_inv", "constants", "Inverse fine-structure constant", "α⁻¹", "anchor", 1, "1", "Same anchor, written as the inverse.", 1, 11),
        ("mp_me", "constants", "Proton-electron mass ratio", "m_p/m_e", "anchor", 1, "1", "Dimensionless mass anchor.", 1, 12),
        ("h", "constants", "Planck constant", "h", "definition", 0, "J Hz^-1", "Exact by the 2019 SI. Fixes a unit. Not a zero-width dial bar.", 1, 20),
        ("c", "constants", "Speed of light in vacuum", "c", "definition", 0, "m s^-1", "Exact by the 2019 SI. Fixes a unit. Not a zero-width dial bar.", 1, 21),
        ("G", "constants", "Newtonian constant of gravitation", "G", "constant", 0, "m^3 kg^-1 s^-2", "Measured gravitational strength.", 1, 22),
        ("m_e", "constants", "Electron mass", "m_e", "mass", 0, "kg", "CODATA electron mass.", 1, 30),
        ("m_mu", "constants", "Muon mass", "m_μ", "mass", 0, "MeV", "CODATA muon mass.", 1, 31),
        ("m_tau", "particle", "Tau mass", "m_τ", "mass", 0, "GeV", "PDG Monte Carlo table.", 1, 32),
        ("m_p", "constants", "Proton mass", "m_p", "mass", 0, "MeV", "CODATA proton mass.", 1, 33),
        ("m_u", "particle", "Up quark mass", "m_u", "mass", 0, "MeV", "Running MS-bar mass at 2 GeV.", 1, 40),
        ("m_d", "particle", "Down quark mass", "m_d", "mass", 0, "MeV", "Running MS-bar mass at 2 GeV.", 1, 41),
        ("m_s", "particle", "Strange quark mass", "m_s", "mass", 0, "MeV", "Running MS-bar mass at 2 GeV.", 1, 42),
        ("m_c", "particle", "Charm quark mass", "m_c", "mass", 0, "GeV", "PDG Monte Carlo table entry. Confirm the summary-table scheme before a kill.", 1, 43),
        ("m_b", "particle", "Bottom quark mass", "m_b", "mass", 0, "GeV", "PDG Monte Carlo table entry. Confirm the summary-table scheme before a kill.", 1, 44),
        ("m_t", "particle", "Top quark mass", "m_t", "mass", 0, "GeV", "PDG Monte Carlo table entry.", 1, 45),
        ("m_H", "particle", "Higgs boson mass", "m_H", "mass", 0, "GeV", "PDG Monte Carlo table.", 1, 46),
        ("m_W", "particle", "W boson mass", "m_W", "mass", 0, "GeV", "PDG Monte Carlo table.", 1, 47),
        ("m_Z", "particle", "Z boson mass", "m_Z", "mass", 0, "GeV", "PDG Monte Carlo table.", 1, 48),
        ("a_mu", "particle", "Muon magnetic anomaly", "a_μ", "anomaly", 1, "1", "Experimental world average is the bar. The Standard Model value is stored beside it and is not the bar.", 1, 60),
        ("sin2_12", "particle", "PMNS sin²θ12", "sin²θ12", "mixing", 1, "1", "Neutrino solar mixing.", 1, 70),
        ("sin2_23", "particle", "PMNS sin²θ23", "sin²θ23", "mixing", 1, "1", "Neutrino atmospheric mixing. Octant still open.", 1, 71),
        ("sin2_13", "particle", "PMNS sin²θ13", "sin²θ13", "mixing", 1, "1", "Reactor mixing. Dial bar is NuFIT 6.0 with Super-Kamiokande, normal ordering.", 1, 72),
        ("delta_cp", "particle", "PMNS δCP", "δ_CP", "mixing", 0, "deg", "Leptonic CP phase. Dial bar is NuFIT 6.0 with Super-Kamiokande, normal ordering.", 1, 73),
        ("dm2_21", "particle", "Solar mass splitting", "Δm²21", "mixing", 0, "eV^2", "Neutrino solar splitting.", 1, 74),
        ("dm2_3l", "particle", "Atmospheric mass splitting", "Δm²3ℓ", "mixing", 0, "eV^2", "Sign follows the mass ordering.", 1, 75),
        ("Vud", "particle", "CKM |Vud|", "|Vud|", "mixing", 1, "1", "First-row CKM element.", 1, 80),
        ("Vus", "particle", "CKM |Vus|", "|Vus|", "mixing", 1, "1", "Cabibbo element.", 1, 81),
        ("Vub", "particle", "CKM |Vub|", "|Vub|", "mixing", 1, "1", "Direct magnitude, not a unitarity fit.", 1, 82),
        ("Vcd", "particle", "CKM |Vcd|", "|Vcd|", "mixing", 1, "1", "Direct magnitude.", 1, 83),
        ("Vcs", "particle", "CKM |Vcs|", "|Vcs|", "mixing", 1, "1", "Direct magnitude.", 1, 84),
        ("Vcb", "particle", "CKM |Vcb|", "|Vcb|", "mixing", 1, "1", "Direct magnitude.", 1, 85),
        ("Vtd", "particle", "CKM |Vtd|", "|Vtd|", "mixing", 1, "1", "Direct magnitude.", 1, 86),
        ("Vts", "particle", "CKM |Vts|", "|Vts|", "mixing", 1, "1", "Direct magnitude.", 1, 87),
        ("Vtb", "particle", "CKM |Vtb|", "|Vtb|", "mixing", 1, "1", "Direct magnitude. Can sit above 1 because unitarity is not imposed.", 1, 88),
        ("cross_section", "particle", "Scattering cross sections", "σ", "compilation", 0, "nb", "The dial bar is the PDG Z hadronic pole cross section. The energy-dependent series is not loaded.", 1, 90),
        ("T_cmb", "early", "CMB monopole temperature", "T_CMB", "cosmology", 0, "K", "Monopole temperature of the microwave sky.", 1, 100),
        ("omega_b", "early", "Baryon density", "Ω_b h²", "cosmology", 1, "1", "Planck 2018 base ΛCDM, TT,TE,EE+lowE+lensing.", 1, 110),
        ("omega_c", "early", "Cold dark matter density", "Ω_c h²", "cosmology", 1, "1", "Planck 2018 base ΛCDM, same column.", 1, 111),
        ("theta_MC", "early", "Acoustic scale", "100θ_MC", "cosmology", 1, "1", "Planck 2018 base ΛCDM, same column.", 1, 112),
        ("tau_re", "early", "Reionization optical depth", "τ", "cosmology", 1, "1", "Planck 2018 base ΛCDM, same column.", 1, 113),
        ("ln_As", "early", "Primordial amplitude", "ln(10¹⁰ A_s)", "cosmology", 1, "1", "Planck 2018 base ΛCDM, same column.", 1, 114),
        ("n_s", "early", "Scalar spectral index", "n_s", "cosmology", 1, "1", "Planck 2018 base ΛCDM, same column.", 1, 115),
        ("H0", "late", "Hubble constant", "H₀", "tension", 0, "km s^-1 Mpc^-1", "Early-universe inference and the local ladder are separate rows. They are not averaged.", 1, 120),
        ("Omega_m", "late", "Matter density", "Ω_m", "cosmology", 1, "1", "Derived under base ΛCDM from the Planck 2018 column.", 1, 121),
        ("sigma8", "late", "Fluctuation amplitude", "σ₈", "cosmology", 1, "1", "Derived under base ΛCDM from the Planck 2018 column.", 1, 122),
        ("Omega_L", "late", "Dark-energy density", "Ω_Λ", "cosmology", 1, "1", "Derived under base ΛCDM from the Planck 2018 column.", 1, 123),
        ("N_eff", "early", "Extra relativistic degrees of freedom", "N_eff", "extension", 1, "1", "Planck plus BAO, one-parameter extension.", 1, 130),
        ("sum_mnu", "early", "Neutrino mass sum", "Σm_ν", "limit", 0, "eV", "Planck plus BAO upper limit.", 1, 131),
        ("r_tensor", "early", "Tensor-to-scalar ratio", "r_0.002", "limit", 1, "1", "Upper limit from Planck plus BAO, BICEP2, and Keck.", 1, 132),
        ("Y_p", "early", "Primordial helium abundance", "Y_p", "abundance", 1, "1", "PDG 2024 recommended HII-region abundance.", 1, 140),
        ("D_H", "early", "Primordial deuterium", "D/H", "abundance", 1, "1", "PDG 2024 recommended high-redshift absorber abundance.", 1, 141),
        ("Li7_H", "early", "Primordial lithium", "⁷Li/H", "abundance", 1, "1", "PDG 2024 Spite-plateau recommendation. The lithium problem stays unresolved.", 1, 142),
        ("snia", "late", "Type Ia supernova distances", "μ(z)", "catalog", 0, "mag", "Pantheon+SH0ES distance moduli are loaded. The STAT+SYS covariance file is hashed and is not a dial. Not one dial number.", 1, 150),
        ("rotation", "late", "Galaxy rotation curves", "V(r)", "catalog", 0, "km s^-1", "SPARC mass-model curves are loaded. Individual points are not dial bars.", 1, 151),
        ("lensing", "late", "Gravitational lensing maps", "κ", "catalog", 0, None, "Planck 2018 lensing amplitude is loaded. The maps are not copied.", 1, 152),
        ("ringdown", "late", "Black-hole ringdown waveforms", "h(t)", "catalog", 0, None, "A GW150914 frequency from Carullo et al. 2019 is loaded at 90% credibility. It is not a 1σ dial bar. The strain is not copied.", 1, 153),
        ("isl", "precision", "Sub-millimeter inverse-square test", "α_Yukawa(λ)", "limit", 1, "1", "Lee et al. 2020 headline point. The α(λ) contour is not copied.", 1, 160),
        ("llr_ep", "precision", "Lunar equivalence principle", "Δ(m_g/m_i)", "limit", 1, "1", "2026 Earth-Moon mass-ratio measurement. Normal points are not copied.", 1, 161),
        ("redshift", "precision", "Gravitational redshift", "α", "catalog", 0, "1", "Tokyo Skytree deviation from the general-relativistic redshift.", 1, 162),
        ("proton_decay", "particle", "Proton decay", "τ(p→e⁺π⁰)", "novel", 0, "yr", "Experimental lower limits. The dial bar is the Super-Kamiokande p→e+π0 channel.", 1, 170),
        ("tau_n", "early", "Neutron lifetime", "τ_n", "lifetime", 0, "s", "Experimental input to Big Bang nucleosynthesis.", 0, 143),
        ("bao_bgs_dv", "early", "BAO BGS isotropic distance", "D_V/r_d", "bao", 1, "1", "DESI DR2 bright-galaxy sample at z_eff = 0.295.", 1, 180),
        ("bao_lrg1_dm", "early", "BAO LRG1 transverse distance", "D_M/r_d", "bao", 1, "1", "DESI DR2 LRG1 at z_eff = 0.510.", 1, 181),
        ("bao_lrg1_dh", "early", "BAO LRG1 Hubble distance", "D_H/r_d", "bao", 1, "1", "DESI DR2 LRG1 at z_eff = 0.510. Paired with the transverse distance.", 1, 182),
        ("bao_lrg2_dm", "early", "BAO LRG2 transverse distance", "D_M/r_d", "bao", 1, "1", "DESI DR2 LRG2 at z_eff = 0.706.", 1, 183),
        ("bao_lrg2_dh", "early", "BAO LRG2 Hubble distance", "D_H/r_d", "bao", 1, "1", "DESI DR2 LRG2 at z_eff = 0.706.", 1, 184),
        ("bao_lrg3elg_dm", "early", "BAO LRG3+ELG1 transverse distance", "D_M/r_d", "bao", 1, "1", "DESI DR2 combined LRG3+ELG1 at z_eff = 0.934.", 1, 185),
        ("bao_lrg3elg_dh", "early", "BAO LRG3+ELG1 Hubble distance", "D_H/r_d", "bao", 1, "1", "DESI DR2 combined LRG3+ELG1 at z_eff = 0.934.", 1, 186),
        ("bao_elg2_dm", "early", "BAO ELG2 transverse distance", "D_M/r_d", "bao", 1, "1", "DESI DR2 ELG2 at z_eff = 1.321.", 1, 187),
        ("bao_elg2_dh", "early", "BAO ELG2 Hubble distance", "D_H/r_d", "bao", 1, "1", "DESI DR2 ELG2 at z_eff = 1.321.", 1, 188),
        ("bao_qso_dm", "early", "BAO QSO transverse distance", "D_M/r_d", "bao", 1, "1", "DESI DR2 quasars at z_eff = 1.484.", 1, 189),
        ("bao_qso_dh", "early", "BAO QSO Hubble distance", "D_H/r_d", "bao", 1, "1", "DESI DR2 quasars at z_eff = 1.484.", 1, 190),
        ("bao_lya_dm", "early", "BAO Lyα transverse distance", "D_M/r_d", "bao", 1, "1", "DESI DR2 Lyman-alpha forest at z_eff = 2.330.", 1, 191),
        ("bao_lya_dh", "early", "BAO Lyα Hubble distance", "D_H/r_d", "bao", 1, "1", "DESI DR2 Lyman-alpha forest at z_eff = 2.330.", 1, 192),
        ("gw150914", "late", "GW150914 source parameters", "M, χ", "event", 0, None, "Detection-paper masses, spin, distance, and redshift. The strain is a separate archive.", 0, 154),
    ]
    conn.executemany(
        """
        INSERT INTO observable (
          id, domain_id, name, symbol, quantity_kind, dimensionless, unit, why, required, sort_order
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        observables,
    )

    # CODATA rows promoted onto the dial. Exact SI values are stored and not scored.
    link_codata(conn, "fine-structure constant", "alpha", 1, "experiment", "Dimensionless anchor. CODATA 2022.")
    link_codata(conn, "inverse fine-structure constant", "alpha_inv", 1, "experiment", "Same anchor as alpha, inverted.")
    link_codata(conn, "proton-electron mass ratio", "mp_me", 1, "experiment", "Dimensionless mass anchor. CODATA 2022.")
    link_codata(conn, "Planck constant", "h", 0, "definition", "Exact SI definition. Stored so the unit system is in the ledger. Not a dial bar.")
    link_codata(conn, "speed of light in vacuum", "c", 0, "definition", "Exact SI definition. Stored so the unit system is in the ledger. Not a dial bar.")
    link_codata(conn, "Newtonian constant of gravitation", "G", 1, "experiment", "CODATA 2022 measured G.")
    link_codata(conn, "electron mass", "m_e", 1, "experiment", "CODATA 2022.")
    link_codata(conn, "muon mass energy equivalent in MeV", "m_mu", 1, "experiment", "CODATA 2022.")
    link_codata(conn, "proton mass energy equivalent in MeV", "m_p", 1, "experiment", "CODATA 2022.")

    ckm = [
        ("Vud", "|Vud|", 0.97367, 0.00032, "0.97367 ± 0.00032"),
        ("Vus", "|Vus|", 0.22431, 0.00085, "0.22431 ± 0.00085"),
        ("Vub", "|Vub|", 0.00382, 0.00020, "(3.82 ± 0.20) × 10^-3"),
        ("Vcd", "|Vcd|", 0.221, 0.004, "0.221 ± 0.004"),
        ("Vcs", "|Vcs|", 0.975, 0.006, "0.975 ± 0.006"),
        ("Vcb", "|Vcb|", 0.0411, 0.0012, "0.0411 ± 0.0012"),
        ("Vtd", "|Vtd|", 0.0086, 0.0002, "0.0086 ± 0.0002"),
        ("Vts", "|Vts|", 0.0415, 0.0009, "0.0415 ± 0.0009"),
        ("Vtb", "|Vtb|", 1.010, 0.027, "1.010 ± 0.027"),
    ]
    for obs, quantity, value, unc, printed in ckm:
        add_measurement(
            conn,
            dict(
                observable_id=obs,
                source_id="pdg-ckm-2024",
                quantity=quantity,
                variant="pdg_2024_magnitude",
                value_text=printed,
                uncertainty_text=f"± {unc}",
                value_real=value,
                unc_plus=unc,
                unc_minus=unc,
                unit="1",
                exact=0,
                truncated=0,
                confidence="1sigma",
                bar_role="experiment",
                use_for_dial=1,
                table_ref="arXiv:2408.07407 Table 1, as PDG 2024",
                notes="Direct magnitude. Not the unitarity-constrained global fit, which has different centers.",
            ),
        )

    # RPP 2024 section 10, running MS-bar masses at 2 GeV. Printed asymmetric intervals.
    light_quarks = [
        ("m_u", "m_u(2 GeV)", 2.16, 0.49, 0.26, "2.16 +0.49 −0.26 MeV"),
        ("m_d", "m_d(2 GeV)", 4.67, 0.48, 0.17, "4.67 +0.48 −0.17 MeV"),
        ("m_s", "m_s(2 GeV)", 93.4, 8.6, 3.4, "93.4 +8.6 −3.4 MeV"),
    ]
    for obs, quantity, value, plus, minus, printed in light_quarks:
        add_measurement(
            conn,
            dict(
                observable_id=obs,
                source_id="pdg-2024",
                quantity=quantity,
                variant="msbar_2GeV",
                value_text=printed,
                uncertainty_text=f"+{plus} −{minus} MeV",
                value_real=value,
                unc_plus=plus,
                unc_minus=minus,
                unit="MeV",
                exact=0,
                truncated=0,
                confidence="as_published",
                bar_role="experiment",
                use_for_dial=1,
                table_ref="RPP 2024 section 10",
                notes="Running MS-bar mass at 2 GeV, as printed in the electroweak review. Not rescaled. The Monte Carlo table uses a much smaller symmetric error and is not the bar.",
            ),
        )

    mc_dial = [
        ("m_c", "c", "GeV", 1),
        ("m_b", "b", "GeV", 1),
        ("m_t", "t", "GeV", 1),
        ("m_H", "H", "GeV", 1),
        ("m_W", "W", "GeV", 1),
        ("m_Z", "Z", "GeV", 1),
        ("m_tau", "tau", "GeV", 1),
    ]
    for obs, name, unit, dial in mc_dial:
        mass, plus, minus = conn.execute(
            "SELECT mass_GeV, mass_unc_plus, mass_unc_minus FROM pdg_particle WHERE name = ?",
            (name,),
        ).fetchone()
        add_measurement(
            conn,
            dict(
                observable_id=obs,
                source_id="pdg-2024-mc",
                quantity=name,
                variant="pdg_mc_2024",
                value_text=f"{mass} ±{plus}/−{minus} GeV",
                uncertainty_text=f"+{plus} −{minus} GeV",
                value_real=mass,
                unc_plus=plus,
                unc_minus=minus,
                unit=unit,
                exact=0,
                truncated=0,
                confidence="pdg_mc",
                bar_role="pdg_monte_carlo",
                use_for_dial=dial,
                table_ref="mass_width_2024.txt",
                notes="Monte Carlo table generated from the 2024 Review. For W, Z, H, and the charged leptons this matches the usual PDG average. For charm, bottom, and top, confirm the summary-table scheme and error before treating the Monte Carlo error as final.",
            ),
        )

    # NuFIT 6.0, Table 1 of arXiv:2410.05380. The dial row for every angle,
    # phase, and splitting is with Super-Kamiokande, normal ordering.
    # Without-SK and inverted ordering stay on the ledger and are not dials.
    # NuFIT 6.1 was not loaded. θ13 in degrees was read and was not given an observable.
    nufit = [
        # observable, variant, dial, value, plus, minus, range_low, range_high, unit, printed
        ("sin2_12", "with_SK_NO", 1, 0.308, 0.012, 0.011, 0.275, 0.345, "1", "0.308 +0.012 −0.011"),
        ("sin2_12", "with_SK_IO", 0, 0.308, 0.012, 0.011, 0.275, 0.345, "1", "0.308 +0.012 −0.011"),
        ("sin2_12", "without_SK_NO", 0, 0.307, 0.012, 0.011, 0.275, 0.345, "1", "0.307 +0.012 −0.011"),
        ("sin2_12", "without_SK_IO", 0, 0.308, 0.012, 0.011, 0.275, 0.345, "1", "0.308 +0.012 −0.011"),
        ("sin2_23", "with_SK_NO", 1, 0.470, 0.017, 0.013, 0.435, 0.585, "1", "0.470 +0.017 −0.013"),
        ("sin2_23", "with_SK_IO", 0, 0.550, 0.012, 0.015, 0.440, 0.584, "1", "0.550 +0.012 −0.015"),
        ("sin2_23", "without_SK_NO", 0, 0.561, 0.012, 0.015, 0.430, 0.596, "1", "0.561 +0.012 −0.015"),
        ("sin2_23", "without_SK_IO", 0, 0.562, 0.012, 0.015, 0.437, 0.597, "1", "0.562 +0.012 −0.015"),
        ("sin2_13", "with_SK_NO", 1, 0.02215, 0.00056, 0.00058, 0.02030, 0.02388, "1", "0.02215 +0.00056 −0.00058"),
        ("sin2_13", "with_SK_IO", 0, 0.02231, 0.00056, 0.00056, 0.02060, 0.02409, "1", "0.02231 ± 0.00056"),
        ("sin2_13", "without_SK_NO", 0, 0.02195, 0.00054, 0.00058, 0.02023, 0.02376, "1", "0.02195 +0.00054 −0.00058"),
        ("sin2_13", "without_SK_IO", 0, 0.02224, 0.00056, 0.00057, 0.02053, 0.02397, "1", "0.02224 +0.00056 −0.00057"),
        ("delta_cp", "with_SK_NO", 1, 212.0, 26.0, 41.0, 124.0, 364.0, "deg", "212 +26 −41 deg"),
        ("delta_cp", "with_SK_IO", 0, 274.0, 22.0, 25.0, 201.0, 335.0, "deg", "274 +22 −25 deg"),
        ("delta_cp", "without_SK_NO", 0, 177.0, 19.0, 20.0, 96.0, 422.0, "deg", "177 +19 −20 deg"),
        ("delta_cp", "without_SK_IO", 0, 285.0, 25.0, 28.0, 201.0, 348.0, "deg", "285 +25 −28 deg"),
        ("dm2_21", "with_SK_NO", 1, 7.49e-5, 0.19e-5, 0.19e-5, 6.92e-5, 8.05e-5, "eV^2", "(7.49 ± 0.19) × 10^-5 eV^2"),
        ("dm2_21", "with_SK_IO", 0, 7.49e-5, 0.19e-5, 0.19e-5, 6.92e-5, 8.05e-5, "eV^2", "(7.49 ± 0.19) × 10^-5 eV^2"),
        ("dm2_21", "without_SK_NO", 0, 7.49e-5, 0.19e-5, 0.19e-5, 6.92e-5, 8.05e-5, "eV^2", "(7.49 ± 0.19) × 10^-5 eV^2"),
        ("dm2_21", "without_SK_IO", 0, 7.49e-5, 0.19e-5, 0.19e-5, 6.92e-5, 8.05e-5, "eV^2", "(7.49 ± 0.19) × 10^-5 eV^2"),
        ("dm2_3l", "with_SK_NO", 1, 2.513e-3, 0.021e-3, 0.019e-3, 2.451e-3, 2.578e-3, "eV^2", "+2.513 +0.021 −0.019 × 10^-3 eV^2"),
        ("dm2_3l", "with_SK_IO", 0, -2.484e-3, 0.020e-3, 0.020e-3, -2.547e-3, -2.421e-3, "eV^2", "−2.484 ± 0.020 × 10^-3 eV^2"),
        ("dm2_3l", "without_SK_NO", 0, 2.534e-3, 0.025e-3, 0.023e-3, 2.463e-3, 2.606e-3, "eV^2", "+2.534 +0.025 −0.023 × 10^-3 eV^2"),
        ("dm2_3l", "without_SK_IO", 0, -2.510e-3, 0.024e-3, 0.025e-3, -2.584e-3, -2.438e-3, "eV^2", "−2.510 +0.024 −0.025 × 10^-3 eV^2"),
    ]
    for obs, variant, dial, value, plus, minus, low, high, unit, printed in nufit:
        ordering = "normal ordering" if variant.endswith("NO") else "inverted ordering"
        sample = "with Super-Kamiokande atmospheric data" if variant.startswith("with") else "without Super-Kamiokande atmospheric data"
        best = ""
        if variant == "with_SK_NO":
            best = " Global best fit of this release (inverted ordering is Δχ² = 6.1)."
        elif variant == "without_SK_IO":
            best = " Best fit of the without-SK sample (normal ordering is Δχ² = 0.6)."
        add_measurement(
            conn,
            dict(
                observable_id=obs,
                source_id="nufit-6.0",
                quantity=obs,
                variant=variant,
                value_text=printed,
                uncertainty_text=f"+{plus} −{minus}",
                value_real=value,
                unc_plus=plus,
                unc_minus=minus,
                range_low=low,
                range_high=high,
                unit=unit,
                exact=0,
                truncated=0,
                confidence="1sigma",
                bar_role="experiment",
                use_for_dial=dial,
                table_ref="NuFIT 6.0 parameter table",
                notes=f"{ordering}, {sample}. 3σ range is stored in range_low and range_high.{best} Read from Table 1 of arXiv:2410.05380. NuFIT 6.1 was not loaded.",
            ),
        )

    planck = [
        ("omega_b", "Ω_b h²", 0.02237, 0.00015, "1", "0.02237 ± 0.00015", "TT,TE,EE+lowE+lensing, 68%."),
        ("omega_c", "Ω_c h²", 0.1200, 0.0012, "1", "0.1200 ± 0.0012", "TT,TE,EE+lowE+lensing, 68%."),
        ("theta_MC", "100θ_MC", 1.04092, 0.00031, "1", "1.04092 ± 0.00031", "TT,TE,EE+lowE+lensing, 68%."),
        ("tau_re", "τ", 0.0544, 0.0073, "1", "0.0544 ± 0.0073", "TT,TE,EE+lowE+lensing, 68%."),
        ("ln_As", "ln(10^10 A_s)", 3.044, 0.014, "1", "3.044 ± 0.014", "TT,TE,EE+lowE+lensing, 68%."),
        ("n_s", "n_s", 0.9649, 0.0042, "1", "0.9649 ± 0.0042", "TT,TE,EE+lowE+lensing, 68%."),
        ("Omega_m", "Ω_m", 0.3153, 0.0073, "1", "0.3153 ± 0.0073", "Derived under base ΛCDM. Not an independent measurement."),
        ("sigma8", "σ8", 0.8111, 0.0060, "1", "0.8111 ± 0.0060", "Derived under base ΛCDM."),
        ("Omega_L", "Ω_Λ", 0.6847, 0.0073, "1", "0.6847 ± 0.0073", "Derived under base ΛCDM. arXiv:1807.06209 eq. (7)."),
    ]
    for obs, quantity, value, unc, unit, printed, note in planck:
        add_measurement(
            conn,
            dict(
                observable_id=obs,
                source_id="planck-2018",
                quantity=quantity,
                variant="ttteee_lowE_lensing",
                value_text=printed,
                uncertainty_text=f"± {unc}",
                value_real=value,
                unc_plus=unc,
                unc_minus=unc,
                unit=unit,
                exact=0,
                truncated=0,
                confidence="68pct",
                bar_role="derived_under_lcdm",
                use_for_dial=1,
                table_ref="Planck 2018 VI / arXiv:1807.06211 Table 2",
                notes=note + " A theory that is not ΛCDM is scored against the maps and spectra, which are registered and not copied into this file.",
            ),
        )

    hubble = [
        (
            "planck_2018_lcdm",
            "planck-2018",
            67.36,
            0.54,
            "67.36 ± 0.54",
            "derived_under_lcdm",
            "Planck 2018 base ΛCDM, TT,TE,EE+lowE+lensing. This is an inference inside that model, not a local measurement.",
            "arXiv:1807.06209 eq. (6)",
        ),
        (
            "h0dn_2026_local",
            "h0dn-2026",
            73.50,
            0.81,
            "73.50 ± 0.81",
            "distance_ladder",
            "Local Distance Network baseline. Not averaged with the Planck inference.",
            "H0DN Collaboration, A&A 708, A166 (2026)",
        ),
        (
            "h0dn_quoted_early",
            "h0dn-2026",
            67.24,
            0.35,
            "67.24 ± 0.35",
            "derived_under_lcdm",
            "Early-universe plus ΛCDM comparison quoted in the same H0DN paper. Separate from the Planck 2018-only number.",
            "H0DN Collaboration, A&A 708, A166 (2026)",
        ),
        (
            "desi_dr2_bbn_bao",
            "h0dn-2026",
            68.51,
            0.58,
            "68.51 ± 0.58",
            "derived_under_lcdm",
            "Flat ΛCDM, DESI DR2 BBN+BAO, as quoted in the H0DN paper.",
            "H0DN Collaboration, A&A 708, A166 (2026)",
        ),
    ]
    for variant, source, value, unc, printed, role, note, ref in hubble:
        dial = 1 if variant in ("planck_2018_lcdm", "h0dn_2026_local") else 0
        add_measurement(
            conn,
            dict(
                observable_id="H0",
                source_id=source,
                quantity="H0",
                variant=variant,
                value_text=printed + " km s^-1 Mpc^-1",
                uncertainty_text=f"± {unc}",
                value_real=value,
                unc_plus=unc,
                unc_minus=unc,
                unit="km s^-1 Mpc^-1",
                exact=0,
                truncated=0,
                confidence="68pct",
                bar_role=role,
                use_for_dial=dial,
                table_ref=ref,
                notes=note,
            ),
        )

    add_measurement(
        conn,
        dict(
            observable_id="N_eff",
            source_id="planck-2018",
            quantity="N_eff",
            variant="planck_plus_bao",
            value_text="2.99 ± 0.17",
            uncertainty_text="± 0.17",
            value_real=2.99,
            unc_plus=0.17,
            unc_minus=0.17,
            unit="1",
            exact=0,
            truncated=0,
            confidence="68pct",
            bar_role="extension",
            use_for_dial=1,
            table_ref="Planck 2018 VI abstract",
            notes="One-parameter extension, Planck combined with BAO. The Standard Model expectation quoted in that paper is 3.046 and is not this measurement.",
        ),
    )
    add_measurement(
        conn,
        dict(
            observable_id="sum_mnu",
            source_id="planck-2018",
            quantity="sum m_nu",
            variant="planck_plus_bao",
            value_text="< 0.12 eV",
            uncertainty_text="95% upper limit",
            value_real=0.12,
            unit="eV",
            exact=0,
            truncated=0,
            limit_kind="upper",
            confidence="95pct",
            bar_role="extension",
            use_for_dial=1,
            table_ref="Planck 2018 VI abstract",
            notes="Upper limit under the stated data combination. A prediction above 0.12 eV is above_limit.",
        ),
    )
    add_measurement(
        conn,
        dict(
            observable_id="r_tensor",
            source_id="planck-2018",
            quantity="r_0.002",
            variant="planck_bao_bicep_keck",
            value_text="< 0.06",
            uncertainty_text="95% upper limit",
            value_real=0.06,
            unit="1",
            exact=0,
            truncated=0,
            limit_kind="upper",
            confidence="95pct",
            bar_role="extension",
            use_for_dial=1,
            table_ref="Planck 2018 VI abstract",
            notes="Upper limit, Planck combined with BAO, BICEP2, and Keck. This is the novel-signature slot the spec names for primordial gravitational waves.",
        ),
    )
    add_measurement(
        conn,
        dict(
            observable_id="T_cmb",
            source_id="fixsen-2009",
            quantity="T_CMB",
            variant="fixsen_2009",
            value_text="2.72548 ± 0.00057 K",
            uncertainty_text="± 0.00057 K",
            value_real=2.72548,
            unc_plus=0.00057,
            unc_minus=0.00057,
            unit="K",
            exact=0,
            truncated=0,
            confidence="1sigma",
            bar_role="experiment",
            use_for_dial=1,
            table_ref="Fixsen, ApJ 707, 916 (2009)",
            notes="Monopole temperature. The maps and polarization spectra are a separate archive.",
        ),
    )
    add_measurement(
        conn,
        dict(
            observable_id="a_mu",
            source_id="muon-g2-2025",
            quantity="a_mu",
            variant="world_average_2025",
            value_text="116592071.5(14.5) × 10^-11",
            uncertainty_text="14.5 × 10^-11",
            value_real=116592071.5e-11,
            unc_plus=14.5e-11,
            unc_minus=14.5e-11,
            unit="1",
            exact=0,
            truncated=0,
            confidence="1sigma",
            bar_role="experiment",
            use_for_dial=1,
            table_ref="WP25 summary table, E821+E989",
            notes="Experimental world average. This is the dial bar.",
        ),
    )
    add_measurement(
        conn,
        dict(
            observable_id="a_mu",
            source_id="muon-g2-2025",
            quantity="a_mu",
            variant="fnal_run1to6",
            value_text="1165920705(148) × 10^-12",
            uncertainty_text="148 × 10^-12",
            value_real=1165920705e-12,
            unc_plus=148e-12,
            unc_minus=148e-12,
            unit="1",
            exact=0,
            truncated=0,
            confidence="1sigma",
            bar_role="experiment",
            use_for_dial=0,
            table_ref="Phys. Rev. Lett. 135, 101802 (2025)",
            notes="Fermilab only. The world average is the dial bar.",
        ),
    )
    add_measurement(
        conn,
        dict(
            observable_id="a_mu",
            source_id="muon-g2-2025",
            quantity="a_mu",
            variant="standard_model_wp25",
            value_text="116592033(62) × 10^-11",
            uncertainty_text="62 × 10^-11",
            value_real=116592033e-11,
            unc_plus=62e-11,
            unc_minus=62e-11,
            unit="1",
            exact=0,
            truncated=0,
            confidence="1sigma",
            bar_role="standard_model",
            use_for_dial=0,
            table_ref="WP25 eq. for the total SM value",
            notes="Standard Model prediction using lattice QCD for the leading hadronic vacuum polarization. Experiment minus this prediction is 38(63) × 10^-11. Not a measurement, and not the dial bar.",
        ),
    )

    from experiments import seed_experiments
    seed_experiments(conn, add_measurement)
    from catalogs import seed_catalogs
    seed_catalogs(conn, add_measurement)

    datasets = [
        ("planck-maps", "early", "Planck Legacy maps and likelihoods", "lambda", "https://pla.esac.esa.int/", "CMB temperature and polarization maps, spectra, and the 2018 likelihoods.", "registered", None, "Scalar parameters are loaded. The maps are not copied into this file. An IRSA header preview exists for COM_CMB_IQU-smica_2048_R3.00_full. That FITS file was not downloaded."),
        ("desi-bao", "early", "DESI baryon acoustic oscillations", "desi-dr2", "https://arxiv.org/abs/2503.14738", "BAO distance measurements.", "partial", r"K:\FSOT-PublicData\open_science_large\desi", "Table IV baseline distances are loaded. The local cache is a spectroscopic file, not these rows. Correlation functions are not copied."),
        ("bbn", "early", "Primordial abundances", "pdg-2024", "https://pdg.lbl.gov/2024/reviews/rpp2024-rev-bbang-nucleosynthesis.pdf", "Hydrogen, helium, and lithium abundances.", "loaded", None, "PDG 2024 recommended Y_p, D/H, and 7Li/H are loaded. A single standard-BBN yield center is not quoted in that review."),
        ("pantheon-plus", "late", "Pantheon+ Type Ia supernovae", "pantheon", "https://github.com/PantheonPlusSH0ES/DataRelease", "Distance-redshift catalog.", "partial", str(VENDOR / "Pantheon+SH0ES.dat"), "1701 Pantheon+SH0ES distance-modulus rows are loaded. Pantheon+SH0ES_STAT+SYS.cov is stored beside them: N=1701, 2893401 entries, SHA-256 abf806d966485e64afdb359c87bffc0ecc00d05eff0a31ced66f247385df0fdc. w0 is not recomputed. The same supernova can appear in more than one survey."),
        ("sparc-curves", "late", "SPARC rotation curves", "sparc", "https://doi.org/10.3847/0004-6256/152/6/157", "Galaxy rotation curves and baryonic masses.", "loaded", str(VENDOR / "MassModels_Lelli2016c.mrt"), "175 galaxies and 3391 mass-model points from Lelli, McGaugh, and Schombert 2016. astroweb.cwru.edu refused the connection, so the public tables were read from a redistribution of those files. No halo is fit."),
        ("planck-lensing", "late", "Planck gravitational lensing", "planck-2018", "https://arxiv.org/abs/1807.06210", "Lensing reconstruction maps and the published amplitude.", "partial", None, "The minimum-variance amplitude A_φ = 1.011 ± 0.028 is loaded. The maps are not copied."),
        ("gwosc-events", "late", "GWOSC strain and ringdown events", "gwosc", "https://gwosc.org/", "Black-hole ringdown waveforms and the event catalog.", "partial", None, "GW150914 source parameters are loaded. Carullo et al. 2019 supply an agnostic frequency at 90% credibility, and that row is not a dial bar. The strain is not copied. No HDF5 or GWF series was fetched."),
        ("eotwash-isl", "precision", "Eöt-Wash inverse-square tests", "lee-2020", "https://doi.org/10.1103/PhysRevLett.124.101101", "Yukawa strength versus length scale at sub-millimeter distances.", "partial", None, "The 2020 headline is loaded: |α| < 1 at 38.6 μm, 95% CL. The exclusion contour is not copied. No (λ, |α|) table was digitized."),
        ("lunar-laser", "precision", "Lunar laser ranging normal points", "llr-2026", "https://arxiv.org/abs/2609.15303", "Earth-Moon range series and the equivalence-principle constraint.", "partial", None, "The 2026 EPM21, INPOP21, and DE430 mass-ratio results are loaded. Normal points are not copied. A page at kshana.dev was not used as an ILRS source."),
        ("clock-redshift", "precision", "Atomic-clock gravitational redshift", "takamoto-2020", "https://doi.org/10.1038/s41566-020-0619-8", "Tokyo Skytree and a millimetre-scale optical-clock gradient.", "partial", None, "Skytree α and the JILA millimetre gradient are loaded. Pound–Rebka and the rest of the clock series are not."),
        ("pdg-cross-sections", "particle", "PDG and CERN scattering cross sections", "pdg-2024", "https://pdg.lbl.gov/2024/listings/rpp2024-list-z-boson.pdf", "Particle scattering cross sections.", "partial", None, "The PDG Z hadronic pole cross section, 41.4802 ± 0.0325 nb, is the dial bar. The energy-dependent series and CERN Open Data are not loaded. A 2024 machine-readable series was not opened. The 2013 hadronic-xsections page was not ingested."),
        ("codata-file", "constants", "CODATA 2022 complete listing", "codata-2022", "https://physics.nist.gov/cuu/Constants/Table/allascii.txt", "Every recommended constant in the 2022 adjustment.", "loaded", str(CODATA_DST), "Imported into measurement."),
        ("pdg-mc-file", "particle", "PDG 2024 Monte Carlo masses and widths", "pdg-2024-mc", "https://pdg.lbl.gov/2024/mcdata/mass_width_2024.txt", "Mass, width, and PDG id for the Monte Carlo listing.", "loaded", str(PDG_PATH), "Imported into pdg_particle. Named particles used on the dial are also copied into measurement."),
    ]
    conn.executemany(
        """
        INSERT INTO dataset (
          id, domain_id, name, source_id, url, what_it_supplies, status, local_path, notes
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        datasets,
    )

    conn.executemany(
        "INSERT INTO checklist (id, section, item, status, detail) VALUES (?, ?, ?, ?, ?)",
        [
            ("anchors", "Dial", "Dimensionless anchors α, α⁻¹, m_p/m_e", "loaded", "CODATA 2022."),
            ("si", "Constants", "h and c", "loaded", "Exact SI definitions. Stored, not scored on a zero-width bar."),
            ("G", "Constants", "G", "loaded", "CODATA 2022."),
            ("masses", "Constants", "Electron, muon, proton, tau, quarks, W, Z, Higgs", "loaded", "Metrology masses from CODATA. Quarks, tau, W, Z, and Higgs from PDG. Light quarks use the printed MS-bar interval, not the Monte Carlo error."),
            ("g2", "Particle", "Muon magnetic anomaly", "loaded", "2025 world average is the bar. Fermilab-only and the Standard Model value are stored beside it."),
            ("ckm", "Particle", "CKM magnitudes", "loaded", "Nine direct PDG 2024 magnitudes. Not a unitarity refit."),
            ("pmns", "Particle", "PMNS angles and splittings", "partial", "NuFIT 6.0 with-SK normal ordering is the unique dial, including sin²θ13 = 0.02215 +0.00056/−0.00058 and δCP = 212 +26/−41 degrees. Without-SK rows are stored at use_for_dial = 0. θ13 in degrees was not given an observable. NuFIT 6.1 was not loaded."),
            ("cross", "Particle", "Scattering cross sections", "partial", "PDG Z hadronic pole cross section is the dial bar. The energy-dependent series is not loaded."),
            ("cmb-scalar", "Early", "Planck 2018 base parameters and T_CMB", "loaded", "Six base parameters, three derived densities, Fixsen temperature."),
            ("cmb-maps", "Early", "CMB maps and polarization", "registered", "Planck Legacy Archive. Not copied in."),
            ("bao", "Early", "Baryon acoustic oscillations", "partial", "DESI DR2 Table IV baseline distances are loaded. Spectra and correlation functions are not."),
            ("bbn", "Early", "Helium, deuterium, lithium", "loaded", "PDG 2024 recommended abundances. No separate standard-BBN yield center."),
            ("h0", "Late", "Hubble tension", "loaded", "Planck 2018 ΛCDM inference and the 2026 local ladder are both dial bars. Two further comparison values are stored and not dial bars."),
            ("snia", "Late", "Type Ia supernova catalog", "partial", "1701 Pantheon+SH0ES distance moduli are loaded. The STAT+SYS covariance file is stored and hashed. w0 is not recomputed."),
            ("rotation", "Late", "Galaxy rotation curves", "loaded", "SPARC: 175 galaxies and 3391 curve points. Points are not dial bars."),
            ("lensing", "Late", "Gravitational lensing maps", "partial", "Planck 2018 lensing amplitude is loaded. Maps are not copied."),
            ("ringdown", "Late", "Black-hole ringdown", "partial", "Carullo et al. 2019 report f = 234 +11/−12 Hz at 90% credibility. That row is not a dial bar. The strain is not loaded."),
            ("isl", "Precision", "Sub-millimeter inverse-square tests", "partial", "Lee et al. 2020 headline limit is loaded. The α(λ) contour is not."),
            ("llr", "Precision", "Lunar laser ranging", "partial", "2026 Earth-Moon mass-ratio results are loaded. Normal points are not."),
            ("clocks", "Precision", "Atomic-clock redshift", "partial", "Tokyo Skytree α and the JILA millimetre gradient are loaded."),
            ("novel", "Falsifiability", "Proton decay and primordial r", "loaded", "r_0.002 < 0.06 and the Super-Kamiokande p→e+π0 lifetime limit are loaded. Other channels are stored and are not the dial bar."),
        ],
    )


def expect(condition: bool, message: str) -> None:
    if not condition:
        raise SystemExit(message)


def sanity(conn: sqlite3.Connection, n_codata: int, n_pdg: int) -> None:
    expect(n_codata >= 300, f"CODATA import too small: {n_codata}")
    expect(n_pdg >= 150, f"PDG import too small: {n_pdg}")

    def one(sql: str, args: tuple = ()) -> sqlite3.Row:
        row = conn.execute(sql, args).fetchone()
        expect(row is not None, sql)
        return row

    c = one("SELECT value_real, exact FROM measurement WHERE quantity = 'speed of light in vacuum'")
    expect(c["exact"] == 1 and c["value_real"] == 299792458, "speed of light")
    alpha = one("SELECT value_real FROM measurement WHERE observable_id = 'alpha' AND use_for_dial = 1")
    expect(math.isclose(alpha["value_real"], 7.2973525643e-3, rel_tol=0, abs_tol=1e-16), "alpha")
    inv = one("SELECT value_real FROM measurement WHERE observable_id = 'alpha_inv' AND use_for_dial = 1")
    expect(math.isclose(inv["value_real"], 137.035999177, rel_tol=0, abs_tol=1e-9), "alpha inverse")
    g = one("SELECT value_real FROM measurement WHERE observable_id = 'G' AND use_for_dial = 1")
    expect(math.isclose(g["value_real"], 6.67430e-11, rel_tol=0, abs_tol=1e-16), "G")
    w = one("SELECT mass_GeV FROM pdg_particle WHERE name = 'W' AND charges = '+'")
    expect(math.isclose(w["mass_GeV"], 80.369, rel_tol=0, abs_tol=1e-9), "W mass")
    higgs = one("SELECT mass_GeV FROM pdg_particle WHERE name = 'H'")
    expect(math.isclose(higgs["mass_GeV"], 125.20, rel_tol=0, abs_tol=1e-9), "Higgs mass")
    neutrino = one("SELECT mass_GeV FROM pdg_particle WHERE name = 'nu(e)'")
    expect(neutrino["mass_GeV"] is None, "neutrino mass should be blank")
    h0 = conn.execute("SELECT COUNT(*) AS n FROM measurement WHERE observable_id = 'H0' AND use_for_dial = 1").fetchone()
    expect(h0["n"] == 2, "H0 should have two dial bars")
    missing = conn.execute("SELECT observable_id FROM v_missing ORDER BY observable_id").fetchall()
    allowed_missing: set[str] = set()
    yp = one("SELECT value_real FROM measurement WHERE observable_id = 'Y_p' AND use_for_dial = 1")
    expect(math.isclose(yp["value_real"], 0.245, rel_tol=0, abs_tol=1e-12), "helium abundance")
    dh = one("SELECT value_real FROM measurement WHERE observable_id = 'D_H' AND use_for_dial = 1")
    expect(math.isclose(dh["value_real"], 25.47e-6, rel_tol=0, abs_tol=1e-12), "deuterium abundance")
    proton = one("SELECT value_real, limit_kind FROM measurement WHERE observable_id = 'proton_decay' AND use_for_dial = 1")
    expect(proton["limit_kind"] == "lower" and proton["value_real"] == 2.4e34, "proton lifetime")
    bao_n = conn.execute("SELECT COUNT(*) AS n FROM measurement WHERE observable_id LIKE 'bao_%' AND use_for_dial = 1").fetchone()
    expect(bao_n["n"] == 13, "DESI DR2 baseline distances")
    found = {row["observable_id"] for row in missing}
    expect(found == allowed_missing, f"unexpected gaps: {sorted(found - allowed_missing)}; unexpected fills: {sorted(allowed_missing - found)}")
    xs = one("SELECT value_real, unc_plus, use_for_dial FROM measurement WHERE observable_id = 'cross_section' AND use_for_dial = 1")
    expect(math.isclose(xs["value_real"], 41.4802, rel_tol=0, abs_tol=1e-9), "hadronic pole cross section")
    expect(math.isclose(xs["unc_plus"], 0.0325, rel_tol=0, abs_tol=1e-9), "hadronic pole uncertainty")
    freq = one("SELECT value_real, unc_plus, unc_minus, use_for_dial, confidence FROM measurement WHERE observable_id = 'ringdown' AND variant = 'frequency'")
    expect(freq["use_for_dial"] == 0 and freq["confidence"] == "90pct", "ringdown frequency is not a dial bar")
    expect(freq["value_real"] == 234 and freq["unc_plus"] == 11 and freq["unc_minus"] == 12, "ringdown frequency")
    damp = one("SELECT value_real, unc_plus, unc_minus, use_for_dial FROM measurement WHERE observable_id = 'ringdown' AND variant = 'damping_time'")
    expect(damp["use_for_dial"] == 0 and damp["value_real"] == 4.0 and damp["unc_plus"] == 1.5 and damp["unc_minus"] == 1.0, "ringdown damping time")
    expect(conn.execute("SELECT COUNT(*) AS n FROM sparc_galaxy").fetchone()["n"] == 175, "SPARC galaxies")
    expect(conn.execute("SELECT COUNT(*) AS n FROM sparc_point").fetchone()["n"] == 3391, "SPARC points")
    expect(conn.execute("SELECT COUNT(*) AS n FROM sparc_baryon").fetchone()["n"] == 3391, "SPARC baryon rows")
    expect(conn.execute("SELECT COUNT(*) AS n FROM measurement WHERE observable_id = 'rotation'").fetchone()["n"] == 3391, "rotation measurements")
    expect(conn.execute("SELECT COUNT(*) AS n FROM measurement WHERE observable_id = 'rotation' AND use_for_dial = 1").fetchone()["n"] == 0, "rotation is not a dial")
    ngc = one("SELECT vflat FROM sparc_galaxy WHERE galaxy = 'NGC2403'")
    expect(math.isclose(ngc["vflat"], 131.2, rel_tol=0, abs_tol=1e-9), "NGC2403 Vflat")
    unset = conn.execute("SELECT COUNT(*) AS n FROM sparc_galaxy WHERE vflat = 0 AND vflat_err = 0").fetchone()["n"]
    expect(unset == 40, "SPARC galaxies with Vflat left at 0")
    expect(conn.execute("SELECT COUNT(*) AS n FROM pantheon_sn").fetchone()["n"] == 1701, "Pantheon rows")
    cov = one("SELECT n, n_entries, nbytes, sha256 FROM pantheon_cov WHERE id = 'stat+sys'")
    expect(cov["n"] == 1701 and cov["n_entries"] == 1701 * 1701, "Pantheon covariance shape")
    expect(cov["nbytes"] == 33284960, "Pantheon covariance size")
    expect(
        cov["sha256"] == "abf806d966485e64afdb359c87bffc0ecc00d05eff0a31ced66f247385df0fdc",
        "Pantheon covariance hash",
    )
    expect(conn.execute("SELECT COUNT(*) AS n FROM measurement WHERE observable_id = 'snia' AND use_for_dial = 1").fetchone()["n"] == 0, "supernovae are not a dial")
    sn = one("SELECT mu, is_calibrator FROM pantheon_sn WHERE cid = '2011fe' AND idsurvey = 51")
    expect(sn["is_calibrator"] == 1 and math.isclose(sn["mu"], 28.9987, rel_tol=0, abs_tol=1e-6), "SN 2011fe")
    _expect_lean_anchors(conn)
    blank_paper = conn.execute(
        """
        SELECT COUNT(*) AS n FROM paper
        WHERE trim(read_extent) = '' OR trim(read_locator) = ''
           OR trim(not_read) = '' OR trim(url_read) = ''
        """
    ).fetchone()["n"]
    expect(blank_paper == 0, "paper read log is incomplete")
    blank_claim = conn.execute(
        "SELECT COUNT(*) AS n FROM failure_paper WHERE trim(claim) = ''"
    ).fetchone()["n"]
    expect(blank_claim == 0, "failure claim is empty")
    blank_fail = conn.execute(
        """
        SELECT COUNT(*) AS n FROM failure
        WHERE trim(how) = '' OR trim(degree_text) = '' OR trim(would_pass_if) = ''
        """
    ).fetchone()["n"]
    expect(blank_fail == 0, "failure text is empty")
    lithium_as_data = conn.execute(
        "SELECT COUNT(*) AS n FROM measurement WHERE abs(value_real - 4.72e-10) < 1e-12"
    ).fetchone()["n"]
    expect(lithium_as_data == 0, "BBN theory lithium must not be a measurement")
    lithium_bar = one("SELECT value_real FROM measurement WHERE observable_id = 'Li7_H' AND use_for_dial = 1")
    expect(math.isclose(lithium_bar["value_real"], 1.6e-10, rel_tol=0, abs_tol=1e-14), "lithium dial bar")
    cutoff_as_data = conn.execute(
        "SELECT COUNT(*) AS n FROM measurement WHERE value_real > 1e100"
    ).fetchone()["n"]
    expect(cutoff_as_data == 0, "a cutoff vacuum density was stored as a measurement")
    h0_bars = one("SELECT degree_value, degree_unit FROM failure WHERE id = 'h0-dial-bars'")
    expect(h0_bars["degree_unit"] == "sigma", "dial-bar Hubble unit")
    expect(abs(h0_bars["degree_value"] - 6.31) < 0.02, f"dial-bar Hubble separation {h0_bars['degree_value']}")
    expect(abs(h0_bars["degree_value"] - 7.1) > 0.5, "dial-bar Hubble separation must stay off the quoted 7.1")
    h0_paper = one("SELECT degree_value, degree_unit FROM failure WHERE id = 'h0-paper-early'")
    expect(h0_paper["degree_value"] == 7.1 and h0_paper["degree_unit"] == "sigma_quoted", "quoted 7.1")
    lith = one("SELECT degree_value, degree_unit FROM failure WHERE id = 'lithium-review'")
    expect(lith["degree_value"] == 4.4 and lith["degree_unit"] == "sigma_quoted", "lithium 4.4")
    ckm = one("SELECT degree_value, degree_unit FROM failure WHERE id = 'ckm-uncorrelated'")
    expect(ckm["degree_unit"] == "sigma" and abs(ckm["degree_value"] + 2.24) < 0.05, f"ckm reading {ckm['degree_value']}")
    ckm_review = one("SELECT degree_value, degree_unit FROM failure WHERE id = 'ckm-pdg-2024'")
    expect(ckm_review["degree_value"] == 2.0 and ckm_review["degree_unit"] == "sigma_quoted", "CKM review 2 sigma")
    vacuum = one("SELECT degree_value, degree_unit, kind FROM failure WHERE id = 'vacuum-energy'")
    expect(vacuum["kind"] == "quoted_discrepancy" and vacuum["degree_value"] == 120 and vacuum["degree_unit"] == "orders_quoted", "vacuum cutoff")
    vacuum_mass = one("SELECT degree_value, degree_unit FROM failure WHERE id = 'vacuum-mass-scale'")
    expect(vacuum_mass["degree_value"] == 30 and vacuum_mass["degree_unit"] == "orders_quoted", "vacuum mass scale")
    for fid in ("gravity-loops", "gravity-singularity"):
        row = one("SELECT degree_value, kind FROM failure WHERE id = ?", (fid,))
        expect(row["degree_value"] is None and row["kind"] == "stated_miss", fid)
    renorm = one("SELECT degree_value, degree_unit, kind FROM failure WHERE id = 'vacuum-renormalized'")
    expect(
        renorm["kind"] == "quoted_discrepancy"
        and renorm["degree_unit"] == "GeV4_quoted"
        and renorm["degree_value"] == -2e8,
        "Martin equation (516)",
    )
    vac_ew = one("SELECT degree_value, degree_unit FROM failure WHERE id = 'vacuum-ew'")
    expect(vac_ew["degree_value"] == 55 and vac_ew["degree_unit"] == "orders_quoted", "Martin equation (58)")
    vac_qcd = one("SELECT degree_value, degree_unit FROM failure WHERE id = 'vacuum-qcd'")
    expect(vac_qcd["degree_value"] == 45 and vac_qcd["degree_unit"] == "orders_quoted", "Martin equation (59)")
    fields_li = one("SELECT degree_value, degree_unit, kind FROM failure WHERE id = 'fields-lithium'")
    expect(fields_li["kind"] == "ledger_reading" and fields_li["degree_unit"] == "sigma", "Fields lithium kind")
    expect(abs(fields_li["degree_value"] - 4.0) < 0.01, f"Fields lithium z {fields_li['degree_value']}")
    expect(abs(fields_li["degree_value"] - 4.4) > 0.2, "Fields lithium must stay off the review's 4.4")
    for fid, approx in (("fields-deuterium", 0.17), ("fields-helium", 0.64)):
        row = one("SELECT degree_value, degree_unit, kind FROM failure WHERE id = ?", (fid,))
        expect(row["kind"] == "not_a_failure" and row["degree_unit"] == "sigma", fid)
        expect(abs(row["degree_value"] - approx) < 0.03, f"{fid} {row['degree_value']}")
    quote_li = one("SELECT value_real, unc FROM theory_quote WHERE id = 'fields-li7'")
    expect(math.isclose(quote_li["value_real"], 4.72e-10, rel_tol=0, abs_tol=1e-14), "Fields lithium quote")
    expect(math.isclose(quote_li["unc"], 0.72e-10, rel_tol=0, abs_tol=1e-14), "Fields lithium uncertainty")
    sparc_fail = one("SELECT degree_value, degree_unit, kind FROM failure WHERE id = 'sparc-baryons'")
    expect(sparc_fail["kind"] == "ledger_reading" and sparc_fail["degree_unit"] == "fraction_ledger", "SPARC fraction")
    expect(abs(sparc_fail["degree_value"] - 1.0) < 1e-9, f"SPARC outer fraction {sparc_fail['degree_value']}")
    science_n = conn.execute(
        "SELECT COUNT(DISTINCT galaxy) AS n FROM sparc_baryon WHERE in_science = 1"
    ).fetchone()["n"]
    expect(science_n == 153, f"SPARC science sample {science_n}")
    expect(conn.execute("SELECT COUNT(*) AS n FROM failure WHERE kind = 'unread'").fetchone()["n"] == 0, "unread failure remains")
    for fid, approx in (
        ("neff-sm", -0.33),
        ("lensing-amplitude", 0.39),
        ("llr-earth-moon", 0.28),
        ("redshift-skytree", 0.15),
    ):
        row = one("SELECT degree_value, kind FROM failure WHERE id = ?", (fid,))
        expect(row["kind"] == "not_a_failure" and abs(row["degree_value"] - approx) < 0.03, f"{fid} {row['degree_value']}")
    muon_links = conn.execute(
        "SELECT COUNT(*) AS n FROM failure_paper WHERE failure_id = 'muon-g-2-now'"
    ).fetchone()["n"]
    expect(muon_links == 1, "muon white paper link")
    muon_claim = one("SELECT claim FROM failure_paper WHERE failure_id = 'muon-g-2-now'")
    expect("38(63)" in muon_claim["claim"] and "116592033(62)" in muon_claim["claim"], "muon abstract numbers")
    muon_row = one("SELECT degree_value, kind FROM failure WHERE id = 'muon-g-2-now'")
    expect(muon_row["kind"] == "not_a_failure" and muon_row["degree_value"] is None, "muon degree stays the solution's")
    tension = {
        row["observable_id"]
        for row in conn.execute("SELECT DISTINCT observable_id FROM v_tension")
    }
    expect(tension == {"H0"}, f"tension observables {sorted(tension)}")
    s13 = one(
        "SELECT variant, value_real, unc_plus, unc_minus FROM measurement "
        "WHERE observable_id = 'sin2_13' AND use_for_dial = 1"
    )
    expect(s13["variant"] == "with_SK_NO", "sin2_13 dial variant")
    expect(math.isclose(s13["value_real"], 0.02215, rel_tol=0, abs_tol=1e-12), "sin2_13 dial")
    expect(math.isclose(s13["unc_plus"], 0.00056, rel_tol=0, abs_tol=1e-12), "sin2_13 plus")
    expect(math.isclose(s13["unc_minus"], 0.00058, rel_tol=0, abs_tol=1e-12), "sin2_13 minus")
    dcp = one(
        "SELECT variant, value_real, unc_plus, unc_minus FROM measurement "
        "WHERE observable_id = 'delta_cp' AND use_for_dial = 1"
    )
    expect(dcp["variant"] == "with_SK_NO" and dcp["value_real"] == 212.0, "delta_cp dial")
    expect(dcp["unc_plus"] == 26.0 and dcp["unc_minus"] == 41.0, "delta_cp errors")
    held = one(
        "SELECT value_real, use_for_dial FROM measurement "
        "WHERE observable_id = 'sin2_13' AND variant = 'without_SK_NO'"
    )
    expect(held["use_for_dial"] == 0 and math.isclose(held["value_real"], 0.02195, rel_tol=0, abs_tol=1e-12), "without-SK sin2_13 kept")
    nufit61 = conn.execute(
        "SELECT COUNT(*) AS n FROM measurement WHERE abs(value_real - 0.02248) < 1e-8"
    ).fetchone()["n"]
    expect(nufit61 == 0, "NuFIT 6.1 sin2_13 was loaded")
    goroff = one("SELECT degree_value, degree_unit, kind FROM failure WHERE id = 'goroff-coefficient'")
    expect(
        goroff["kind"] == "quoted_discrepancy"
        and goroff["degree_unit"] == "coefficient_quoted"
        and abs(goroff["degree_value"] - 209 / 2880) < 1e-15,
        "Goroff coefficient",
    )
    for qid, value in (
        ("alvarez-r2", 1 / 60),
        ("alvarez-ricci", 7 / 10),
        ("gies-gs", 209 / 2880),
        ("alvarez-gs", 209 / 2880),
        ("thooft-r2", 1 / 120),
        ("thooft-ricci", 7 / 20),
        ("thooft-onshell-zero", 0.0),
        ("thooft-scalar", 203 / 80),
        ("goroff-thesis-610", 209 / 2880),
        ("vandeven-630", 209 / 2880),
    ):
        quote = one("SELECT value_real FROM theory_quote WHERE id = ?", (qid,))
        expect(abs(quote["value_real"] - value) < 1e-15, qid)
    vdv = one("SELECT locator FROM theory_quote WHERE id = 'vandeven-630'")
    expect(vdv["locator"] == "equation (6.30)", "van de Ven equation number")
    onshell = one("SELECT degree_value, degree_unit, kind FROM failure WHERE id = 'thooft-onshell'")
    expect(
        onshell["kind"] == "not_a_failure"
        and onshell["degree_unit"] == "coefficient_quoted"
        and onshell["degree_value"] == 0.0,
        "on-shell pure gravity",
    )
    scalar_ct = one("SELECT degree_value, degree_unit, kind FROM failure WHERE id = 'thooft-scalar'")
    expect(
        scalar_ct["kind"] == "quoted_discrepancy"
        and scalar_ct["degree_unit"] == "coefficient_quoted"
        and abs(scalar_ct["degree_value"] - 203 / 80) < 1e-15,
        "scalar counterterm",
    )
    journal = one("SELECT not_read FROM paper WHERE id = 'goroff-1986'")
    expect("journal article was not opened" in journal["not_read"], "1986 journal stays unread")
    proof = one("SELECT not_read FROM paper WHERE id = 'hawking-1970'")
    expect("proof was not opened" in proof["not_read"], "Hawking proof stays unread")
    pmns = one("SELECT detail FROM checklist WHERE id = 'pmns'")
    expect("without-SK normal-ordering row" not in pmns["detail"], "stale pmns checklist")
    expect("with-SK" in pmns["detail"], "pmns dial note")
    cited = one("SELECT value_real, unc FROM theory_quote WHERE id = 'cirigliano-delta'")
    expect(math.isclose(cited["value_real"], -1.48e-3, rel_tol=0, abs_tol=1e-12), "cited Delta_CKM")
    expect(math.isclose(cited["unc"], 0.53e-3, rel_tol=0, abs_tol=1e-12), "cited Delta_CKM uncertainty")
    cited_row = one("SELECT degree_value, degree_unit, kind FROM failure WHERE id = 'ckm-cited-delta'")
    expect(
        cited_row["kind"] == "quoted_discrepancy"
        and cited_row["degree_unit"] == "delta_CKM_quoted"
        and math.isclose(cited_row["degree_value"], -1.48e-3, rel_tol=0, abs_tol=1e-12),
        "cited Delta_CKM row",
    )
    abstract_ckm = one("SELECT degree_value FROM failure WHERE id = 'ckm-abstract'")
    expect(abstract_ckm["degree_value"] == 3.0, "abstract 3 sigma stays")
    lam = one("SELECT value_real FROM theory_quote WHERE id = 'cirigliano-lambda'")
    expect(math.isclose(lam["value_real"], 0.22497, rel_tol=0, abs_tol=1e-12), "Cirigliano lambda quote")
    lam_as_data = conn.execute(
        "SELECT COUNT(*) AS n FROM measurement WHERE abs(value_real - 0.22497) < 1e-8"
    ).fetchone()["n"]
    expect(lam_as_data == 0, "Cirigliano lambda must not be a measurement")
    higgs_thesis = conn.execute(
        "SELECT COUNT(*) AS n FROM measurement WHERE abs(value_real - 125.25) < 1e-6"
    ).fetchone()["n"]
    expect(higgs_thesis == 0, "thesis Higgs mass must not be a measurement")
    for qid, value in (("navarro-19", 19.0), ("navarro-26", 26.0), ("navarro-28", 28.0)):
        quote = one("SELECT value_real FROM theory_quote WHERE id = ?", (qid,))
        expect(quote["value_real"] == value, qid)
    count_row = one("SELECT degree_value, kind FROM failure WHERE id = 'sm-parameter-count'")
    expect(count_row["kind"] == "not_derived" and count_row["degree_value"] is None, "parameter count has no single degree")
    h0_n = conn.execute(
        "SELECT COUNT(*) AS n FROM measurement WHERE observable_id = 'H0' AND use_for_dial = 1"
    ).fetchone()["n"]
    expect(h0_n == 2, "H0 dial count")


def summarize(conn: sqlite3.Connection) -> None:
    print(f"database  {DB_PATH}")
    for label, sql in (
        ("CODATA constants", "SELECT COUNT(*) FROM measurement WHERE source_id = 'codata-2022'"),
        ("PDG particles", "SELECT COUNT(*) FROM pdg_particle"),
        ("dial bars", "SELECT COUNT(*) FROM measurement WHERE use_for_dial = 1"),
        ("open required observables", "SELECT COUNT(*) FROM v_missing"),
        ("SPARC galaxies", "SELECT COUNT(*) FROM sparc_galaxy"),
        ("SPARC curve points", "SELECT COUNT(*) FROM sparc_point"),
        ("SPARC baryon rows", "SELECT COUNT(*) FROM sparc_baryon"),
        ("theory quotes", "SELECT COUNT(*) FROM theory_quote"),
        ("Pantheon+ supernovae", "SELECT COUNT(*) FROM pantheon_sn"),
        ("Pantheon+ covariance files", "SELECT COUNT(*) FROM pantheon_cov"),
        ("dial targets", "SELECT COUNT(*) FROM dial_target"),
        ("hypotheses", "SELECT COUNT(*) FROM hypothesis"),
        ("predictions", "SELECT COUNT(*) FROM prediction"),
        ("registered archives", "SELECT COUNT(*) FROM dataset WHERE status = 'registered'"),
        ("incumbent solutions", "SELECT COUNT(*) FROM solution"),
        ("constant accounts", "SELECT COUNT(*) FROM constant_account"),
        ("particle accounts", "SELECT COUNT(*) FROM particle_account"),
        ("papers read", "SELECT COUNT(*) FROM paper"),
        ("failure rows", "SELECT COUNT(*) FROM failure"),
        ("math rules", "SELECT COUNT(*) FROM math_rule"),
        ("math checks", "SELECT COUNT(*) FROM math_check"),
    ):
        print(f"{label:28} {conn.execute(sql).fetchone()[0]}")
    print("checklist")
    for row in conn.execute("SELECT status, COUNT(*) AS n FROM checklist GROUP BY status ORDER BY status"):
        print(f"  {row['status']:12} {row['n']}")
    print("anchor score")
    for row in conn.execute(
        """
        SELECT observable_id, predicted, z, bar
        FROM v_score
        ORDER BY observable_id
        """
    ):
        print(f"  {row['observable_id']} {row['predicted']!r} z={row['z']!r} {row['bar']}")


def _expect_lean_anchors(conn: sqlite3.Connection) -> None:
    from lean_anchors import ENGINE_SHA256, leaves

    leaf = leaves()
    hyps = conn.execute("SELECT COUNT(*) AS n FROM hypothesis").fetchone()["n"]
    preds = conn.execute("SELECT COUNT(*) AS n FROM prediction").fetchone()["n"]
    from lean_more import EXPECTED_OUTSIDE, bundle

    packed = bundle(conn)
    expect(hyps == 2 + len(packed["hypotheses"]), "hypothesis count")
    expect(preds == 3 + len(packed["predictions"]), "prediction count")
    run = one(conn, "SELECT name, pin, notes FROM theory_run")
    expect(run["pin"] == ENGINE_SHA256, "engine pin")
    expect(run["name"] == "FSOT-2.1-Lean catalog leaves", "theory run name")
    if leaf["commit"]:
        expect(leaf["commit"] in (run["notes"] or ""), "theory run commit")
    qed = one(conn, "SELECT expression FROM hypothesis WHERE failure_id = 'qed-alpha'")
    nucleon = one(conn, "SELECT expression FROM hypothesis WHERE failure_id = 'qcd-nucleon'")
    expect(qed["expression"] == leaf["alpha_inv_expression"], "alpha hypothesis")
    expect(nucleon["expression"] == leaf["ratio_expression"], "ratio hypothesis")
    scored = {
        row["observable_id"]: row
        for row in conn.execute(
            """
            SELECT observable_id, predicted, measured, z, bar, expression
            FROM v_score
            """
        )
    }
    expect(
        set(scored) == {"alpha", "alpha_inv", "mp_me"} | {row["observable_id"] for row in packed["predictions"]},
        "scored observables",
    )
    expected_values = {
        "alpha": (0.007297352564920233, leaf["alpha_expression"], 0.5638482105461342),
        "alpha_inv": (137.03599916594285, leaf["alpha_inv_expression"], -0.5265311150045212),
        "mp_me": (1836.1526734050065, leaf["ratio_expression"], -0.6560512133546581),
    }
    for observable_id, (value, expression, z_value) in expected_values.items():
        row = scored[observable_id]
        expect(row["expression"] == expression, f"{observable_id} expression")
        expect(row["predicted"] != row["measured"], f"{observable_id} was pasted from the center")
        expect(math.isclose(row["predicted"], value, rel_tol=0, abs_tol=0), f"{observable_id} value")
        expect(math.isclose(row["predicted"], float(leaf[{"alpha": "alpha", "alpha_inv": "alpha_inv", "mp_me": "ratio"}[observable_id]]), rel_tol=0, abs_tol=0), f"{observable_id} replay")
        expect(math.isclose(row["z"], z_value, rel_tol=0, abs_tol=1e-9), f"{observable_id} z {row['z']}")
        expect(row["bar"] == "inside", f"{observable_id} bar {row['bar']}")
    for item in packed["predictions"]:
        row = scored[item["observable_id"]]
        expect(row["expression"] == item["expression"], f"{item['observable_id']} expression")
        expect(row["predicted"] != row["measured"], f"{item['observable_id']} was pasted from the center")
        expect(math.isclose(row["predicted"], item["value"], rel_tol=0, abs_tol=0), item["observable_id"])
        expect(math.isclose(row["z"], item["z"], rel_tol=0, abs_tol=1e-9), f"{item['observable_id']} z")
        expect(row["bar"] == "inside", item["observable_id"])
    for observable_id, _variant in EXPECTED_OUTSIDE:
        expect(observable_id not in scored, f"{observable_id} miss was stored")
    for failure_id in ("qed-alpha", "qcd-nucleon", "gravity-G", "electroweak-inputs", "flavor-angles", "lcdm-parameters", "sm-parameter-count"):
        row = one(conn, "SELECT kind, degree_value FROM failure WHERE id = ?", (failure_id,))
        expect(row["kind"] == "not_derived" and row["degree_value"] is None, failure_id)


def one(conn: sqlite3.Connection, sql: str, args: tuple = ()) -> sqlite3.Row:
    row = conn.execute(sql, args).fetchone()
    expect(row is not None, sql)
    return row


def seed_lean_anchors(conn: sqlite3.Connection) -> None:
    from lean_anchors import leaves

    leaf = leaves()
    notes = (
        "Desktop FSOT-2.1-Lean"
        + (f" commit {leaf['commit']}." if leaf["commit"] else ".")
        + " Catalog leaves in scripts/apply_codata_measured_leaves.py on vendor/fsot_compute.py."
        + " Scored the catalog anchors and the later leaves that land inside a dial bar."
        + " The hub's confirmed held-out count is 0."
        + " Six in the mass ratio is the whole number that catalog names in the ratio over pi^5."
        + " The ratio uses the leaf alpha."
        + " This run does not clear qed-alpha or qcd-nucleon."
    )
    conn.execute(
        """
        INSERT INTO theory_run (name, pin, notes)
        VALUES ('FSOT-2.1-Lean catalog leaves', ?, ?)
        """,
        (leaf["engine_sha256"], notes),
    )
    run_id = conn.execute("SELECT id FROM theory_run").fetchone()["id"]
    conn.execute(
        """
        INSERT INTO hypothesis (
          name, failure_id, assumption_dropped, assumption_used, expression, notes
        ) VALUES (?, 'qed-alpha', ?, ?, ?, ?)
        """,
        (
            "FSOT-2.1-Lean inverse-alpha leaf",
            "QED takes alpha from experiment and then predicts the series in alpha.",
            "alpha inverse is the catalog leaf on the pinned engine. The CODATA center is not an input.",
            leaf["alpha_inv_expression"],
            "The leaf is e^3*phi^4 minus psi_con minus (POOF*SUCTION)^2*(C_factor^2/P_base)."
            " The engine constant ALPHA = ln(pi)/(e*phi^13) is a different quantity."
            " seed_alpha_inv stays unscored. This row does not clear qed-alpha.",
        ),
    )
    alpha_hyp = conn.execute(
        "SELECT id FROM hypothesis WHERE failure_id = 'qed-alpha'"
    ).fetchone()["id"]
    conn.execute(
        """
        INSERT INTO hypothesis (
          name, failure_id, assumption_dropped, assumption_used, expression, notes
        ) VALUES (?, 'qcd-nucleon', ?, ?, ?, ?)
        """,
        (
            "FSOT-2.1-Lean proton-electron ratio",
            "The proton mass is left as unevaluated QCD binding, with no expression in the ledger.",
            "The proton-electron ratio is 6*pi^5 + ln2/e^3 + alpha^2*(1 + psi_con/e^3). alpha is the catalog leaf, not the measured alpha. Six is the whole number the catalog names in the ratio over pi^5.",
            leaf["ratio_expression"],
            "This is the catalog ratio, not a lattice proton mass. The proton mass in MeV is this ratio times the electron leaf. This row does not clear qcd-nucleon.",
        ),
    )
    ratio_hyp = conn.execute(
        "SELECT id FROM hypothesis WHERE failure_id = 'qcd-nucleon'"
    ).fetchone()["id"]

    def dial_id(observable_id: str) -> int:
        rows = conn.execute(
            """
            SELECT id, unc_plus, unc_minus FROM measurement
            WHERE observable_id = ? AND use_for_dial = 1
            """,
            (observable_id,),
        ).fetchall()
        if len(rows) != 1:
            raise SystemExit(f"{observable_id} dial count {len(rows)}")
        if rows[0]["unc_plus"] != rows[0]["unc_minus"]:
            raise SystemExit(f"{observable_id} dial bar is asymmetric")
        return rows[0]["id"]

    conn.executemany(
        """
        INSERT INTO prediction (
          run_id, hypothesis_id, observable_id, measurement_id, value_real, expression, notes
        ) VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        [
            (
                run_id,
                alpha_hyp,
                "alpha",
                dial_id("alpha"),
                leaf["alpha"],
                leaf["alpha_expression"],
                "Reciprocal of the catalog inverse-alpha leaf.",
            ),
            (
                run_id,
                alpha_hyp,
                "alpha_inv",
                dial_id("alpha_inv"),
                leaf["alpha_inv"],
                leaf["alpha_inv_expression"],
                "Same anchor as alpha, written as the inverse. Not a second derivation.",
            ),
            (
                run_id,
                ratio_hyp,
                "mp_me",
                dial_id("mp_me"),
                leaf["ratio"],
                leaf["ratio_expression"],
                "alpha in this expression is the catalog leaf from this run.",
            ),
        ],
    )
    _seed_more_leaves(conn, run_id, ratio_hyp)


def _seed_more_leaves(conn: sqlite3.Connection, run_id: int, ratio_hyp: int) -> None:
    from lean_more import bundle

    packed = bundle(conn)
    hyp_ids = {"ratio": ratio_hyp}
    for hyp in packed["hypotheses"]:
        conn.execute(
            """
            INSERT INTO hypothesis (
              name, failure_id, assumption_dropped, assumption_used, expression, notes
            ) VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                hyp["name"],
                hyp["failure_id"],
                hyp["assumption_dropped"],
                hyp["assumption_used"],
                hyp["expression"],
                hyp["notes"],
            ),
        )
        hyp_ids[hyp["key"]] = conn.execute(
            "SELECT id FROM hypothesis WHERE name = ?",
            (hyp["name"],),
        ).fetchone()["id"]
    rows = []
    for item in packed["predictions"]:
        measurement = conn.execute(
            """
            SELECT id FROM measurement
            WHERE observable_id = ? AND variant = ? AND use_for_dial = 1
            """,
            (item["observable_id"], item["variant"]),
        ).fetchone()
        if measurement is None:
            raise SystemExit(f"missing dial {item['observable_id']} {item['variant']}")
        rows.append(
            (
                run_id,
                hyp_ids[item["hypothesis_key"]],
                item["observable_id"],
                measurement["id"],
                item["value"],
                item["expression"],
                "Inside the dial bar on the pinned engine. One leaf per observable.",
            )
        )
    conn.executemany(
        """
        INSERT INTO prediction (
          run_id, hypothesis_id, observable_id, measurement_id, value_real, expression, notes
        ) VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        rows,
    )


def seed_dial_targets(conn: sqlite3.Connection) -> None:
    conn.executemany(
        """
        INSERT INTO dial_target (
          id, step_id, sort_order, kind, observable_id, variant, failure_id, limit_id, statement
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        [
            (
                "anchor-alpha",
                "anchors",
                1,
                "output",
                "alpha",
                "codata_2022",
                None,
                None,
                "First output. Dimensionless. Pasting the CODATA center into the expression is not a derivation.",
            ),
            (
                "anchor-mp-me",
                "anchors",
                2,
                "output",
                "mp_me",
                "codata_2022",
                None,
                None,
                "Second output. Dimensionless. The incumbent ledger does not derive this ratio.",
            ),
            (
                "anchor-alpha-inv",
                "anchors",
                3,
                "same",
                "alpha_inv",
                "codata_2022",
                None,
                None,
                "The same electromagnetic anchor written as the inverse. It is not a second derivation.",
            ),
            (
                "limit-h",
                "limits",
                1,
                "limit",
                None,
                None,
                None,
                "h-to-0",
                "h taken to 0 has to recover classical mechanics. No number is stored for this limit.",
            ),
            (
                "limit-slow",
                "limits",
                2,
                "limit",
                None,
                None,
                None,
                "slow",
                "Speed far below c has to recover Newtonian gravity and then general relativity. No number is stored for this limit.",
            ),
            (
                "limit-energy",
                "limits",
                3,
                "limit",
                None,
                None,
                None,
                "high-energy",
                "With gravity negligible, the expression has to recover the Standard Model. No number is stored for this limit.",
            ),
            (
                "limit-r",
                "limits",
                4,
                "limit",
                None,
                None,
                None,
                "r-to-0",
                "Radius toward 0 has to keep the density finite. The singularity row still has no degree.",
            ),
            (
                "limit-unitarity",
                "limits",
                5,
                "limit",
                None,
                None,
                None,
                "unitarity",
                "The probabilities of one event have to sum to 1. No number is stored for this limit.",
            ),
            (
                "face-h0-planck",
                "cross-domain",
                1,
                "face",
                "H0",
                "planck_2018_lcdm",
                "h0-dial-bars",
                None,
                "Score the same expression against this bar. Do not average it with the local bar.",
            ),
            (
                "face-h0-local",
                "cross-domain",
                2,
                "face",
                "H0",
                "h0dn_2026_local",
                "h0-dial-bars",
                None,
                "Score the same expression against this bar. Do not average it with the Planck bar.",
            ),
            (
                "face-lithium",
                "cross-domain",
                3,
                "face",
                "Li7_H",
                "pdg_2024_recommended",
                "fields-lithium",
                None,
                "The dial is (1.6 ± 0.3)×10^−10. The review's 4.4σ and the ledger residual stay on their own rows.",
            ),
            (
                "face-vud",
                "cross-domain",
                4,
                "face",
                "Vud",
                "pdg_2024_magnitude",
                "ckm-uncorrelated",
                None,
                "One of the three magnitudes in the uncorrelated first-row reading. Do not replace that reading with another sigma.",
            ),
            (
                "face-vus",
                "cross-domain",
                5,
                "face",
                "Vus",
                "pdg_2024_magnitude",
                "ckm-uncorrelated",
                None,
                "One of the three magnitudes in the uncorrelated first-row reading.",
            ),
            (
                "face-vub",
                "cross-domain",
                6,
                "face",
                "Vub",
                "pdg_2024_magnitude",
                "ckm-uncorrelated",
                None,
                "One of the three magnitudes in the uncorrelated first-row reading.",
            ),
            (
                "face-sparc",
                "cross-domain",
                7,
                "face",
                "rotation",
                None,
                "sparc-baryons",
                None,
                "The outermost shortfall fraction is 1. One galaxy number is not this test.",
            ),
            (
                "face-goroff",
                "cross-domain",
                8,
                "face",
                None,
                None,
                "goroff-coefficient",
                None,
                "The opened two-loop coefficient is 209/2880. It is not a sigma against a cross section.",
            ),
        ],
    )


def main() -> None:
    VENDOR.mkdir(exist_ok=True)
    if not CODATA_DST.exists():
        if not CODATA_SRC.exists():
            raise SystemExit(f"Missing CODATA file: {CODATA_SRC}")
        shutil.copyfile(CODATA_SRC, CODATA_DST)
    if not PDG_PATH.exists():
        raise SystemExit(f"Missing PDG file: {PDG_PATH}")
    if DB_PATH.exists():
        DB_PATH.unlink()
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        conn.executescript(SCHEMA.read_text(encoding="utf-8"))
        insert_sources(conn)
        n_codata = load_codata(conn)
        n_pdg = load_pdg(conn)
        seed(conn)
        from established import seed_established
        seed_established(conn)
        from failures import seed_failures
        seed_failures(conn)
        seed_dial_targets(conn)
        seed_lean_anchors(conn)
        from rules import verify
        verify(conn)
        sanity(conn, n_codata, n_pdg)
        conn.commit()
        summarize(conn)
    finally:
        conn.close()


if __name__ == "__main__":
    main()

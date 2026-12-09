"""Later FSOT-2.1-Lean leaves scored against the toe dial bars.

A prediction is returned only when |z| <= 1. When two leaves for one
observable are inside, the closer one is kept. A miss is returned as a
gap, not as a prediction. This module does not score galaxies, lithium,
or the SH0ES ladder.
"""

from __future__ import annotations

import math
import sqlite3
import sys
from pathlib import Path

from mpmath import exp, fabs, log, mpf, power, sin

from lean_anchors import HUB  # noqa: E402

# z from the 2026-12-08 survey of the pinned engine. A move past this
# tolerance means the leaf or the dial moved.
# Expected values re-pinned to PDG 2026, approved by Damian Dec 9, 2026.
# Each value below was recomputed by the unchanged pinned engine (AEB2AD) against the
# PDG 2026 dial rows and rounded to 4 decimals by script; see reports/engine_check.md.
# Dial variant names pdg_*_2024 are now pdg_*_2026. D_H moved from the inside list to the
# outside list because it is now 1.26 sigma from the PDG 2026 print.
# sin2_12, sin2_13, dm2_21, delta_cp and the outside dm2_3l value below were re-pinned to NuFIT 6.1,
# approved by Damian Dec 9, 2026 (values recomputed by the unchanged pinned engine against the NuFIT 6.1 dial
# rows, 4 decimals; sin2_23 outside is unchanged at 4.5262 because 6.1 prints the same 0.470 +0.017 -0.014).
# No leaf changed side: the inside and outside lists are unchanged. See reports/engine_check.md.
EXPECTED_Z = {
    "m_e": -0.5183,
    "m_p": -0.5505,
    "m_mu": -0.2587,
    "m_tau": 0.7960,
    "G": 0.0570,
    "m_W": 0.8440,
    "m_Z": -0.2648,
    "m_H": 0.8349,
    "m_t": -0.1477,
    "N_eff": 0.3243,
    "Y_p": -0.0730,
    "Omega_L": -0.2690,
    "Omega_m": 0.0040,
    "omega_c": 0.4882,
    "sigma8": -0.4530,
    "tau_re": -0.0005,
    "Vus": 0.9877,
    "Vcd": 0.2043,
    "Vub": -0.9250,
    "Vcs": 0.8846,
    "Vcb": 0.9184,
    "Vtd": 0.0068,
    "Vts": -0.3670,
    "Vtb": -0.1199,
    "sin2_12": -0.2781,
    "sin2_13": -0.8147,
    "dm2_21": -0.1233,
    "delta_cp": -0.4194,
    # Delta m^2_3l: the engine's atmospheric splitting (named dm2_31_abs in the engine) is read as Delta m^2_32,
    # so the leaf is Delta m^2_31 = Delta m^2_32 + the engine's own Delta m^2_21 (NuFIT 6.0 Table 1 caption:
    # "Delta m^2_3l = Delta m^2_31 > 0 for NO"). Approved by Damian Dec 9, 2026 (2:42 PM EST). Look-elsewhere
    # caveat: this reading was chosen after the data were seen. See docs/PREDICTION_MAPPING.md.
    "dm2_3l": 0.3955,
}
EXPECTED_OUTSIDE = {
    ("H0", "planck_2018_lcdm"): 2.0093,
    ("H0", "h0dn_2026_local"): -6.2407,
    ("Vud", "pdg_2026_magnitude"): 2.0444,
    ("sin2_23", "with_SK_NO"): 4.5262,
    ("D_H", "pdg_2026_recommended"): 1.2649,
}


def _engine():
    vendor = str(HUB / "vendor")
    if vendor not in sys.path:
        sys.path.insert(0, vendor)
    import fsot_compute as F
    from fsot_seed_flavor import (
        seed_A_wolfenstein,
        seed_ckm_magnitudes,
        seed_dm2,
        seed_h0_global,
        seed_higgs_GeV,
        seed_lambda_ckm,
        seed_m_t_GeV,
        seed_N_eff,
        seed_pmns_delta_rad,
        seed_pmns_sin2,
    )

    return (
        F,
        seed_A_wolfenstein,
        seed_ckm_magnitudes,
        seed_dm2,
        seed_h0_global,
        seed_higgs_GeV,
        seed_lambda_ckm,
        seed_m_t_GeV,
        seed_N_eff,
        seed_pmns_delta_rad,
        seed_pmns_sin2,
    )


def _z(pred: float, center: float, unc_plus: float, unc_minus: float) -> float:
    gap = pred - center
    unc = unc_plus if gap >= 0 else unc_minus
    return gap / unc


def _dials(conn: sqlite3.Connection) -> dict[tuple[str, str], sqlite3.Row]:
    found = {}
    for row in conn.execute(
        """
        SELECT observable_id, variant, value_real, unc_plus, unc_minus
        FROM measurement
        WHERE use_for_dial = 1 AND limit_kind IS NULL
        """
    ):
        found[(row["observable_id"], row["variant"])] = row
    return found


def bundle(conn: sqlite3.Connection) -> dict:
    """Return inside predictions, new hypotheses, and the misses."""
    (
        F,
        seed_A_wolfenstein,
        seed_ckm_magnitudes,
        seed_dm2,
        seed_h0_global,
        seed_higgs_GeV,
        seed_lambda_ckm,
        seed_m_t_GeV,
        seed_N_eff,
        seed_pmns_delta_rad,
        seed_pmns_sin2,
    ) = _engine()
    dials = _dials(conn)

    C = mpf("299792458")
    H = mpf("6.62607015e-34")
    E_SI = mpf("1.602176634e-19")
    NU = mpf("9192631770")
    alpha = 1 / (
        F.E**3 * F.PHI**4
        - F.PSI_CON
        - (F.POOF * F.SUCTION) ** 2 * F.C_FACTOR**2 / F.P_BASE
    )
    mass_e = H * NU / C**2 * exp(
        power(F.E, F.PI)
        + (F.C_FACTOR * F.K * log(2)) ** 2
        + F.G_CAT * F.P_NEW * F.PSI_CON
        - alpha**5 * F.PHI**2 / log(2) ** 2
    )
    proton_ratio = 6 * F.PI**5 + log(2) / F.E**3 + alpha**2 * (
        1 + F.PSI_CON / F.E**3
    )
    muon_ratio = (F.PI**3 - F.G_CAT**2) * F.PHI**4 - (
        F.E * (F.POOF * F.SUCTION) ** 2 * log(2) * F.P_NEW / F.P_BASE
    )
    tau_ratio = F.PI**7 * log(F.PI) + F.E**3
    grav = H / (2 * F.PI) * C / mass_e**2 * exp(
        -(F.E**2 * F.PHI**3 / log(2) ** 3 + F.PHI * F.OMEGA / (F.GAMMA**2 * log(2)))
    )
    w_leaf = power(F.THETA_S, -6) * power(F.C_FACTOR, -4) * F.GAMMA**2 + power(F.E, F.E)
    sin2 = F.POOF + F.K / 6
    z_leaf = (power(F.THETA_S, -6) * power(F.C_FACTOR, -4) * F.GAMMA**2) / math.sqrt(
        1 - float(sin2)
    )
    higgs = seed_higgs_GeV()
    lam = seed_lambda_ckm()
    aval = seed_A_wolfenstein()
    mags = seed_ckm_magnitudes()
    mags["V_cs"] = (1.0 - lam * lam - (aval * aval) * (lam**4)) ** 0.5
    pmns = seed_pmns_sin2()
    dm = seed_dm2()

    candidates = [
        ("m_e", "codata_2022", float(mass_e),
         "h*nu_Cs/c^2 * exp(e^pi + (C_factor*K*ln2)^2 + G_Catalan*P_new*psi_con - alpha^5*phi^2/ln2^2)",
         "leptons"),
        ("m_p", "codata_2022", float(mass_e * proton_ratio * C**2 / E_SI / mpf("1e6")),
         "m_e*(6*pi^5 + ln2/e^3 + alpha^2*(1 + psi_con/e^3)) in MeV",
         "ratio"),
        ("m_mu", "codata_2022", float(mass_e * muon_ratio * C**2 / E_SI / mpf("1e6")),
         "m_e*((pi^3 - G_Catalan^2)*phi^4 - e*(POOF*SUCTION)^2*ln2*P_new/P_base) in MeV",
         "leptons"),
        ("m_tau", "pdg_mc_2026", float(mass_e * tau_ratio * C**2 / E_SI / mpf("1e9")),
         "m_e*(pi^7*ln(pi) + e^3) in GeV",
         "leptons"),
        ("G", "codata_2022", float(grav),
         "hbar*c/m_e^2 * exp(-(e^2*phi^3/ln2^3 + phi*omega/(gamma^2*ln2)))",
         "G"),
        ("m_W", "pdg_mc_2026", float(w_leaf) / 1000.0,
         "theta_S^-6*C_factor^-4*gamma^2 + e^e",
         "W"),
        ("m_Z", "pdg_mc_2026", float(z_leaf) / 1000.0,
         "(theta_S^-6*C_factor^-4*gamma^2)/sqrt(1-(POOF+K/6))",
         "Z"),
        ("m_H", "pdg_mc_2026", float(higgs),
         "(theta_S+e^3)/C_factor^7/1000*(1+(POOF*SUCTION)^2)",
         "H"),
        ("m_t", "pdg_mc_2026", float(seed_m_t_GeV()),
         "m_H*pi*K/C_eff",
         "top"),
        ("N_eff", "planck_plus_bao", float(seed_N_eff()),
         "3+2*POOF*SUCTION",
         "lcdm"),
        ("Y_p", "pdg_2026_recommended", float(F.THETA_S * sin(1)),
         "theta_S*sin(1)",
         "lcdm"),
        ("Omega_L", "ttteee_lowE_lensing", float(F.S_QUANT / F.E + F.GAMMA**2),
         "S_quant/e + gamma^2",
         "lcdm"),
        ("Omega_m", "ttteee_lowE_lensing", float(F.C_EFF * F.C_FACTOR * log(F.PI)),
         "C_eff*C_factor*ln(pi)",
         "lcdm"),
        ("omega_c", "ttteee_lowE_lensing", float((1 - F.S_CHEM) * F.PHI * F.A_IN),
         "(1-S_chem)*phi*A_in",
         "lcdm"),
        ("sigma8", "ttteee_lowE_lensing", float(fabs(F.S_COSM) * F.S_QUANT + fabs(F.CHAOS)),
         "abs(S_cosm)*S_quant + abs(Chaos)",
         "lcdm"),
        ("tau_re", "ttteee_lowE_lensing", float(F.PHI * fabs(F.CHAOS) - log(F.PHI)),
         "phi*abs(Chaos) - ln(phi)",
         "lcdm"),
        ("Vus", "pdg_2026_magnitude", float(mags["V_us"]),
         "POOF*(1+eta_eff)",
         "flavor"),
        ("Vcd", "pdg_2026_magnitude", float(mags["V_cd"]),
         "POOF*(1+eta_eff)",
         "flavor"),
        ("Vub", "pdg_2026_magnitude", float(mags["V_ub"]),
         "A*lambda^3*sqrt(rho^2+eta^2)",
         "flavor"),
        ("Vcs", "pdg_2026_magnitude", float(mags["V_cs"]),
         "sqrt(1-lambda^2-A^2*lambda^4)",
         "flavor"),
        ("Vcb", "pdg_2026_magnitude", float(mags["V_cb"]),
         "A*lambda^2",
         "flavor"),
        ("Vtd", "pdg_2026_magnitude", float(mags["V_td"]),
         "A*lambda^3*sqrt((1-rho_bar)^2+eta_bar^2)",
         "flavor"),
        ("Vts", "pdg_2026_magnitude", float(mags["V_ts"]),
         "A*lambda^2*(1-lambda^2*(1/2-rho_bar))",
         "flavor"),
        ("Vtb", "pdg_2026_magnitude", float(mags["V_tb"]),
         "1-A^2*lambda^4/2",
         "flavor"),
        ("sin2_12", "with_SK_NO", float(pmns["sin2_theta_12"]),
         "2*POOF",
         "flavor"),
        ("sin2_13", "with_SK_NO", float(pmns["sin2_theta_13"]),
         "2*eta_eff*POOF^2",
         "flavor"),
        ("dm2_21", "with_SK_NO", float(dm["dm2_21"]),
         "(POOF*G_Catalan*P_new)^3",
         "flavor"),
        ("dm2_3l", "with_SK_NO", float(dm["dm2_31_abs"]) + float(dm["dm2_21"]),
         "(G_Catalan*SUCTION)^3*(1+(POOF*SUCTION)^2) + (POOF*G_Catalan*P_new)^3",
         "flavor"),
        ("delta_cp", "with_SK_NO", float(math.degrees(seed_pmns_delta_rad())),
         "degrees(2*e*psi_con)",
         "flavor"),
    ]
    outside_specs = [
        ("H0", "planck_2018_lcdm", float(seed_h0_global()), "100*(1+S_cosm*A_bleed/A_in)"),
        ("H0", "h0dn_2026_local", float(seed_h0_global()), "100*(1+S_cosm*A_bleed/A_in)"),
        ("Vud", "pdg_2026_magnitude", float(mags["V_ud"]), "sqrt(1-lambda^2)"),
        ("sin2_23", "with_SK_NO", float(pmns["sin2_theta_23"]), "psi_con*e/pi"),
        ("D_H", "pdg_2026_recommended", float(1 / (F.PI**4 * F.E**6)), "1/(pi^4*e^6)"),
    ]

    def score(observable, variant, value):
        row = dials[(observable, variant)]
        z_value = _z(value, row["value_real"], row["unc_plus"], row["unc_minus"])
        return z_value

    predictions = []
    for observable, variant, value, expression, key in candidates:
        z_value = score(observable, variant, value)
        if observable not in EXPECTED_Z or abs(z_value - EXPECTED_Z[observable]) > 5e-4:
            raise SystemExit(f"{observable} z moved: {z_value}")
        if abs(z_value) > 1:
            raise SystemExit(f"{observable} left the bar: {z_value}")
        predictions.append(
            {
                "observable_id": observable,
                "variant": variant,
                "value": value,
                "expression": expression,
                "hypothesis_key": key,
                "z": z_value,
            }
        )

    gaps = []
    for observable, variant, value, expression in outside_specs:
        z_value = score(observable, variant, value)
        expected = EXPECTED_OUTSIDE[(observable, variant)]
        if abs(z_value - expected) > 5e-4 or abs(z_value) <= 1:
            raise SystemExit(f"{observable} {variant} outside-z moved: {z_value}")
        gaps.append(
            {
                "observable_id": observable,
                "variant": variant,
                "value": value,
                "expression": expression,
                "z": z_value,
            }
        )

    h0 = {row["variant"]: row for row in gaps if row["observable_id"] == "H0"}
    miss_z = {row["observable_id"]: row["z"] for row in gaps if row["observable_id"] != "H0"}
    hypotheses = [
        {
            "key": "G",
            "name": "FSOT-2.1-Lean Newtonian G",
            "failure_id": "gravity-G",
            "assumption_dropped": "General relativity takes G from experiment.",
            "assumption_used": "G is hbar*c over the leaf electron mass squared, times an exponent of the pinned seeds.",
            "expression": "hbar*c/m_e^2 * exp(-(e^2*phi^3/ln2^3 + phi*omega/(gamma^2*ln2)))",
            "notes": "The electron mass in this expression is the lepton leaf. h, c, and the caesium frequency are the SI unit choices. This row does not clear gravity-G.",
        },
        {
            "key": "leptons",
            "name": "FSOT-2.1-Lean lepton masses",
            "failure_id": "electroweak-inputs",
            "assumption_dropped": "The charged-lepton masses are measured Yukawa inputs.",
            "assumption_used": "The electron mass is the SI clock times a seed exponent. The muon and tau masses are seed ratios times that electron mass.",
            "expression": "h*nu_Cs/c^2 * exp(e^pi + (C_factor*K*ln2)^2 + G_Catalan*P_new*psi_con - alpha^5*phi^2/ln2^2)",
            "notes": "alpha in the exponent is the catalog leaf. This row does not clear electroweak-inputs.",
        },
        {
            "key": "W",
            "name": "FSOT-2.1-Lean W mass",
            "failure_id": "electroweak-inputs",
            "assumption_dropped": "The W mass is a measured lineshape input.",
            "assumption_used": "m_W is theta_S^-6 * C_factor^-4 * gamma^2 + e^e, with gamma Euler's constant.",
            "expression": "theta_S^-6*C_factor^-4*gamma^2 + e^e",
            "notes": "A second branch, m_H*3*P_new*(1-C_factor), also lands inside the same bar and is farther from the center. The closer leaf is the one stored.",
        },
        {
            "key": "Z",
            "name": "FSOT-2.1-Lean Z mass",
            "failure_id": "electroweak-inputs",
            "assumption_dropped": "The Z mass is a measured lineshape input.",
            "assumption_used": "m_Z is the W base without e^e, divided by the cosine of the on-shell angle POOF+K/6.",
            "expression": "(theta_S^-6*C_factor^-4*gamma^2)/sqrt(1-(POOF+K/6))",
            "notes": "The other branch, the Higgs-path W divided by that cosine, falls outside this bar. It is not stored.",
        },
        {
            "key": "H",
            "name": "FSOT-2.1-Lean Higgs mass",
            "failure_id": "electroweak-inputs",
            "assumption_dropped": "The Higgs mass is a measured input.",
            "assumption_used": "m_H is (theta_S+e^3)/C_factor^7/1000 times (1+(POOF*SUCTION)^2).",
            "expression": "(theta_S+e^3)/C_factor^7/1000*(1+(POOF*SUCTION)^2)",
            "notes": "The same base without the valve factor also lands inside the bar and is farther from the center. The closer leaf is the one stored.",
        },
        {
            "key": "top",
            "name": "FSOT-2.1-Lean top mass",
            "failure_id": "electroweak-inputs",
            "assumption_dropped": "The top Yukawa is a measured input.",
            "assumption_used": "m_t is the Higgs leaf times pi*K/C_eff.",
            "expression": "m_H*pi*K/C_eff",
            "notes": "m_H in this product is the stored Higgs leaf. This row does not clear electroweak-inputs.",
        },
        {
            "key": "flavor",
            "name": "FSOT-2.1-Lean flavor magnitudes",
            "failure_id": "flavor-angles",
            "assumption_dropped": "The mixing magnitudes and the neutrino splittings are fit.",
            "assumption_used": "lambda=POOF*(1+eta_eff), A=e/(pi*A_bleed), rho_bar=gamma*e/pi^2, eta_bar=G_Catalan^2*K. The magnitudes are the Wolfenstein expansion of those four. The neutrino pieces are 2*POOF, 2*eta_eff*POOF^2, (POOF*G_Catalan*P_new)^3, degrees(2*e*psi_con), and Delta m^2_31 = (G_Catalan*SUCTION)^3*(1+(POOF*SUCTION)^2) + (POOF*G_Catalan*P_new)^3, the first term read as Delta m^2_32 (approved by Damian Dec 9, 2026; the reading was chosen after the data were seen).",
            "expression": "lambda=POOF*(1+eta_eff); A=e/(pi*A_bleed); rho_bar=gamma*e/pi^2; eta_bar=G_Catalan^2*K",
            "notes": (
                "Stored only where |z|<=1 on the ledger dial. "
                f"|Vud|=sqrt(1-lambda^2) is z={miss_z['Vud']:+.4f} on the direct magnitude. "
                f"sin^2 theta_23=psi_con*e/pi is z={miss_z['sin2_23']:+.4f}, the other octant. "
                "Those two are not predictions. Delta m^2_3l is stored as Delta m^2_32 + Delta m^2_21 (approved by "
                "Damian Dec 9, 2026, chosen after the data were seen). This row does not clear flavor-angles."
            ),
        },
        {
            "key": "lcdm",
            "name": "FSOT-2.1-Lean cosmological seeds",
            "failure_id": "lcdm-parameters",
            "assumption_dropped": "The cosmological parameters and the light-element yields are fit or taken from a nuclear network.",
            "assumption_used": "Each stored number is a closed form on the pinned seeds. N_eff=3+2*POOF*SUCTION. Y_p=theta_S*sin(1). D/H=1/(pi^4*e^6). The density and growth rows are the engine wave-2 forms.",
            "expression": "N_eff=3+2*POOF*SUCTION; Y_p=theta_S*sin(1); D_H=1/(pi^4*e^6); Omega_L=S_quant/e+gamma^2; Omega_m=C_eff*C_factor*ln(pi); omega_c=(1-S_chem)*phi*A_in; sigma8=abs(S_cosm)*S_quant+abs(Chaos); tau_re=phi*abs(Chaos)-ln(phi)",
            "notes": "The engine lists the Planck centers beside the density and growth rows. The hub's confirmed held-out count is still 0. A second N_eff form, P_new*e*pi+ln(phi), also lands inside and is slightly farther from the center. No lithium leaf is stored. This row does not clear lcdm-parameters.",
        },
        {
            "key": "h0",
            "name": "FSOT-2.1-Lean Hubble seed",
            "failure_id": "h0-dial-bars",
            "assumption_dropped": "H0 is taken from one of the two dial bars.",
            "assumption_used": "The seed is 100*(1+S_cosm*A_bleed/A_in). It is not a mixture of the distance ladder.",
            "expression": "100*(1+S_cosm*A_bleed/A_in)",
            "notes": (
                f"The seed is {h0['planck_2018_lcdm']['value']:.6f}. "
                f"Against Planck 2018 it is z={h0['planck_2018_lcdm']['z']:+.4f}. "
                f"Against the local ladder it is z={h0['h0dn_2026_local']['z']:+.4f}. "
                "Both are outside, so no H0 prediction is stored. The two bars are not averaged."
            ),
        },
    ]
    return {"predictions": predictions, "hypotheses": hypotheses, "gaps": gaps}

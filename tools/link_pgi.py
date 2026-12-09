"""Write data/links/pgi_ledger.jsonl: which PGI records and ledger measurements are the same observable.

A link is a cross-reference, not data. It never changes a value. Each link says
why its members belong together (basis). Re-run after either side changes.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from toedata import store  # noqa: E402

_ABBREV = (("magnetic moment", "mag. mom."), ("magnetic ", "mag. "), ("gyromagnetic", "gyromag."), ("electron-proton", "electron-proton"))

# key, ledger measurement ids, PGI record ids (without the "pgi." prefix), basis
CURATED = [
    ("h0", [408, 409, 410, 411, 438], ["planck2018.h0", "sh0es2022.h0"], "Hubble constant; different sources and data combinations stay side by side"),
    ("tau_n", [423], ["pdg2026.neutron_lifetime", "ucntau2021.neutron_lifetime", "ucntau2025.neutron_lifetime"], "free neutron lifetime; different sources and editions"),
    ("t_cmb", [415], ["fixsen2009.t_cmb"], "same source (Fixsen 2009)"),
    ("a_mu.experiment", [416, 417], ["fnal2025.a_mu_world_average", "fnal2025.a_mu", "pdg2026.a_mu", "codata2022.a_mu"], "muon anomaly, experimental values; Standard Model value is a separate key"),
    ("a_mu.standard_model", [418], [], "muon anomaly, Standard Model value (not an experimental bar)"),
    ("bbn.y_p", [420], ["pdg2026.bbn.y_p"], "primordial helium-4 mass fraction, PDG BBN review (2024 vs 2026 editions)"),
    ("bbn.d_h", [419], ["pdg2026.bbn.d_h"], "primordial D/H, PDG BBN review (2024 vs 2026 editions)"),
    ("bbn.li_h", [422], ["pdg2026.bbn.li_h"], "primordial 7Li/H, PDG BBN review (2024 vs 2026 editions)"),
    ("ckm.v_ud", [356], ["pdg2026.ckm_direct.v_ud_superallowed", "pdg2026.ckm.v_ud"], "|V_ud|: direct (superallowed) and global-fit values stay separate"),
    ("ckm.v_us", [357], ["pdg2026.ckm_direct.v_us_average", "pdg2026.ckm.v_us"], "|V_us|: direct average and global-fit values"),
    ("ckm.v_ub", [358], ["pdg2026.ckm_direct.v_ub_average", "pdg2026.ckm.v_ub"], "|V_ub|"),
    ("ckm.v_cd", [359], ["pdg2026.ckm.v_cd"], "|V_cd|"),
    ("ckm.v_cs", [360], ["pdg2026.ckm.v_cs"], "|V_cs|"),
    ("ckm.v_cb", [361], ["pdg2026.ckm_direct.v_cb_average", "pdg2026.ckm.v_cb"], "|V_cb|"),
    ("ckm.v_td", [362], ["pdg2026.ckm.v_td"], "|V_td|"),
    ("ckm.v_ts", [363], ["pdg2026.ckm.v_ts"], "|V_ts|"),
    ("ckm.v_tb", [364], ["pdg2026.ckm.v_tb"], "|V_tb|"),
    ("m_u", [365], ["pdg2026.m_u"], "u quark mass (PDG 2024 MS-bar interval vs PDG 2026)"),
    ("m_d", [366], ["pdg2026.m_d"], "d quark mass"),
    ("m_s", [367], ["pdg2026.m_s"], "s quark mass"),
    ("m_c", [368], ["pdg2026.m_c"], "c quark mass (PDG 2024 Monte Carlo table vs PDG 2026)"),
    ("m_b", [369], ["pdg2026.m_b"], "b quark mass"),
    ("m_t", [370], ["pdg2026.m_t"], "top quark mass"),
    ("m_h", [371], ["pdg2026.m_h"], "Higgs boson mass"),
    ("m_w", [372], ["pdg2026.m_w"], "W boson mass"),
    ("m_z", [373], ["pdg2026.m_z"], "Z boson mass"),
    ("m_tau", [374], ["pdg2026.m_tau"], "tau lepton mass"),
    ("sigma0_had", [5550], ["pdg2026.sigma_had0"], "Z hadronic pole cross section"),
    ("nufit.sin2_12", [375, 376, 377, 378], ["nufit60.ic24.no.sin2_theta12", "nufit60.ic24.io.sin2_theta12", "pdg2026.nu.sin2_theta12"], "NuFIT 6.0 (with/without SK, NO/IO) and PDG 2026"),
    ("nufit.sin2_23", [379, 380, 381, 382], ["nufit60.ic24.no.sin2_theta23", "nufit60.ic24.io.sin2_theta23", "nufit60.ic19.no.sin2_theta23", "pdg2026.nu.sin2_theta23_no", "pdg2026.nu.sin2_theta23_io"], "atmospheric mixing"),
    ("nufit.sin2_13", [383, 384, 385, 386], ["nufit60.ic24.no.sin2_theta13", "nufit60.ic24.io.sin2_theta13", "pdg2026.nu.sin2_theta13"], "reactor mixing"),
    ("nufit.delta_cp", [387, 388, 389, 390], ["nufit60.ic24.no.delta_cp", "nufit60.ic24.io.delta_cp", "nufit60.ic19.no.delta_cp"], "CP phase"),
    ("nufit.dm2_21", [391, 392, 393, 394], ["nufit60.ic24.no.dm2_21", "nufit60.ic24.io.dm2_21", "pdg2026.nu.dm2_21"], "solar splitting"),
    ("nufit.dm2_3l", [395, 396, 397, 398], ["nufit60.ic24.no.dm2_3l", "nufit60.ic24.io.dm2_3l", "pdg2026.nu.dm2_32_no", "pdg2026.nu.dm2_32_io"], "atmospheric splitting (NuFIT dm2_3l vs PDG dm2_32 are different definitions)"),
    ("gw150914.m1", [452], ["gw150914.m1_source"], "GW150914 primary mass (PRL 2016 vs GWTC-1)"),
    ("gw150914.m2", [453], ["gw150914.m2_source"], "GW150914 secondary mass"),
    ("gw150914.m_final", [454], ["gw150914.final_mass_source"], "GW150914 final mass"),
    ("gw150914.spin_final", [455], ["gw150914.final_spin"], "GW150914 final spin"),
    ("gw150914.d_l", [456], ["gw150914.luminosity_distance"], "GW150914 luminosity distance"),
    ("gw150914.z", [457], ["gw150914.redshift"], "GW150914 redshift"),
    ("skytree.alpha", [434], ["takamoto2020.redshift_alpha"], "same source (Takamoto 2020)"),
    ("bothwell.gradient", [435], ["bothwell2022.aam_weighted_mean"], "same source (Bothwell 2022)"),
    ("proton.e_pi0", [424], ["bound.superk2020.proton_e_pi0"], "same Super-K 2020 limit"),
]
PLANCK = {399: "omega_b_h2", 400: "omega_c_h2", 401: "theta_mc", 402: "tau", 403: "ln_as", 404: "n_s", 405: "omega_m",
          406: "sigma_8", 407: "omega_lambda", 412: "n_eff"}
DESI = {439: "bgs.dv_rd", 440: "lrg1.dm_rd", 441: "lrg1.dh_rd", 442: "lrg2.dm_rd", 443: "lrg2.dh_rd", 444: "lrg3_elg1.dm_rd",
        445: "lrg3_elg1.dh_rd", 446: "elg2.dm_rd", 447: "elg2.dh_rd", 448: "qso.dm_rd", 449: "qso.dh_rd", 450: "lya.dm_rd", 451: "lya.dh_rd"}


def _norm(name: str) -> str:
    n = name.lower()
    for a, b in _ABBREV:
        n = n.replace(a, b)
    return " ".join(n.split())


def main() -> None:
    pgi = {r["id"]: r for r in store.read_jsonl(store.RECORDS / "procedural-generated-intelligence" / "measured.jsonl")}
    ledger = {m["id"]: m for m in store.ledger_rows("measurement")}
    links = []
    codata = {_norm(m["quantity"]): m["id"] for m in ledger.values() if m["source_id"] == "codata-2022"}
    unmatched = []
    for rid, r in sorted(pgi.items()):
        if "CODATA recommended values" in (r["source"] or "") and (r["edition"] or "").startswith("CODATA 2022"):
            mid = codata.get(_norm(r["name"]))
            if mid is None:
                unmatched.append(rid)
                continue
            links.append({"key": "codata2022." + _norm(r["name"]).replace(" ", "_"), "measurements": [mid], "records": [rid],
                          "basis": "same quantity name in the CODATA 2022 listing (NIST abbreviations expanded)"})
    for mid, slug in PLANCK.items():
        links.append({"key": "planck2018." + slug, "measurements": [mid], "records": ["pgi.planck2018." + slug],
                      "basis": "same Planck 2018 VI Table 2 entry"})
    for mid, slug in DESI.items():
        links.append({"key": "desi_dr2." + slug, "measurements": [mid], "records": ["pgi.desi_dr2.bao." + slug],
                      "basis": "same DESI DR2 Table IV entry"})
    for key, mids, rids, basis in CURATED:
        links.append({"key": key, "measurements": mids, "records": ["pgi." + r for r in rids], "basis": basis})
    for link in links:
        for mid in link["measurements"]:
            assert mid in ledger, mid
        for rid in link["records"]:
            assert rid in pgi, rid
    links.sort(key=lambda l: l["key"])
    store.write_jsonl(store.DATA / "links" / "pgi_ledger.jsonl", links)
    print(len(links), "links;", len(unmatched), "PGI CODATA records with no ledger row of the same name:", unmatched)


if __name__ == "__main__":
    main()

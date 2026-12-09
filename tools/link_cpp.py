"""Write data/links/cpp_ledger.jsonl: FSOT-2.1-Cpp records that are the same observable as a ledger row or an existing link key.

A link is a cross-reference, not data. Keys reuse the names in pgi_ledger.jsonl so the
report shows every repo's value for one observable together.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from toedata import store  # noqa: E402
from tools.link_pgi import _norm  # noqa: E402

P, I1, I2 = "cpp.published.", "cpp.scoring_criteria_ironout1.", "cpp.scoring_criteria_ironout2."
# key, ledger measurement ids, Cpp record ids, basis
CURATED = [
    ("h0", [], [P + "H0", P + "H0_SH0ES", P + "H0_CMB_BAO", P + "H0_PACT", P + "H0_PACT_LB_DR1"], "Hubble constant; different sources and data combinations stay side by side"),
    ("tau_n", [], [P + "tau_n_s", I1 + "tau_n_ucntau_877_82_0_287", I2 + "tau_n_all_fsot_tau_n_rows"], "free neutron lifetime; different sources and editions"),
    ("t_cmb", [], [P + "T0_K", P + "T0_CO_fit"], "CMB temperature today; the CO fit is a different method"),
    ("bbn.d_h", [], [P + "D_H", P + "D_H_Cooke2018", I2 + "wave5_d_h_ratio"], "primordial D/H; different editions and sources"),
    ("bbn.y_p", [], [P + "Y_p"], "primordial helium mass fraction"),
    ("ckm.v_ud", [], [P + "CKM_V_ud", P + "CKM_V_ud_direct", I2 + "ckm_v_ud_pin_wave8_v_ud_wave8_v_ud"], "|V_ud|; fit and direct values stay side by side"),
    ("ckm.v_us", [], [P + "CKM_V_us", P + "CKM_V_us_direct", I2 + "ckm_v_us_pin_wave3_v_us"], "|V_us|; fit and direct values stay side by side"),
    ("ckm.v_ub", [], [P + "CKM_V_ub", I2 + "ckm_v_ub_pin_wave4_v_ub_wave4_v_ub"], "|V_ub|; fit and direct"),
    ("ckm.v_cd", [], [P + "CKM_V_cd", I2 + "ckm_v_cd_pin_wave8_v_cd_wave8_v_cd"], "|V_cd|; fit and direct"),
    ("ckm.v_cs", [], [P + "CKM_V_cs", I2 + "ckm_v_cs_pin_wave8_v_cs_wave8_v_cs"], "|V_cs|; fit and direct"),
    ("ckm.v_cb", [], [P + "CKM_V_cb", I2 + "ckm_v_cb_pin_wave3_v_cb"], "|V_cb|; fit and direct"),
    ("ckm.v_td", [], [P + "CKM_V_td", I2 + "ckm_v_td_pin_wave4_v_td"], "|V_td|; fit and direct"),
    ("ckm.v_ts", [], [P + "CKM_V_ts", I2 + "ckm_v_ts_pin_wave4_v_ts"], "|V_ts|; fit and direct"),
    ("ckm.v_tb", [], [P + "CKM_V_tb", I2 + "ckm_v_tb_pin_wave9_v_tb_wave9_v_tb"], "|V_tb|; fit and direct (single top)"),
    ("m_b", [], [P + "m_b_GeV"], "b quark mass"),
    ("m_c", [], [P + "m_c_GeV"], "c quark mass"),
    ("m_t", [], [P + "m_t_GeV"], "top quark mass"),
    ("m_h", [], [P + "m_H_GeV", I1 + "43_5rn_mh_cms2020_tip", I2 + "43_5rn_mh_cms2020_tip"], "Higgs boson mass; PDG 2024 and 2026"),
    ("m_w", [], [P + "m_W_GeV", I2 + "m_w_host_leaf_folded_diagnostic"], "W boson mass; PDG 2024 and 2026"),
    ("m_z", [], [P + "m_Z_GeV"], "Z boson mass"),
    ("m_tau", [], [P + "m_tau_MeV"], "tau lepton mass"),
    ("sigma0_had", [], [P + "sigma_had0_nb"], "hadronic pole cross section (measured; the SM value is not linked)"),
    ("nufit.sin2_12", [], [P + "sin2_12"], "sin^2 theta_12"),
    ("nufit.sin2_13", [], [P + "sin2_13"], "sin^2 theta_13"),
    ("nufit.sin2_23", [], [P + "sin2_23", P + "sin2_23_nufit", "cpp.nufit61.no_with_sk.sin2_theta23"], "sin^2 theta_23; PDG and NuFIT editions"),
    ("nufit.dm2_21", [], [P + "dm2_21", I1 + "43_5pp_dm2_21_solar", I2 + "43_5pp_dm2_21_solar"], "Delta m^2_21; NuFIT and PDG editions"),
    ("nufit.dm2_3l", [], [P + "dm2_32"], "Delta m^2_32 (normal ordering) vs Delta m^2_3l"),
    ("planck2018.tau", [], [P + "tau_reion_Planck", I2 + "wave2_tau_reion"], "Planck 2018 reionization optical depth"),
]
RADIUS = [P + "r_p_fm", I1 + "43_5rh_rp_grinin_tip", I2 + "wave4_r_p_fm_validation_suite_proton_radius_43_5rh_rp_grinin"]


def main() -> None:
    cpp = {r["id"]: r for r in store.read_jsonl(store.RECORDS / "FSOT-2.1-Cpp" / "reference.jsonl")}
    ledger = {m["id"]: m for m in store.ledger_rows("measurement")}
    codata = {_norm(m["quantity"]): m["id"] for m in ledger.values() if m["source_id"] == "codata-2022"}
    links, unmatched = [], []
    for rid, r in sorted(cpp.items()):
        if r["source"] == "CODATA2022":
            mid = codata.get(_norm(r["name"]))
            if mid is None:
                unmatched.append(rid)
                continue
            links.append({"key": "codata2022." + _norm(r["name"]).replace(" ", "_"), "measurements": [mid], "records": [rid],
                          "basis": "same quantity name in the CODATA 2022 listing"})
    rp = codata[_norm("proton rms charge radius")]
    links.append({"key": "codata2022.proton_rms_charge_radius", "measurements": [rp], "records": RADIUS,
                  "basis": "proton charge radius; PDG and CODATA values (fm vs m units)"})
    for key, mids, rids, basis in CURATED:
        links.append({"key": key, "measurements": mids, "records": rids, "basis": basis})
    for link in links:
        for mid in link["measurements"]:
            assert mid in ledger, mid
        for rid in link["records"]:
            assert rid in cpp, rid
    links.sort(key=lambda l: l["key"])
    store.write_jsonl(store.DATA / "links" / "cpp_ledger.jsonl", links)
    print(len(links), "links;", len(unmatched), "Cpp CODATA records with no ledger row of the same name:", unmatched)


if __name__ == "__main__":
    main()

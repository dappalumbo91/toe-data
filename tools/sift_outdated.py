"""Sift the cross-reference differences and conflict records (Damian, Dec 9, 2026, 12:53:
"sift through the ones that are correct or closest, keep those and discard the rest").

Each linked value in the 41 cross-reference groups whose values differ, and each conflict record, is classified:
  (a) a repo copy that does not match the source it cites;
  (b) an older edition superseded by a newer edition of the same source series;
  (c) a genuine independent disagreement (different experiments, methods, fits, orderings, schemes).
Only repo records (data/records/) are discarded, and only when the newest edition's print is itself an active record.
Discarded records are written to reports/discarded.jsonl and reports/discarded.md with origin and reason.
The toe-data ledger (data/ledger/measurement) is not changed: it is the dial's published-measurement table and is
referenced by prediction, solution, constant_account and measurement_exact. Predictions and the fsot_unified D-01..D-16
engine conflicts are not in scope.

    python tools/sift_outdated.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from toedata import store  # noqa: E402

PDG26 = "PDG 2026"
V = {
    "codata2022": ("CODATA 2022", "CODATA 2022 allascii table (https://physics.nist.gov/cuu/Constants/Table/allascii.txt)"),
    "higgs": (PDG26, "PDG 2026 gauge and Higgs bosons summary table, m_H = 125.13 ± 0.11 GeV (https://pdg.lbl.gov/2026/tables/rpp2026-sum-gauge-higgs-bosons.pdf)"),
    "wboson": (PDG26, "PDG 2026 gauge and Higgs bosons summary table, M_W = 80.3625 ± 0.0077 GeV (https://pdg.lbl.gov/2026/tables/rpp2026-sum-gauge-higgs-bosons.pdf)"),
    "zboson": (PDG26, "PDG 2026 gauge and Higgs bosons summary table, M_Z = 91.1879 ± 0.0020 GeV (https://pdg.lbl.gov/2026/tables/rpp2026-sum-gauge-higgs-bosons.pdf)"),
    "quarks": (PDG26, "PDG 2026 quarks summary table: m_b = 4.186 ± 0.006 GeV, m_c = 1.2729 ± 0.0045 GeV, m_t = 172.60 ± 0.27 GeV (https://pdg.lbl.gov/2026/tables/rpp2026-sum-quarks.pdf)"),
    "bbn": (PDG26, "PDG 2026 BBN review Eq. (24.2): D/H|p × 10^6 = 25.08 (±0.29); Eq. (24.4): Li/H|p = (1.45 ± 0.25) × 10^-10 (https://pdg.lbl.gov/2026/reviews/rpp2026-rev-bbang-nucleosynthesis.pdf)"),
    "neutron": (PDG26, "PDG 2026 neutron listing and baryons summary table, mean life 878.3 ± 0.4 s (https://pdg.lbl.gov/2026/listings/rpp2026-list-n.pdf)"),
    "ckm_fit": (PDG26, "PDG 2026 CKM review Eq. (12.27) global fit (https://pdg.lbl.gov/2026/reviews/rpp2026-rev-ckm-matrix.pdf)"),
    "ckm_direct": (PDG26, "PDG 2026 CKM review direct determinations, Eqs. (12.11), (12.12), (12.15) (https://pdg.lbl.gov/2026/reviews/rpp2026-rev-ckm-matrix.pdf)"),
    "nu": (PDG26, "PDG 2026 leptons summary table, 'Neutrino Mixing' (https://pdg.lbl.gov/2026/tables/rpp2026-sum-leptons.pdf)"),
    "yp": (PDG26, "PDG 2026 BBN review Eq. (24.3), Yp = 0.245 ± 0.003 (https://pdg.lbl.gov/2026/reviews/rpp2026-rev-bbang-nucleosynthesis.pdf)"),
    "vtb": (PDG26, "PDG 2026 CKM review Eq. (12.15), |Vtb| = 1.002 ± 0.024 (https://pdg.lbl.gov/2026/reviews/rpp2026-rev-ckm-matrix.pdf)"),
    "sigma": (PDG26, "PDG 2026 electroweak review Table 10.3, sigma_had = 41.4802 ± 0.0325 nb (https://pdg.lbl.gov/2026/reviews/rpp2026-rev-standard-model.pdf)"),
}

# record id -> (group, class, reason, kept record ids, verification key)
DISCARD = {
    "lean.nist_codata.electron_mass": ("codata2022.electron_mass", "b",
        "CODATA 2018 print 9.1093837015e-31 kg in a panel citing the live NIST allascii table (CODATA 2022); superseded by CODATA 2022",
        ["lean.codata_full.m_e_kg", "cpp.published.m_e_kg", "pgi.codata2022.m_e", "solcascade.electron_mass_kg"], "codata2022"),
    "lean.nist_codata.atomic_mass_constant": ("codata2022.atomic_mass_constant", "b",
        "CODATA 2018 print 1.6605390666e-27 kg in a panel citing the live NIST allascii table (CODATA 2022); superseded by CODATA 2022",
        ["lean.codata_full.u_kg", "cpp.published.u_kg"], "codata2022"),
    "lean.founding_quantum_vacuum_panel_benchmark.fine_structure_alpha": ("codata2022.fine-structure_constant", "b",
        "labelled CODATA 2018 and prints the CODATA 2018 value 0.0072973525693; superseded by CODATA 2022",
        ["lean.codata_full.alpha", "pgi.codata2022.alpha"], "codata2022"),
    "lean.toe_contested_sector_refresh.alpha_inv": ("codata2022.inverse_fine-structure_constant", "b",
        "CODATA 2018 print 137.035999084 (labelled CODATA 2018 upstream under TOE-PREREG-20261209); superseded by CODATA 2022 137.035 999 177(21)",
        ["lean.codata_full.alpha_inv", "cpp.published.alpha_inv", "pgi.codata2022.alpha_inverse", "solcascade.alpha_inverse"], "codata2022"),
    "lean.toe_contested_sector_refresh.m_h": ("m_h", "b",
        "PDG 2022 print 125.25 GeV; superseded by PDG 2026 125.13 ± 0.11 GeV",
        ["cpp.published.m_H_GeV", "pgi.pdg2026.m_h", "cpp.scoring_criteria_ironout2.43_5rn_mh_cms2020_tip"], "higgs"),
    "cpp.scoring_criteria_ironout1.43_5rn_mh_cms2020_tip": ("m_h", "b",
        "PDG 2024 print 125.20 GeV (ironout1 scoring target); superseded by PDG 2026 125.13 ± 0.11 GeV",
        ["cpp.published.m_H_GeV", "pgi.pdg2026.m_h", "cpp.scoring_criteria_ironout2.43_5rn_mh_cms2020_tip"], "higgs"),
    "lean.toe_contested_sector_refresh.d_h": ("bbn.d_h", "b",
        "PDG 2024 BBN recommended value 2.547e-5 (the imported row cites Cooke et al., corrected upstream under TOE-PREREG-20261209); superseded by PDG 2026 BBN Eq. (24.2) 25.08e-6",
        ["pgi.pdg2026.bbn.d_h", "cpp.scoring_criteria_ironout2.wave5_d_h_ratio"], "bbn"),
    "cpp.published.D_H": ("bbn.d_h", "b",
        "PDG 2024 BBN recommended value 2.547e-5; superseded by PDG 2026 BBN Eq. (24.2) 25.08e-6",
        ["pgi.pdg2026.bbn.d_h", "cpp.scoring_criteria_ironout2.wave5_d_h_ratio"], "bbn"),
    "lean.sota_observable_ledger_report.li7_abundance": ("conflict migration.lean.li7_attribution", "b",
        "PDG 2024 BBN observed Li/H 1.6e-10 (the imported row cites Cooke et al. 2018, corrected upstream); superseded by PDG 2026 BBN Eq. (24.4) (1.45 ± 0.25) × 10^-10",
        ["pgi.pdg2026.bbn.li_h"], "bbn"),
    "cpp.published.tau_n_s": ("tau_n", "b",
        "PDG 2024 print 878.4 ± 0.5 s; superseded by PDG 2026 878.3 ± 0.4 s",
        ["pgi.pdg2026.neutron_lifetime", "cpp.scoring_criteria_ironout2.tau_n_all_fsot_tau_n_rows"], "neutron"),
    "cpp.scoring_criteria_ironout1.tau_n_ucntau_877_82_0_287": ("tau_n", "b",
        "PDG 2024 print 878.4 ± 0.5 s (ironout1); superseded by PDG 2026 878.3 ± 0.4 s",
        ["pgi.pdg2026.neutron_lifetime", "cpp.scoring_criteria_ironout2.tau_n_all_fsot_tau_n_rows"], "neutron"),
    "cpp.published.m_W_GeV": ("m_w", "b",
        "PDG 2024 print 80.3692 GeV; superseded by PDG 2026 80.3625 ± 0.0077 GeV",
        ["pgi.pdg2026.m_w", "cpp.scoring_criteria_ironout2.m_w_host_leaf_folded_diagnostic"], "wboson"),
    "cpp.published.m_Z_GeV": ("m_z", "b",
        "PDG 2024 print 91.1880 GeV; superseded by PDG 2026 91.1879 ± 0.0020 GeV",
        ["pgi.pdg2026.m_z"], "zboson"),
    "cpp.published.m_b_GeV": ("m_b", "b",
        "PDG 2024 print 4.183 GeV; superseded by PDG 2026 4.186 ± 0.006 GeV", ["pgi.pdg2026.m_b"], "quarks"),
    "cpp.published.m_c_GeV": ("m_c", "b",
        "PDG 2024 print 1.2730 GeV; superseded by PDG 2026 1.2729 ± 0.0045 GeV", ["pgi.pdg2026.m_c"], "quarks"),
    "cpp.published.m_t_GeV": ("m_t", "b",
        "PDG 2024 print 172.57 GeV; superseded by PDG 2026 172.60 ± 0.27 GeV", ["pgi.pdg2026.m_t"], "quarks"),
    "cpp.published.CKM_V_ub": ("ckm.v_ub", "b",
        "PDG 2024 global-fit |V_ub| 0.003732; superseded by the PDG 2026 global fit 0.003763 +0.000088 −0.000083", ["pgi.pdg2026.ckm.v_ub"], "ckm_fit"),
    "cpp.published.CKM_V_cd": ("ckm.v_cd", "b",
        "PDG 2024 global-fit |V_cd| 0.22487; superseded by the PDG 2026 global fit 0.22503 ± 0.00068", ["pgi.pdg2026.ckm.v_cd"], "ckm_fit"),
    "cpp.published.CKM_V_cs": ("ckm.v_cs", "b",
        "PDG 2024 global-fit |V_cs| 0.97349; superseded by the PDG 2026 global fit 0.97345 ± 0.00016", ["pgi.pdg2026.ckm.v_cs"], "ckm_fit"),
    "cpp.published.CKM_V_cb": ("ckm.v_cb", "b",
        "PDG 2024 global-fit |V_cb| 0.04183; superseded by the PDG 2026 global fit 0.04189 +0.00081 −0.00069", ["pgi.pdg2026.ckm.v_cb"], "ckm_fit"),
    "cpp.published.CKM_V_td": ("ckm.v_td", "b",
        "PDG 2024 global-fit |V_td| 0.00858; superseded by the PDG 2026 global fit 0.00863 +0.00019 −0.00017", ["pgi.pdg2026.ckm.v_td"], "ckm_fit"),
    "cpp.published.CKM_V_ts": ("ckm.v_ts", "b",
        "PDG 2024 global-fit |V_ts| 0.04111; superseded by the PDG 2026 global fit 0.04117 +0.00079 −0.00068", ["pgi.pdg2026.ckm.v_ts"], "ckm_fit"),
    "cpp.scoring_criteria_ironout2.ckm_v_cb_pin_wave3_v_cb": ("ckm.v_cb", "b",
        "PDG 2024 direct |V_cb| 0.0411 (incl. + excl. average); superseded by the PDG 2026 direct average (40.7 ± 1.3) × 10^-3", ["pgi.pdg2026.ckm_direct.v_cb_average"], "ckm_direct"),
    "cpp.scoring_criteria_ironout2.ckm_v_ub_pin_wave4_v_ub_wave4_v_ub": ("ckm.v_ub", "b",
        "PDG 2024 direct |V_ub| 0.00382; superseded by the PDG 2026 direct average (3.89 ± 0.16) × 10^-3", ["pgi.pdg2026.ckm_direct.v_ub_average"], "ckm_direct"),
    "cpp.published.sin2_23": ("nufit.sin2_23", "b",
        "PDG 2024 print sin²θ23 0.558 +0.015 −0.021 (normal order); superseded by PDG 2026 0.533 ± 0.018 (normal order)", ["pgi.pdg2026.nu.sin2_theta23_no"], "nu"),
    "lean.neutrino_physics_panel_benchmark.delta_m21_sq_ev2": ("stage-3 ledger-sourced row", "b",
        "PDG 2024 print Δm²21 (7.53 ± 0.18) × 10^-5 eV²; superseded by PDG 2026 (7.60 ± 0.17) × 10^-5 eV²", ["pgi.pdg2026.nu.dm2_21"], "nu"),
    "cpp.published.sigma_had0_nb": ("sigma0_had", "b",
        "PDG 2024 print sigma_had = 41.481 ± 0.033 nb; superseded by PDG 2026 41.4802 ± 0.0325 nb", ["pgi.pdg2026.sigma_had0"], "sigma"),
    "cpp.published.dm2_21": ("nufit.dm2_21", "b",
        "PDG 2024 print Δm²21 (7.53 ± 0.18) × 10^-5 eV²; superseded by PDG 2026 (7.60 ± 0.17) × 10^-5 eV²", ["pgi.pdg2026.nu.dm2_21"], "nu"),
    "cpp.published.dm2_32": ("nufit.dm2_3l", "b",
        "PDG 2024 print Δm²32 (2.455 ± 0.028) × 10^-3 eV² (normal order); superseded by PDG 2026 (2.445 ± 0.023) × 10^-3 eV² (normal order)", ["pgi.pdg2026.nu.dm2_32_no"], "nu"),
    "cpp.published.Y_p": ("bbn.y_p", "b",
        "PDG 2024 astrophysical-constants print Y_p = 0.2448 ± 0.0033; superseded by PDG 2026 BBN Eq. (24.3) Yp = 0.245 ± 0.003 (Damian approved Dec 9, 2026 13:05)", ["pgi.pdg2026.bbn.y_p"], "yp"),
    "cpp.scoring_criteria_ironout2.ckm_v_tb_pin_wave9_v_tb_wave9_v_tb": ("ckm.v_tb", "b",
        "PDG 2024 direct |V_tb| 1.010 ± 0.027 (single-top, Eq. 12.15 of the 2024 review); superseded by PDG 2026 direct |V_tb| = 1.002 ± 0.024 (Eq. 12.15), now ledger measurement #364 (Damian approved Dec 9, 2026 13:05)", ["ledger measurement #364"], "vtb"),
}
GROUPS_DISCARDED: set[str] = set()


def main() -> None:
    recs = {r["id"]: (p, r) for p, r in store.files("records")}
    prior = store.ROOT / "reports" / "discarded.jsonl"
    already = {d["id"] for d in store.read_jsonl(prior)} if prior.exists() else set()
    out = store.read_jsonl(prior) if prior.exists() else []
    missing_kept = [k for d in DISCARD.values() for k in d[3] if k not in recs and not k.startswith('ledger measurement')]
    assert not missing_kept, missing_kept
    by_file: dict[Path, list[dict]] = {}
    for rid, (group, cls, reason, kept, vk) in DISCARD.items():
        if rid in already:
            continue
        assert rid in recs, rid
        path, r = recs[rid]
        o = r["origin"]
        out.append({"id": rid, "group": group, "class": cls, "value_text": r["value_text"], "unc_text": r.get("unc_text"),
                    "unit": r.get("unit"), "role": r.get("role"), "source_as_recorded": r.get("source"),
                    "origin": o, "reason": reason, "kept_instead": kept,
                    "verified_against": V[vk][1], "discarded_on": "2026-12-09"})
    store.write_jsonl(prior, out)
    gone = {d["id"] for d in out}
    for path in sorted({p for p, _ in recs.values()}):
        rows = store.read_jsonl(path)
        new = [r for r in rows if r["id"] not in gone]
        if len(new) != len(rows):
            store.write_jsonl(path, new)
    # links: drop discarded record ids; drop a link only if nothing is left in it
    for path in sorted((store.DATA / "links").glob("*.jsonl")):
        links = store.read_jsonl(path)
        new = []
        for l in links:
            l = dict(l)
            l["records"] = [x for x in l["records"] if x not in gone]
            if l["records"] or l["measurements"]:
                new.append(l)
        if new != links:
            store.write_jsonl(path, new)
    print(len(out), "discarded records logged")


if __name__ == "__main__":
    main()

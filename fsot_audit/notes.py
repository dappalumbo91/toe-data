"""Hand-written parts of the data map: patterns, requirements and the numerology list. Every number here is read from a
report or the ledger at build time (see __main__.quote) or from the sources named beside it."""

from .sources import ref

STATUS = "report-only; analysis awaiting Damian's review. Nothing in the engine, rules, gates, tolerances, scoring, label mappings, ledger leaves or freezes was changed."

# (report path, phrase that must appear in one line of that report): the line is quoted verbatim in the data map.
NONLEAF_QUOTES = [
    ("bh_expansion: ordering right, size far too small", "reports/bh_expansion.md", "- Ordering: in the all-dark-energy fit"),
    ("bh_expansion: derived size", "reports/bh_expansion.md", "- Derived (no free parameter):"),
    ("bh_expansion: what reaching SH0ES needs", "reports/bh_expansion.md", "- Reaching SH0ES (73.04) needs"),
    ("bh_expansion_followup: the 0.31555 clue", "reports/bh_expansion_followup.md", "**Verdict on the clue.**"),
    ("bh_expansion_ripples: ε is free", "reports/bh_expansion_ripples.md", "So the GW energy fraction ε = E_GW/E_radio is FREE."),
    ("bh_expansion_ripples: published limits", "reports/bh_expansion_ripples.md", "Published limits: one FRB-targeted LVK search exists"),
    ("frb_flow: best analogue", "reports/frb_flow.md", "Best match: a relief valve chattering on a steady supply"),
    ("frb_flow: drift step", "reports/frb_flow.md", "Repeater drift step (edge-trimmed, one mean per event)"),
    ("frb_flow: no memory across long waits", "reports/frb_flow.md", "| 1 | wait after vs energy before, long waits"),
    ("frb_flow: (1−Poof)^(1/3)", "reports/frb_flow.md", "| per-sub-burst frequency step"),
    ("fsot_refine: exact CKM parametrisation", "reports/fsot_refine.md", "| Vud, Vcs, Vcb, Vub | CKM: exact standard parametrisation"),
    ("fsot_refine: candidate F (flat Ω_Λ)", "reports/fsot_refine.md", "| Omega_L | Cosmology F:"),
    ("fsot_refine: Δm²32 reading", "reports/fsot_refine.md", "- **dm2-3l-definition**"),
]


def requirements():
    """One entry per pattern: what a correct FSOT must produce, what mainstream physics says, what would confirm a derivation."""
    return [
        {"pattern": "Cosmology leaves do not close on each other (H0, Ω_m, ω_c, ω_b, D/H)",
         "must_produce": "One set of densities that satisfies its own definitions: Ω_m·h² = ω_b + ω_c + ω_ν with h = H0/100, and the ω_b that sets D/H, Y_p and Li-7 in BBN equal to the ω_b in that sum. Today each leaf passes alone but the sum fails (Ω_m h² at z = {z_wm:+.2f}; ω_b implied by the leaves z = {z_wb:+.1f}; D/H from FSOT's own η z = {z_dh_eta:+.2f} while the separate D/H closed form gives {z_dh_leaf:+.2f}).",
         "mainstream": "ΛCDM fits all of these with six parameters: " + ref("planck2018") + "; BBN with one η: " + ref("fields2020") + ".",
         "confirm_with": "A derived ω_b checked against deuterium alone (" + ref("cooke2018") + ") and against the CMB peak ratio, and a derived ω_c checked against DESI BAO (" + ref("desi_dr2") + "). Neither may be used to pick the form."},
        {"pattern": "H0: one number cannot match every probe class",
         "must_produce": "If the spread is physical, two numbers: the expansion rate a CMB-ΛCDM fit infers and the rate local probes see, with local − CMB ≈ +6 km/s/Mpc and the observed order (ladder > lensing > BAO > CMB). FSOT's single leaf (68.445) sits on the BAO class (DESI BAO+BBN z = {z_desi:+.2f}) and misses the CMB-only (z = {z_planck:+.2f}) and ladder (z = {z_local:+.2f}) rows. The black-hole route gives the right order but about 1% of the size (bh_expansion).",
         "mainstream": "No accepted resolution; review " + ref("divalentino2021") + "; local value " + ref("riess2022") + "; one early-universe proposal " + ref("poulin2019") + ".",
         "confirm_with": "Probes FSOT was not tuned on: strong-lensing time delays (TDCOSMO 2025, ledger #5574), standard sirens (#5577–#5579), maser distances (#5576). A derived split must land each one in its class before it is compared."},
        {"pattern": "Light-element trio: D/H, Y_p and Li-7 from one η",
         "must_produce": "Li-7/H near (1.45 ± 0.25)×10⁻¹⁰ without moving D/H off (25.08 ± 0.29)×10⁻⁶. Standard BBN at FSOT's η gives Li ×{li_ratio:.2f} too high (z = {z_li:+.2f}, the same miss as Planck's η, z = {z_li_planck:+.2f}). Matching Li by η alone needs η10 ≈ {eta_need:.2f} (D/H then {z_dh_need:+.0f}σ); by N_eff alone ΔN_eff ≈ {dneff:.1f} (Y_p {z_yp_need:+.0f}σ). So a correct FSOT must act on ⁷Be destruction or on the stars, not on η or the expansion rate.",
         "mainstream": "Open problem; leading resolution is stellar depletion: " + ref("fields2011") + "; " + ref("pdg2026_bbn") + "; interstellar Li near the BBN value " + ref("howk2012") + ".",
         "confirm_with": "Li-6/Li-7 ≈ 2×10⁻⁵ and ³He/H ≈ 1.04×10⁻⁵ at FSOT's η (fsot_refine gap predictions), interstellar Li in other low-metallicity gas, and ⁷Be(n,p) cross-section data."},
        {"pattern": "CKM first row: V_ud from superallowed β decay sits 2σ above a unitary row",
         "must_produce": "Either a first row that is not unitary (sum ≈ 0.9983 per PDG 2026 eq. 67.21) or the statement that the superallowed extraction is off. FSOT is unitary by construction; the best any unitary row can do is sum z² = {row_floor:.3f} (FSOT now {row_now:.3f}). FSOT already agrees with both neutron-decay values (z = {z_n1:+.2f}, {z_n2:+.2f}).",
         "mainstream": "The 'Cabibbo angle anomaly'; radiative and nuclear-structure corrections are the live question: " + ref("seng2018") + "; " + ref("hardy2020") + "; " + ref("pdg2026_vud") + ".",
         "confirm_with": "Pion beta decay (" + ref("pioneer2022") + ") and new neutron lifetime/λ measurements. If FSOT is right (unitary), these land on FSOT's 0.97432 and the superallowed value moves."},
        {"pattern": "θ23 octant and the mass ordering",
         "must_produce": "One ordering for all PMNS leaves. FSOT's sin²θ23 = 0.5469 matches NuFIT's inverted-ordering column (z = {z_io:+.2f}) but its δ_CP and Δm² leaves match normal ordering (δ_CP goes to z = {z_dcp_io:+.2f} under IO). A correct FSOT predicts the ordering and the octant together.",
         "mainstream": "The SM takes θ23 as an input; maximal mixing and its breaking are studied as μ–τ symmetry: " + ref("xing2016") + "; global fit " + ref("nufit60") + ".",
         "confirm_with": "Mass ordering from JUNO (" + ref("juno2016") + ") and the octant from DUNE (" + ref("dune2020") + "). FSOT must state its ordering before those results."},
    ]


def numerology():
    """Post-hoc matches, each with its provenance and what derivation would legitimise it."""
    return [
        {"item": "C_eff: 0.01 → π⁻⁴; K: 0.99 → 1 − π⁻⁴; C_cosm: 10 → π²",
         "provenance": "FSOT-2.1-Lean commit ba6a828 (2026-09-11) 'Replace decimal knobs with pi identities': the decimals were knobs and each closed form is the nearest π identity (π⁻⁴ = 0.010266, 1 − π⁻⁴ = 0.98973, π² = 9.8696). " + ref("fsot_lean_ba6a828"),
         "status": "chosen after the target (the old decimal) was seen",
         "legitimise": "A reason, from the theory's own structure, why the correction is fourth order in 1/π (for example a four-dimensional loop or a π⁻⁴ volume factor), stated before comparing with data."},
        {"item": "K first appears as the Hénon-map Lyapunov fit",
         "provenance": "Before ba6a828 the engine printed Result('Henon_Lyapunov', 'φ·(γ√2/e)/ln(π)·0.99', target 0.4192): K's formula including the 0.99 was the match to one dynamical-systems number. K now moves {k_moved} of the {n_obs} scored observables.",
         "status": "single-target origin, reused everywhere",
         "legitimise": "A derivation of K from the scalar-engine equations that does not use the Hénon target."},
        {"item": "η̄ = G_Catalan²·K and CKM δ: forms replaced when PDG tables changed",
         "provenance": "fsot_seed_flavor.py docstrings: 'The old form POOF/(3·SUCTION) matched an outdated η̄≈0.348 table, not PDG 2024 global-fit η̄=0.3523' and 'The old form e·A_bleed·K matched an outdated δ≈1.196 table'.",
         "status": "form changed to follow the data",
         "legitimise": "A rule that picks η̄ and δ from the seeds without reference to the PDG table, applied once."},
        {"item": "m_H 'polish' (1 + (POOF·SUCTION)²) and the same factor on Δm²31",
         "provenance": "seed_higgs_GeV docstring: 'Tightens residual vs PDG 125.25 without cascading out of the 0.5% green gate'; commits 0be019c 'Higgs THIN_LEAD polish', b7c0e94 'Tighten dm2_31/Lambda_QCD polish'.",
         "status": "added to close a residual",
         "legitimise": "Show where (POOF·SUCTION)² arises (a second-order coupling) and predict every observable it must touch, including ones not yet compared."},
        {"item": "Δm²3ℓ read as Δm²32 + Δm²21",
         "provenance": "Approved Dec 9, 2026 (2:42 PM EST) with the look-elsewhere caveat recorded; the engine docstring names it Δm²31; FSOT-2.1-Lean commit b1938b9 'Point the atmospheric splitting at the written cubic and NuFIT Delta m^2_32'.",
         "status": "reading chosen after the data were seen",
         "legitimise": "A derivation saying which splitting the cubic is, made before comparing."},
        {"item": "Closer-of-two forms kept (m_W branch, m_t valve factor, N_eff second form)",
         "provenance": "lean_more.py notes: 'A second branch … also lands inside the same bar and is farther from the center. The closer leaf is the one stored.'",
         "status": "selection among several inside forms",
         "legitimise": "Store the branch rule, not the closer value; if two forms are both 'derived', the theory must say which applies."},
        {"item": "m_p/m_e built on 6π⁵",
         "provenance": "Known coincidence since " + ref("lenz1951") + "; 6π⁵ = 1836.118 against 1836.153 needs three more terms in the leaf.",
         "status": "pre-existing numerical coincidence",
         "legitimise": "A reason for the 6 and the fifth power from FSOT's dimension count (the engine's D = 5 seed rung is a candidate), plus the size of the correction terms predicted, not fitted."},
        {"item": "η = POOF¹¹/(π·γ)",
         "provenance": "fsot_compute.py prints Result('eta_baryon_photon', 'Poof¹¹/(πγ)', target 6.14e-10) beside the formula: the target is written next to the form (as in all 349 Result rows of the engine).",
         "status": "form and target side by side; exponent 11 has no stated origin",
         "legitimise": "Derive the exponent 11; then the D/H, Y_p and Li-7 it implies are genuine predictions (today D/H −2.5σ, Li +16σ)."},
        {"item": "D/H = 1/(π⁴·e⁶) as its own leaf",
         "provenance": "Result('D_H_ratio', '1/(π⁴·e⁶)', target 2.547e-5) in fsot_compute.py; it disagrees with FSOT's own η leaf run through BBN.",
         "status": "separate fit-like form for a quantity BBN already fixes from η",
         "legitimise": "Drop one of the two or derive the BBN relation between them."},
        {"item": "|S_cosm|·A_bleed/A_in = 0.31555 vs Ω_m",
         "provenance": "bh_expansion_followup: 'The match is numerical, not structural' (different seed combinations; across the nest the product runs 0.33–0.60).",
         "status": "noticed after the fact",
         "legitimise": "Show the H0 seed and the Ω_m seed are the same quantity in the theory; then H0 and Ω_m must move together and Ω_m h² must close."},
        {"item": "(1 − Poof)^(1/3) vs the 0.936 FRB drift step",
         "provenance": "frb_flow: the cube root was picked after seeing the data; 3–5 of 177 simple engine expressions land in the interval and random constants hit with P ≈ 0.95–0.98.",
         "status": "no evidential weight",
         "legitimise": "Derive the exponent from the emission mechanism (plasma frequency gives 1/2, which misses), and predict the step for another source first."},
        {"item": "Hand-polished targets in the FSOT-2.1-Lean history",
         "provenance": "{n_posthoc} of {n_commits} commit first lines record a match or polish, for example '{example}'. " + ref("fsot_lean_repo"),
         "status": "the documented working method was: compare, add a term, re-compare",
         "legitimise": "Freeze the vocabulary and the composition rules first, then generate predictions blind; count how many forms were tried (trial factor, " + ref("gross_vitells2010") + ")."},
    ]

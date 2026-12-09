# ToE calibration ledger

Copyright 2026 Damian Arthur Palumbo

Licensed under the Apache License, Version 2.0. See `LICENSE`. The catalogs in `vendor/` keep the terms of their publishers. `NOTICE` names those files.

`toe.sqlite` is the reference data for the dial described in `To seriously dial in a Theory of Ev.txt`.

Published numbers live in `measurement` and `pdg_particle`. A candidate equation is written to `theory_run` and `prediction`. The view `v_score` compares them. It does not change the published rows.

Rebuild with `python build_db.py` (see below).

## Source of truth and build

Since 2026-12-09 the data lives in plain JSONL files under `data/`, one record per line:

- `data/ledger/` holds every table of the calibration ledger. `measurement` is split by source. `TABLES.json` gives the load order.
- `data/records/<repo>/` holds sourced numbers carried over from the other repos. Each keeps its printed text, an exact fraction parsed from that text, and the source's own uncertainty label. Its `origin` gives the repo, commit, path, and line it came from.
- `data/rules/` holds rules, gates, tolerances, freezes, and conventions copied verbatim from the repos, with `status: documented`. This repo records them and does not set them.
- `data/conflicts/` holds disagreements recorded as found, with nothing resolved.

`python build_db.py` builds `toe.sqlite` from those files. `python build_db.py --check` fails if the committed database differs from `data/`. Bulk tables are gzip JSONL shards (`data/**/*.jsonl.gz`); they are too large for the committed database, and `python build_db.py --bulk` loads them into `toe_bulk.sqlite`, which is not committed. `reports/parity_c348c89.md` shows that the JSONL build reproduces the earlier module-built database exactly. The old modules are frozen in `legacy/`.

Every ledger measurement keeps its original label in `unc_label_source`, which is the old `confidence` value. `unc_label_pgi` holds the mapped PGI label from the approved mapping in `docs/LABEL_MAPPING.md` (approved by Damian on Dec 9, 2026); it is blank where the mapping leaves a label unmapped. The exact value is in `measurement_exact.value_exact`. A print with `...` is a truncated exact value and has no single fraction, so it is marked `printed_truncated`.

`toedata/` is a stdlib-only loader:

```python
import toedata
toedata.by_observable("H0")      # every stored H0 value, side by side
toedata.value(toedata.get(id))   # exact Fraction parsed from the printed text
```

Tests: `python -m unittest discover -s tests -t .`. CI runs the check and the tests on every push.

## How a row passes

`v_score.bar` is `inside` when the residual is within the published uncertainty on that side of the center (`abs(z) <= 1`). An upper limit is `above_limit` when the prediction exceeds the stored bound. Exact SI definitions (`h`, `c`) are stored and are not scored: a zero uncertainty is a unit choice.

Pick the measurement by id. Where two dial bars share an observable, both stay. The Hubble rows are not averaged. The muon anomaly's Standard Model value is stored beside the experimental average and is not the bar.

## What is loaded

- All 355 constants from the NIST CODATA 2022 listing (`vendor/allascii.txt`).
- All 231 rows of the PDG 2026 Monte Carlo mass and width table (`vendor/mass_width_2026.txt`).
- The scalar dial bars named in the spec: anchors, masses, CKM magnitudes, NuFIT 6.1, Planck 2018 base parameters, the muon anomaly, and the Hubble pair.
- PDG 2026 primordial abundances: helium 0.245 ± 0.003, deuterium (25.08 ± 0.29) × 10⁻⁶, lithium (1.45 ± 0.25) × 10⁻¹⁰, and the neutron lifetime 878.4 ± 0.5 s. The PDG 2024 prints they replaced are logged in `reports/discarded.md`.
- DESI DR2 Table IV baseline distances, thirteen ratios. Each redshift bin is its own observable. Paired distances are correlated, so one row is not the survey likelihood.
- Super-Kamiokande proton-lifetime limits. The dial bar is τ/B(p → e⁺π⁰) > 2.4 × 10³⁴ yr at 90% CL.
- The Eöt-Wash 2020 headline, |α| < 1 at 38.6 μm. The exclusion contour is not copied.
- The 2026 lunar laser-ranging Earth-Moon mass ratio, the Tokyo Skytree redshift deviation, and the Planck 2018 lensing amplitude A_φ = 1.011 ± 0.028.
- The PDG Z hadronic pole cross section, 41.4802 ± 0.0325 nb. That is the scattering dial bar. An energy-dependent series is not loaded.
- SPARC rotation curves: 175 galaxies and 3391 velocities from Lelli, McGaugh, and Schombert, Astron. J. 152, 157 (2016). Each point is stored and is not a dial bar. No halo is fit.
- Pantheon+SH0ES distance moduli: 1701 rows. The STAT+SYS covariance file is stored beside them and hashed. w₀ is not recomputed from it.
- GW150914 source parameters from GWTC-1 (Phys. Rev. X 9, 031040, Table III) at 90% credibility, and the Carullo, Del Pozzo, and Veitch 2019 ringdown frequency, 234 +11/−12 Hz, also at 90% credibility. That frequency is not a dial bar. The strain is not loaded.

Light-quark bars are the printed MS-bar intervals at 2 GeV. The Monte Carlo table's smaller symmetric errors are not those bars. Charm, bottom, top, W, Z, Higgs, and tau use the Monte Carlo table and are marked `pdg_monte_carlo`.

NuFIT 6.1 (2025) dial bars are the with-Super-Kamiokande (IC24), normal-ordering fit, including `sin²θ13` = 0.02248 +0.00055/−0.00059 and `δCP` = 212 +26/−36 degrees. The without-SK rows (the 6.1 table's IC23 block) stay stored and are not dials. The table is committed in `vendor/nufit-6.1/` with its link, download steps and checksum (`SOURCES.md`). The NuFIT 6.0 prints it replaced are logged in `reports/discarded.md`; the NuFIT 6.0 Jarlskog invariant record stays because the 6.1 table does not print it.

## What is registered and not copied in

Still not copied in: Planck maps, GWOSC strain, the energy-dependent scattering series and CERN Open Data, the Eöt-Wash α(λ) contour, and the lunar normal points. An IRSA header preview exists for `COM_CMB_IQU-smica_2048_R3.00_full`. That FITS file was not downloaded. The Pantheon+ STAT+SYS covariance is the file `vendor/Pantheon+SH0ES_STAT+SYS.cov`: 33,284,960 bytes, first line 1701, then 2,893,401 entries. Its SHA-256 is `abf806d966485e64afdb359c87bffc0ecc00d05eff0a31ced66f247385df0fdc`. The build recomputes that hash and stops if the file changes. The matrix is not applied to the moduli, and w₀ is not recomputed. The STATONLY file was not downloaded. No strain series, no 2024 cross-section ASCII file, no (λ, |α|) contour table, and no lunar normal-point file was opened. `v_missing` is empty after this build. Catalog points and the ringdown frequency are loaded with `use_for_dial = 0`, so they do not become one-number kill shots.

## Score a candidate

`hypothesis` holds eleven rows from the pinned FSOT-2.1-Lean engine, and `prediction` holds thirty-two numbers. Thirty-one landed inside a dial bar when they were stored, and V_cd was added from engine output against the PDG 2026 print (z = +0.20, Damian, Dec 9, 2026). D/H was stored at z = −0.08 against the PDG 2024 print; against the PDG 2026 print it sits at z = +1.27, outside the bar, and stays stored and flagged (Damian, Dec 9, 2026). `reports/residuals.md` lists every z before and after the PDG 2026 update. A row names one break, the assumption it drops, the assumption it uses, and an expression. The break has to be a real miss: `measurement_tension`, `ledger_reading`, `quoted_discrepancy`, `stated_miss`, or `not_derived`. A number enters `prediction` only with `hypothesis_id` set, and only when `|z| ≤ 1`.

The inverse-alpha leaf is on `qed-alpha`. Its expression is `e^3*phi^4 - psi_con - (POOF*SUCTION)^2*(C_factor^2/P_base)`. The build evaluates that on Desktop `FSOT-2.1-Lean` `vendor/fsot_compute.py`, SHA-256 `aeb2adad6e80f487772c5df90a2e3dda71624ab831a6a83b94ab471ac9aac170`, commit `b866a5090c1a09799385f8753fcf003d10924fcb`. α⁻¹ = 137.03599916594285 against 137.035999177 ± 2.1×10⁻⁸, z = −0.5265311150045212, below the center, inside. α = 1 over that leaf is 0.007297352564920233 against 0.0072973525643 ± 1.1×10⁻¹², z = 0.5638482105461342, above the center, inside. α⁻¹ is the same anchor written as the inverse. `seed_alpha_inv` stays unscored.

The proton-electron leaf is on `qcd-nucleon`. Its expression is `6*pi^5 + ln2/e^3 + alpha^2*(1 + psi_con/e^3)`. The α in that product is the leaf above. The ratio is 1836.1526734050065 against 1836.152673426 ± 3.2×10⁻⁸, z = −0.6560512133546581, below the center, inside. Six is the whole number the catalog names in the ratio over π⁵. `qcd-nucleon` still has no lattice proton mass.

`qed-alpha`, `qcd-nucleon`, and the other five `not_derived` rows stay degree-null. The hub's confirmed held-out count is still 0. A pass here is a comparison with the bar the leaf was aimed at.

```sql
SELECT observable_id, variant, measured, predicted, z, bar FROM v_score;
SELECT name, failure_id, expression FROM v_hypothesis;
```

Useful views: `v_hypothesis`, `v_dial_target`, `v_dial_card`, `v_anchor`, `v_tension`, `v_missing`.

## Later leaves on the same pin

The same engine and the same SHA-256, on one `theory_run`. A number is stored only when `|z| ≤ 1`. When two leaves for one observable are inside, the closer one is stored and the sibling is named in the hypothesis note.

Inside, besides the three anchors: the electron, proton, muon, and tau masses; Newtonian G; the W, Z, Higgs, and top masses; N_eff, Y_p, Ω_Λ, Ω_m, ω_c, σ8, and τ_re; |Vus|, |Vcd|, |Vub|, |Vcs|, |Vcb|, |Vtd|, |Vts|, and |Vtb|; sin²θ12, sin²θ13, Δm²21, Δm²3ℓ, and δ_CP. D/H is stored and flagged outside (z ≈ +1.26 against PDG 2026; Damian, Dec 9, 2026). The proton mass in MeV is the catalog ratio times the electron leaf, on the existing nucleon hypothesis. Y_p and D/H sit on the cosmological hypothesis because the incumbent deuterium and helium rows are already inside and cannot host a hypothesis. h, c, and the caesium frequency in the mass and G leaves are the SI unit choices. Six in the proton ratio is the whole number the catalog names.

Ω_m is z ≈ +0.004 and τ_re is z ≈ −0.0005. The engine lists those Planck centers beside the formulas. That is not a held-out confirmation.

**Derived leaf (not an engine leaf): Li-7.** Approved by Damian on 2026-12-09 (3:45 PM EST). FSOT's η leaf `POOF^11/(π·γ)` and its N_eff leaf, both from the pinned engine, are run through PRyMordial (Burns, Tait, Valli, EPJC 84, 86 (2024), commit `725d8a8`, PRIMAT key rates; outputs only, in `vendor/bbn-prymordial/results.json`) and give ⁷Li/H = 5.497 × 10⁻¹⁰ (NACRE II rates 5.203 × 10⁻¹⁰, noted beside it and not stored). It is stored as prediction 34 on `theory_run` 2 and `hypothesis` 12 (`tools/ledger_li7_prediction.py`) and scored one-sided against ledger row 5555, PDG 2026 review 24 eq. (24.4) read as a lower bound: at or above the bound is z = 0, below it scores against the printed 0.25 × 10⁻¹⁰. Since 2026-12-09 4:05 PM EST (Damian: loosen the one-row rule so both lithium rows count) both lithium rows are dial bars: row 5555 (lower bound) and row 422 (two-sided). Prediction 35 stores the same value against row 422, z = +16.19, scored with the normal side rule. The one-dial-row-per-observable gate in `rules.py` is loosened only for this pair, where each row is a separate approved reading (approved by Damian, Dec 9, 2026). v_score shows the bar as `inside_limit`. The total z² is 339.4424 over 36 leaves (34 engine leaves, 77.3907, plus the two Li-7 leaves; it was 77.3907 over 35 when only the bound was scored). `rules.py` rule 15 (`derived-leaf`) replays it against the stored PRyMordial output and a fresh evaluation of the engine's η leaf. The engine and the Lean freezes are not touched.

Outside, and stored only as hypothesis notes:

- The Hubble seed `100*(1+S_cosm*A_bleed/A_in)` is 68.445. It is z ≈ +2.01 above Planck 2018 and z ≈ −6.24 below the local ladder. The two bars were not averaged. The SH0ES ladder check reads measured objects and is not an H0 derivation.
- |Vud| = √(1−λ²) is z ≈ +2.04. The leaf tracks the hub's global-fit magnitude. The ledger dial is the direct superallowed value 0.97367 ± 0.00032.
- sin²θ23 = ψ_con·e/π is z ≈ +4.53, the other octant.
- Δm²3ℓ moved inside: the atmospheric leaf is read as Δm²32 (as the hub already reads it) and the engine's own Δm²21 is added, giving Δm²31 = NuFIT's Δm²3ℓ for normal ordering; z ≈ +0.40 against NuFIT 6.1 (was −3.35). Approved by Damian on 2026-12-09; the reading was chosen after the data were seen. See `docs/PREDICTION_MAPPING.md`.

Galaxy law 13 multiplies a measured rotation speed by about 0.025% and was not installed. SPARC stays open. No lithium leaf is stored. The older Fluid Spacetime Unification writeup was not loaded. The live expressions are this pin.

## Incumbent reasoning

The formulas already used by present-day physics live in `theory`, `pathway`, `solution`, `constant_account`, and `particle_account`. A candidate equation does not go in those tables. It stays in `theory_run` and `prediction`.

Each CODATA row has a role: definition, conversion, measured input, derived identity, relation, convention, or adjusted value. Each closure in `v_closure` is recomputed from the loaded numbers. A match there checks the ledger. It is not a second measurement, and it is not a prediction of α, G, or a Yukawa coupling.

```sql
SELECT symbol, role, formula, result_text, solution_thought
FROM v_reasoning WHERE observable_id = 'alpha';
SELECT quantity, role, note, pathway FROM v_constant_reasoning;
SELECT id, formula, verdict, relative_residual FROM v_closure;
```

## Where an incumbent approach misses

`failure` records why a present-day approach misses, how, and to what degree. `paper` records the passage that was opened, the date it was opened, and what was left unread. `v_failure` joins them. A candidate equation still goes in `prediction`. These rows do not score it.

A degree is either arithmetic on dial rows already stored, or a number copied from a passage that was opened. `sigma` is the first kind. `sigma_quoted`, `orders_quoted`, `GeV4_quoted`, `coefficient_quoted`, `delta_CKM_quoted`, and `fraction_ledger` are copied numbers or ledger arithmetic. The two Hubble dial bars separate by their own uncertainties. The local paper's 7.1σ uses a different early-universe number and stays on its own row. Carroll's 120 orders of energy density, at a Planck cutoff, and his 30 orders of mass scale are both stored. Martin's equations (58), (59), and (516) are stored beside them and do not replace them. Neither density is written into `measurement`.

`theory_quote` holds yields copied from a paper. Fields et al. 2020 equations (22)–(25) are quotes. The lithium dial stays (1.6 ± 0.3)×10^−10. The review's 4.4σ stays on its own row. The ledger residual that uses equation (25) and ±0.72 is z = 4.00. Deuterium and helium, against the PDG dials, sit inside |z| ≤ 1. SPARC equation (2) is evaluated at Υ_disk = 0.5 and Υ_bul = 0.7 in `sparc_baryon`. On the 153-galaxy science sample, baryons fall short of the tabulated error at the outermost point of every galaxy. The paper's peak radius, R_bar, is a second count in that row and is not the degree. The 2025 muon white-paper abstract is linked. Its 38(63)×10^−11 is the difference already stored. It is not a new dial bar.

Equation (5.24) of 't Hooft and Veltman, read from journal pages 87, 88, and 90 of the Numdam PDF, is √g/ε times ((1/120) R² + (7/20) R_αβ R^{αβ}) off shell. On shell, equation (6.6) is 0 for pure gravity, and equation (6.5) is √g/ε times (203/80) R² for gravity plus a scalar. Those are sibling rows. Alvarez equation (3) still writes 1/60 and 7/10, with its own prefactor. Twice the equation (5.24) coefficients equals those Alvarez coefficients. That arithmetic was not used to replace either writing. The two-loop coefficient 209/2880 stays on `goroff-coefficient`, copied from Gies equation (1), Alvarez equation (4), Goroff's Caltech thesis equation (6.10) and Table 1, and van de Ven equation (6.30). That last equation was read from journal page 344 of the DESY-91-115 scan of Nucl. Phys. B 378, 309 (1992). It prints an overall minus and the prefactor 1/(16π²)². The equation number is (6.30), not (6.10). Reference [4] on journal page 364 names the 1985 letter and the 1986 journal together. Those prefactors were not rewritten into each other. The 1986 journal article was not opened. The Hawking–Penrose proof was not opened. A direct PDF request returned HTTP 403, so the singularity row still has no numeric degree. Earman's 1999 Birkhäuser chapter and Penrose's later Chapter 5 were not opened and were not copied over the 1970 abstract. Cirigliano et al. cite Δ_CKM = −1.48(53)×10^−3. That citation stays separate from the abstract's ~3σ, the PDG review's about 2σ, and the uncorrelated reading of the three PDG magnitudes. Navarro's thesis lists 19 Standard Model parameters, 26 if neutrinos are Dirac, and 28 if they are Majorana. Those three counts were not collapsed, and none is a measurement.

`not_derived` means the incumbent theory takes the number from experiment. `not_a_failure` means the stored comparison sits inside the bar or under the limit. `stated_miss` is a miss with no numeric degree, because the opened passage does not give one. `prediction` holds the leaves that land inside a dial bar. A miss is a hypothesis note, not a prediction. A pass is still one predeclared number inside the named bar. Scoring them does not change the incumbent `not_derived` degree.

```sql
SELECT id, theory, kind, degree_value, degree_unit, degree_text, citation, read_locator
FROM v_failure
ORDER BY id;
```

## Have versus the spec

This build has 71 dial bars, an empty `v_missing`, `v_tension` limited to H0, and 33 prediction rows. H0, |Vud|, and sin²θ23 are outside and are not among them; D/H is among them, flagged outside. That is the filled dial. It is a different fact from an archive that was registered and not copied, and from a paper body that was not opened.

The checklist is 12 loaded, 9 partial, and 1 registered. Registered or partial, and still not the archive the spec names: Planck maps, DESI spectra, lensing maps, GWOSC strain, the energy-dependent cross-section series, the Eöt-Wash contour, and lunar normal points. The Pantheon+ STAT+SYS covariance file is now stored and hashed. It is not a refit of w₀.

Opened far enough to copy a coefficient: the 1974 equations named above, Goroff's thesis equation (6.10) together with the Total row of Table 1, and van de Ven equation (6.30). Still unread: the Hawking–Penrose proof, and Nucl. Phys. B 266 (1986). The Cirigliano supplemental material was not copied number by number. Off-shell coefficients in thesis equation (6.11), the individual graph rows of Table 1, and van de Ven's appendix E were left on the page.

## How the incumbent machine works

A pathway names the steps. A solution applies one formula to stored inputs. Of the 83 solutions, 59 have agreement `input`: the incumbent takes the number from experiment. Four close as identities. Seven sit inside a bar. Two are tensions, the local Hubble bar and the uncorrelated first-row CKM sum. The rest are definitions, derived fit outputs, a quoted w0, a leading term, a lower edge, or an open limit.

A pass is one predeclared output inside one named bar, |z| ≤ 1. A failure is a place where a second ledger is asked to agree with the first. Degrees in different units are kept apart. The same machine is the seven `not_derived` rows: α, the electroweak inputs, the nucleon mass, the flavor angles, G, the six ΛCDM parameters, and the 19/26/28 count. The incumbent measures those numbers. A formula then carries them onward.

## Mathematical rules

`math_rule` names each operation the ledger is allowed to use. `rules.py` evaluates that operation a second time, from the stored measurements and quotes, and writes `math_check`. A rebuild stops if a recomputed number disagrees with the stored one. The view `v_math` lists the checks. Fifteen rules and 95 checks hold on the 2026-12-09 rebuild (rule 15 replays the derived Li-7 leaf). The catalog-leaf rule replays the two anchors. The gap-leaf rule replays the 28 later leaves that land inside a dial bar. Both stop if a stored number disagrees with a fresh replay. Neither writes `prediction`, and neither gives a `not_derived` row a degree.

The functions in use are addition, subtraction, multiplication, division, powers, and square root, plus three comparisons:

- Uncorrelated difference: z = (a − b) / √(σa² + σb²), with each σ taken from `unc_plus`. Every bar this rule currently touches is symmetric, so `unc_minus` would not change it.
- One bar: z = (measured − comparison) / σ_measured. The comparison is the stored solution, 3.046 or 1 or 0, and it carries no extra uncertainty here.
- A later candidate, and only a candidate, uses the side of the bar it lands on: `unc_plus` above the center, `unc_minus` below. `|z| ≤ 1` is inside. Exact `h` and `c` stay unscored. That side choice is not how the two Hubble bars are separated.

Identities use residual = (computed − reference) / reference, with ℏ entered as h / (2π). A copied rational or a printed claim is checked equal to the opened number and is not turned into a z. The SPARC degree is a count divided by a count. The peak-radius count is checked to be a different ratio. Twice the equation (5.24) coefficients equals Alvarez's 1/60 and 7/10. That identity is checked, and neither writing replaces the other.

## The form that is absent

Every identity check that holds is one of four shapes: an identity between numbers already stored, a residual of two numbers already stored, a count ratio, or a copied rational. Those shapes still do not emit α, G, a nucleon mass, a mixing, or a ΛCDM parameter. The α closure rewrites α from other measured constants. It does not give α a degree. The catalog-leaf rule replays the two anchors. The gap-leaf rule replays later leaves that land inside a dial bar, including G, several mixings, and several ΛCDM-shaped seeds. Those rows stay `not_derived` with a null degree. The replay compares an adopted leaf with the bar it was aimed at. The hub's confirmed held-out count is still 0.

`v_dial_target` is the order a later expression has to face. The first outputs are scored above. α⁻¹ is the same anchor written as the inverse. The limit checks store no number. Hubble is a hypothesis and is outside both bars. The lithium expressions already in the hub were scored on 2026-12-08 and were not stored: the skeleton and the tuned coefficient paste a 10⁻¹⁰ scale, and the factor leaves are not an abundance. No expression on this pin prints 209/2880. The SPARC outermost fraction is still 1. The record is `dial_log.md`. |Vud| is outside the direct magnitude. |Vus| and |Vub| are inside. `v_hypothesis` lists the eleven rows.

## Where the misses cross

These groupings are readings of rows that already share an observable or a criterion. They are not a new score, and they are not a candidate equation.

Vacuum and loops share the demand that a cutoff or a counterterm agree with a measured scale. Carroll's 120 orders and 30 orders, and Martin's 55, 45, and −2×10^8 GeV^4, all point at Ω_Λ. The loop rows use the criterion `consistency` in another unit: 0 for on-shell pure gravity at one loop, 203/80 for gravity plus a scalar, and 209/2880 at two loops.

Hubble is the only dial observable with two bars. Their separation on this ledger is z = 6.31. The paper's 7.1σ uses 67.24 ± 0.35 and stays on its own row. SPARC distances of method 1 assume H0 = 73, so the rotation shortfall sits next to the local ladder. That is a coupling already in the catalog notes. It is not a refit.

Big-bang nucleosynthesis splits inside one chain. The lithium ledger residual is z = 4.00. The review's 4.4σ is a separate reading. Deuterium and helium sit inside their bars.

CKM unitarity is one relation with four readings: the abstract's ~3σ, the PDG review's about 2σ, the uncorrelated z ≈ −2.24, and the cited Δ_CKM = −1.48(53)×10^−3.

Gravity splits by regime. The SPARC outermost fraction is 1, a slow-motion galactic shortfall. The singularity row is the r → 0 test and still has no degree. The ringdown frequency is a remnant measurement. The loop coefficients are ultraviolet counterterms.

Rows that already sit inside a bar, or under a limit, are part of the same map: the muon difference 38(63)×10^−11, N_eff, A_φ, the Earth-Moon mass ratio, the Skytree redshift, the proton-lifetime limit, and the Yukawa headline. Exact h and c are the unit system.

A candidate in `prediction` is scored one bar at a time. The stored rows are comparisons with the bars those leaves were aimed at. The hub's confirmed held-out count is still 0.

## Dashboard

`python dashboard\server.py` serves a read-only view at `http://127.0.0.1:8765/`. It reads `toe.sqlite` and does not insert predictions, fit a halo, or average the Hubble bars. Stop it before a rebuild if Windows reports the database is in use.

`/audit.html` (the Audit link) shows record counts, the label mapping, cross-reference keys whose prints differ side by side, the discard log, old-vs-new residuals and the system trace. It reads `toe.sqlite`, `data/` and `reports/`. Regenerate the reports with `python tools/residuals.py` and `python tools/system_trace.py` (both reporting only; they run the engine replay against `engine/FSOT-2.1-Lean` or `FSOT_LEAN_HUB`). `python dashboard/audit.py --export DIR` writes a static copy (`audit.html` + `audit.json`) for hosting. If the engine replay stops, the dial board still starts and `/api/health` says why.

The dial field draws each published ±1σ bar as a glass column in z. A green bead is a stored leaf inside that bar. An amber bead is a recomputed miss and is not a prediction row. An empty column has no leaf. The two Hubble bars are drawn side by side in km s⁻¹ Mpc⁻¹, with the seed between them.

Galaxy disk draws one SPARC curve as two surfaces: V_obs and V_bar from equation (2) at the Υ values stored on the rows. The opening galaxy is whichever science-sample curve has the widest outermost gap. The failure degree on that view stays the outermost fraction, 1. One galaxy is not that test.

Missing pull draws that curve's quadrature remainder, sqrt(max(V_obs² − V_bar², 0)), as a bowl. Inward ticks are the missing acceleration (V_obs² − V_bar²)/r. Test particles start at V_obs. Baryons alone let them leave the measured curve. Turning on the measured g_obs holds them, which restates the stored curve. No halo is fit and nothing is written to prediction.

The blue curve on the galaxy disk is a frozen lognormal Φ(g_bar), with its numbers fixed on the even half of the science-sample names. The odd half is the check. That check does not put the outermost points inside the tabulated errors, and the curve is not a prediction.

`dial_log.md` is the recurring record of tries, results, and the boundary that closes each one. Read it before fitting another galaxy function or rescoring a leaf.

## Outside theories (report-only)

`data/external_theories/` holds 121 numeric predictions stated by 23 public GitHub theory-of-everything/unification repos and two papers, with the printed text, a short quote, a commit-pinned permalink, the license and the input/fit/circular flag; no z and no code is stored. `python -m toedata.external` scores them live against the current measurements and writes `reports/external_theories.md` and `.json`. The rule (approved by Damian on 2026-12-09): fitted, circular or formula-searched predictions cannot count as verified, but a miss beyond 3σ still counts as falsified. Details, side choice and rounding are in `docs/EXTERNAL_THEORIES.md`.

## FSOT refinement candidates (report-only)

`python -m fsot_refine` writes `reports/fsot_refine.md` and `.json`: published pieces (exact CKM parametrisation, NuFIT's Δm²3ℓ definition, BBN η dependence, W/Z width scheme) added one at a time to the pinned engine's output and scored against the active dial rows. Every candidate is a proposal awaiting Damian's review; nothing there changes the engine, `lean_more.py`, a freeze, a rule, a gate, a tolerance or a stored prediction.

Prediction-mapping choices (for example the Δm²3ℓ leaf read as Δm²32 + Δm²21, approved by Damian on 2026-12-09) are recorded in `docs/PREDICTION_MAPPING.md`. DESI DR2 Table V w_a rows are in the ledger (ids 5556–5573, `tools/ledger_desi_wa.py`, label-mapping rows 42–43, approved 2026-12-09 3:45 PM EST), every combination side by side, none a dial, w_a in no total. The correction-light measurements (TDCOSMO 2025, H0LiCOW XIII, MCP XIII, GW170817, GWTC-3, Howk 2012, Molaro 2024 and the neutron-decay |Vud| of PDG review 67) are ledger rows 5574–5584 (`tools/ledger_correction_light.py`, label-mapping rows 34–41), with use_for_dial 0; `reports/fsot_refine.md` scores FSOT against them.

## FSOT data map (report-only)

`python -m fsot_audit` writes `reports/fsot_data_map.md` and `.json`: the 36-leaf scorecard with the engine terms each leaf uses, a term-by-term ablation of the pinned engine (each constant ×1.01, ×0.99, set to 1 and to 0 in a throwaway copy; the engine file is never edited), the relations FSOT does not get to choose (BBN from its η, Ω_m·h², CKM unitarity), patterns in the misses, a requirements list with citations, and a numerology audit with look-elsewhere counts and the post-hoc history from `vendor/fsot-lean-history/`. Analysis only; proposals are marked and nothing is applied.

## Data sources

`docs/DATA_SOURCES.md` lists every dataset and document toe-data uses: the committed copies in `vendor/` with their sha256, every source the report modules and the ledger cite (DOI, arXiv, whether the printed text is kept, stored or reference-only), and the fetch log `vendor/references/fetch_log.jsonl` (url, HTTP status, bytes, sha256, fetch time, licence seen). `python3 tools/fetch_sources.py <scratch dir>` re-fetches (network); `python3 tools/data_sources.py` rebuilds the index offline and `--check` fails CI when a cited source has neither a stored copy nor a reference. Standing rule (Damian, Dec 9, 2026, 4:55 PM EST): data fetched and used is stored with citation, URL, retrieval steps and checksum; committed when size and licence allow, otherwise referenced, never dropped.

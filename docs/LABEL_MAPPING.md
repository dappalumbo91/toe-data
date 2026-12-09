# Uncertainty label mapping

**Status: Approved by Damian on Dec 9, 2026** (rows 34–43 at 3:45 PM EST, the standard mappings for the DESI w_a rows and the correction-light sources; rows 1–31 at 11:54 AM EST; the `uncertainty at CL = 95%` label for row 20 and row 32 at 12:02 PM EST). The machine-readable copy is `data/label_mapping.jsonl`; `tools/apply_labels.py` writes it into `unc_label_pgi`, and the tests check every ledger measurement and record against it. The original label stays in `unc_label_source`. A blank mapped label means the row is left unmapped on purpose.

## Allowed labels

PGI's 22 labels (procedural-generated-intelligence@4e962a9 `pgi/corpus/measured.py` UNCERTAINTY_KINDS), plus one toe-data-only label added by Damian on Dec 9, 2026: `uncertainty at CL = 95%`. The PGI repo is not changed.

## Approved decisions

| row | scope | source label | applies to | mapped label | decision |
|---|---|---|---|---|---|
| 1 | measurement | exact | codata-2022 (value_exact_status=ok) | exact | approved as proposed |
| 2 | measurement | exact | codata-2022 (value_exact_status=printed_truncated) | exact, printed truncated | approved as proposed |
| 3 | measurement | 1sigma | codata-2022 | standard uncertainty | approved as proposed |
| 4 | measurement | 1sigma | nufit-6.1 | 68% interval | approved as proposed |
| 5 | measurement | 1sigma | desi-dr2 | standard uncertainty | approved as proposed |
| 6 | measurement | 1sigma | pdg-2026 | standard uncertainty | approved as proposed |
| 7 | measurement | 1sigma | pdg-ckm-2026 | standard uncertainty | approved as proposed |
| 8 | measurement | 1sigma | planck-2018 | 68% interval | maps to 68% interval like the other Planck rows |
| 9 | measurement | 1sigma | fixsen-2009 | uncertainty as printed, level not stated | approved as proposed |
| 10 | measurement | 1sigma | muon-g2-2025 | uncertainty as printed, level not stated | approved as proposed |
| 11 | measurement | 1sigma | takamoto-2020, bothwell-2022 | uncertainty as printed, level not stated | approved as proposed |
| 12 | measurement | 1sigma | llr-2026 | standard uncertainty | standard uncertainty (Damian) |
| 13 | measurement | 1sigma | sparc | (unmapped) | left unmapped: random error only, systematics excluded; source label kept |
| 14 | measurement | 1sigma | pantheon | (unmapped) | left unmapped: covariance diagonal; source label kept |
| 15 | measurement | 68pct | planck-2018 | 68% interval | approved as proposed |
| 16 | measurement | 68pct | h0dn-2026 | standard uncertainty | standard uncertainty (Damian) |
| 17 | measurement | 90pct | gw150914 | 90% credible interval | approved as proposed |
| 18 | measurement | 90pct | carullo-2019 | 90% credible interval | approved as proposed |
| 19 | measurement | 90pct | sk-proton-2020, sk-proton-2024, sk-proton-2026 (limit=True) | uncertainty at CL = 90% | limit: uncertainty at the stated CL; limit_kind kept |
| 20 | measurement | 95pct | planck-2018, lee-2020 (limit=True) | uncertainty at CL = 95% | limit at 95% CL: Damian added the toe-data label 'uncertainty at CL = 95%' (not a PGI label; PGI is unchanged); limit_kind kept |
| 21 | measurement | 95pct | planck-2018 (limit=False) | 95% interval | approved as proposed |
| 22 | measurement | as_published | pdg-2024 | asymmetric standard uncertainty | asymmetric standard uncertainty (Damian) |
| 23 | measurement | pdg_mc | pdg-2026-mc | asymmetric standard uncertainty | asymmetric standard uncertainty (Damian) |
| 24 | table | (none) | pdg_particle | asymmetric standard uncertainty | asymmetric standard uncertainty (Damian); applies to the whole table, which has no label column |
| 25 | fsot-coffee | SD | all rows | (unmapped) | left unmapped: sample spread |
| 26 | fsot-coffee | SE | all rows | standard uncertainty | approved as proposed |
| 27 | fsot-coffee | range | all rows | (unmapped) | left unmapped: range |
| 28 | fsot-coffee | none | all rows (unc_text_blank=True) | no uncertainty printed | approved as proposed |
| 29 | fsot-coffee | none | all rows (unc_text_blank=False) | (unmapped) | left unmapped: type none but uncertainty text present |
| 30 | fsot-coffee |  | all rows (unc_text_blank=True) | no uncertainty printed | no uncertainty printed only where the uncertainty text is also blank; otherwise unmapped |
| 30 | fsot-coffee |  | all rows (unc_text_blank=False) | (unmapped) | no uncertainty printed only where the uncertainty text is also blank; otherwise unmapped |
| 31 | fsot-coffee | +/- (type not stated) | all rows | uncertainty as printed, level not stated | approved as proposed |
| 32 | record | 68% intervals as printed (minus, plus) | FSOT-2.1-Cpp | 68% interval | Cpp CPL (w0, w_a) file header wording; PGI's 68% interval covers asymmetric 68% intervals |
| 33 | measurement | 90pct | pdg-2026 | uncertainty at CL = 90% | PDG 2026 quark summary table prints the light-quark masses m_u, m_d, m_s at 2 GeV with "CL = 90%"; existing label uncertainty at CL = 90% (Damian, Dec 9, 2026 13:17) |
| 34 | measurement | 68pct | tdcosmo-2025 | 68% interval | medians with 16th and 84th percentiles, as printed (TDCOSMO 2025 table notes); standard mapping (Damian, Dec 9, 2026, 3:45 PM EST) |
| 35 | measurement | 68pct | h0licow-xiii-2020 | 68% interval | medians with 16th and 84th percentiles, as printed (H0LiCOW XIII); standard mapping (Damian, Dec 9, 2026, 3:45 PM EST) |
| 36 | measurement | 68pct | mcp-2020 | 68% interval | posterior median and 1σ confidence interval (16th to 84th percentile), as printed (MCP XIII); standard mapping (Damian, Dec 9, 2026, 3:45 PM EST) |
| 37 | measurement | 68.3pct_credible | gw170817-h0-2017 | 68.3% credible interval | maximum a posteriori and minimal 68.3% credible interval, as printed (GW170817 siren paper); existing PGI label (Damian, Dec 9, 2026, 3:45 PM EST) |
| 38 | measurement | 68pct_credible | gwtc3-cosmo-2023 | 68% interval | '68% credible interval' as printed in the GWTC-3 cosmology abstract; the second GWTC-3 value takes the same label as the abstract's preceding value; standard mapping (Damian, Dec 9, 2026, 3:45 PM EST) |
| 39 | measurement | 1sigma | howk-2012 | standard uncertainty | 'All uncertainties are 1σ' (Howk et al. 2012 figure caption); standard mapping (Damian, Dec 9, 2026, 3:45 PM EST) |
| 40 | measurement | unlabeled | molaro-2024 | uncertainty as printed, level not stated | eq. (4) prints (±0.12) with no level; standard mapping for a level not stated (Damian, Dec 9, 2026, 3:45 PM EST) |
| 41 | measurement | TOT | pdg-2026 | standard uncertainty | PDG 2026 review 67 eqs. (67.7)-(67.8) print the total uncertainty as 'TOT'; PDG errors are standard uncertainties. Scoped by its own source label TOT, so it cannot match row 6, which is scoped to label 1sigma (Damian, Dec 9, 2026, 3:45 PM EST) |
| 42 | measurement | 68pct | desi-dr2 (two-sided rows) | 68% interval | DESI DR2 Table V caption: 'marginalized posterior means and 68% credible intervals' (two-sided rows); same as row 32 for the Cpp CPL w0/w_a file. Kept side by side; none is a w_a dial (Damian, Dec 9, 2026, 3:45 PM EST) |
| 43 | measurement | 68pct | desi-dr2 (limit rows) | (unmapped) | DESI DR2 Table V '68% upper limits' (limit_kind upper): bounds, not uncertainties; left unmapped like rows 19-21, source label and limit_kind kept (Damian, Dec 9, 2026, 3:45 PM EST) |

Records imported from procedural-generated-intelligence already carry PGI labels, so their mapped label is the same label. Records with no label wording in their source (most FSOT-2.1-Cpp rows, whose files give sigma columns only; all SolCascade and FSOT-2.1-Lean rows) stay unmapped.

**Li-7 lower bound (approved by Damian, 2026-12-09, 3:33 PM EST).** Ledger row #5555 (`Li7_H`, variant `pdg_2026_lower_bound`, `limit_kind = lower`) stores PDG 2026 review 24 eq. (24.4) as a lower bound, per the review's own text: "Strictly speaking, the inferred primordial 7Li abundance should be regarded as a lower bound rather than a direct measurement." Its source label is `1sigma` from `pdg-2026`, so row 6 (no `when` condition) already maps it to `standard uncertainty`; no new mapping row was needed, and a second pdg-2026/1sigma row with `when: {limit: true}` would make two rows match. The two-sided row #422 is kept. At 3:45 PM EST Damian approved making #5555 the Li-7 dial bar (`use_for_dial` 1; #422 is now 0) and scoring FSOT's Li-7 against it one-sided.

**Standard mappings for the new sources (approved by Damian, 2026-12-09, 3:45 PM EST).** Rows 34–43 map each new source's own label the standard way: 68pct → `68% interval` for TDCOSMO 2025, H0LiCOW XIII, the Megamaser Cosmology Project and DESI DR2 Table V (two-sided rows); `68.3pct_credible` → `68.3% credible interval` (GW170817); `68pct_credible` → `68% interval` (GWTC-3); `1sigma` → `standard uncertainty` (Howk 2012); no printed level → `uncertainty as printed, level not stated` (Molaro 2024); PDG's `TOT` → `standard uncertainty` (row 41, scoped by its own label `TOT` and by source, so it cannot match row 6, which is scoped to label `1sigma`). The DESI "68% upper limit" rows stay unmapped (row 43), like rows 19–21. The ledger rows are written by `tools/ledger_desi_wa.py` and `tools/ledger_correction_light.py`; the source's own label stays in `unc_label_source`.

## Proposal as reviewed (unchanged text below)


Prepared 2026-12-09. Nothing below is applied. In toe-data every record keeps its source's original label in `unc_label_source`, and `unc_label_pgi` stays empty until you approve this table.

Target vocabulary: the 22 labels in PGI `pgi/corpus/measured.py` `UNCERTAINTY_KINDS` (pgi-0.189). No new label is proposed. Where nothing fits cleanly, the row says **NO CLEAN MATCH** and stays unmapped until you rule.

"PGI precedent" means the label PGI already uses for the same publication.

## A. toe-data `measurement.confidence` (7 labels, 5,554 rows)

toe-data does not define these labels in a glossary. The definitions below come from how `build_db.py` and `experiments.py` assign them, and from the stored `uncertainty_text`. The label `1sigma` covers sources that describe their errors in different ways, so the proposal goes one source at a time.

| # | toe-data label | Source (rows) | What the source states | Proposed PGI label | Justification |
|---|---|---|---|---|---|
| 1 | `exact` | CODATA 2022, not truncated (19) | NIST allascii prints "(exact)" | `exact` | Same meaning; PGI precedent (Mohr: `exact`) |
| 2 | `exact` | CODATA 2022, printed with "..." (62) | "(exact)", digits truncated with "..." | `exact, printed truncated` | PGI precedent for the same CODATA rows |
| 3 | `1sigma` | CODATA 2022 (274) | NIST "Uncertainty" column, the CODATA standard uncertainty | `standard uncertainty` | PGI precedent (Mohr: 57 rows) |
| 4 | `1sigma` | NuFIT 6.0 (24, asymmetric) | Table prints "bfp ±1σ" | `68% interval` | PGI precedent (NuFIT: 15 rows `68% interval`) |
| 5 | `1sigma` | DESI DR2 Table IV (13) | ± errors on distance ratios | `standard uncertainty` | PGI precedent (DESI: 19 rows `standard uncertainty`; its 8 `68% interval` rows are w0/wa limits) |
| 6 | `1sigma` | PDG 2024: D/H, Y_p, 7Li/H, τ_n, σ0_had (5) | PDG review ± errors | `standard uncertainty` | PGI precedent (PDG: 90 rows) |
| 7 | `1sigma` | PDG CKM 2024 magnitudes (9) | ± errors, PDG CKM review | `standard uncertainty` | Same as row 6 |
| 8 | `1sigma` | Planck 2018: A_φ, σ8 Ω_m^0.25 (2) | Planck prints 68% limits | `68% interval` | PGI precedent (Planck: 16 rows). **Review:** toe-data stored these 2 as `1sigma` but Planck's other rows as `68pct` |
| 9 | `1sigma` | Fixsen 2009 T_CMB (1) | "2.72548 ± 0.00057 K", level not printed | `uncertainty as printed, level not stated` | PGI precedent (Fixsen) |
| 10 | `1sigma` | Muon g-2 2025 experiment + SM (3) | Concise "(14.5)", "(148)", "(62)" notation | `uncertainty as printed, level not stated` | PGI precedent (Muon g-2: 2 rows) |
| 11 | `1sigma` | Takamoto 2020 (1), Bothwell 2022 (1) | ± / concise, level not printed | `uncertainty as printed, level not stated` | PGI precedent for both |
| 12 | `1sigma` | LLR 2026, Ke et al. (3) | "(0.900 ± 3.183) × 10^-14" | `uncertainty as printed, level not stated` | No PGI precedent. Conservative choice; switch to `standard uncertainty` if the paper states 1σ (not checked) |
| 13 | `1sigma` | SPARC e_Vobs (3,391) | MRT Note (1): "Random error due to non-circular motions and/or kinematic asymmetries. It does not include systematic uncertainties due to inclination corrections." | `uncertainty as printed, level not stated` | **Partial match.** Level not stated, and the source says systematics are excluded. Keep the note verbatim |
| 14 | `1sigma` | Pantheon+SH0ES `MU_SH0ES_ERR_DIAG` (1,701) | Column name: diagonal error of the distance modulus; full covariance in a separate file | **NO CLEAN MATCH** | Square root of the covariance diagonal, not the full uncertainty. Nearest is `uncertainty as printed, level not stated`. Your call |
| 15 | `68pct` | Planck 2018 (11 symmetric, 1 asymmetric) | Planck "68% limits" | `68% interval` | PGI precedent |
| 16 | `68pct` | H0DN 2026 (3) | ± errors on H0 | `68% interval` | Keeps toe-data's own reading. No PGI precedent. If the paper says "1σ", `standard uncertainty` is the alternative |
| 17 | `90pct` | GW150914 parameters, Abbott 2016 (6) | "90% credible interval" (printed in uncertainty_text) | `90% credible interval` | PGI precedent (Abbott: 9 rows) |
| 18 | `90pct` | Carullo 2019 ringdown (4) | 90% credible | `90% credible interval` | Same as row 17 |
| 19 | `90pct` | Super-K proton-decay lower limits (6) | "90% CL lower limit" | **NO CLEAN MATCH (limit)** | These are bounds, not uncertainties. PGI stores bounds as `Bound` records with no uncertainty label. Proposal: no label, keep `limit_kind` + "90% CL" text. `uncertainty at CL = 90%` would be the label alternative |
| 20 | `95pct` | Planck Σm_ν < 0.12 eV, r < 0.06 (2); Lee 2020 \|α\| < 1 (1) | "95% upper limit" / "95% CL" | **NO CLEAN MATCH (limit)** | As row 19 |
| 21 | `95pct` | Planck Y_p 0.239 +0.024 −0.025 (95% CL) (1) | Asymmetric, 95% CL | `95% interval` | PGI precedent (Planck: 1 row `95% interval`) |
| 22 | `as_published` | PDG 2024 MS-bar m_u, m_d, m_s at 2 GeV (3) | Asymmetric "+0.49 −0.26 MeV", printed as-is | `asymmetric, level not stated` | Keeps toe-data's deliberate "as published" choice. `asymmetric standard uncertainty` is the alternative (PGI uses it for 13 PDG rows) |
| 23 | `pdg_mc` | PDG 2024 Monte Carlo mass/width table, c b t W Z H τ (7) | File header: "positive error", "negative error" columns | `asymmetric standard uncertainty` | Two-sided error columns. The file does not state a level, so `asymmetric, level not stated` is the stricter alternative. Your call |
| 24 | (no label column) | `pdg_particle` table (231) | Same file and columns as row 23 | Same decision as row 23 | Table has no label today. The same ruling would be applied |

## B. fsot-coffee `uncertainty_type` (ALL_MEASUREMENTS.csv, 3,324 rows)

Definitions come from `03_green_bean_chemistry/README.md` and `sources/SOURCING_RULES.md` rule 6.

| # | coffee label | Rows | Source definition | Proposed PGI label | Justification |
|---|---|---|---|---|---|
| 25 | `SD` | 488 | "standard deviation: typical scatter of individual samples" | **NO CLEAN MATCH** | An SD describes sample scatter, not the uncertainty of the reported value. No PGI label means "sample standard deviation". Nearest is `uncertainty as printed, level not stated`, which would hide that it is an SD. Your call |
| 26 | `SE` | 7 | "standard error: how sure we are of the average" | `standard uncertainty` | A standard error of the mean is a standard uncertainty of the stated mean |
| 27 | `range` | 367 (293 with text, 74 blank) | "lowest and highest seen"; ranges also appear as "a-b" in value | **NO CLEAN MATCH** | `PDG estimated range` is PDG-specific and `acceptance interval` means something else. A min-max range is not an uncertainty. Your call |
| 28 | `none` (no text) | 2,121 | No uncertainty reported | `no uncertainty printed` | Same meaning |
| 29 | `none` (uncertainty text present) | 21 | Inconsistent row: type `none` but the uncertainty cell has text | **FLAG** | Needs a row-by-row look before any label |
| 30 | `` (blank type, blank uncertainty) | 275 | Not stated. Mostly sensory panel means (BL-*) | `no uncertainty printed` | Nothing printed. Flagged so you can confirm blank means "not printed" and not "not recorded" (coffee rule 3: blank is never zero) |
| 31 | `+/- (type not stated)` | 45 | "±" printed, type not stated | `uncertainty as printed, level not stated` | Direct match |

## Summary of what needs a ruling

- **Clean, precedent-backed:** rows 1-11, 15, 17-18, 21, 26, 28, 31.
- **Proposed, but an alternative exists:** rows 12, 16, 22, 23/24, 30.
- **No clean match (left unmapped until you decide):** 13 (SPARC, partial), 14 (Pantheon diagonal), 19-20 (limits), 25 (SD), 27 (range), 29 (inconsistent rows).

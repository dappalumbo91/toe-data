# Outside theories: storage and scoring

`data/external_theories/` holds numeric predictions stated by public theory-of-everything and unification
attempts on GitHub (and two literature anchors), one file per repo (`<owner>__<repo>.jsonl`; papers are
`literature__<key>.jsonl`) and one row per stated prediction. Repos owned by dappalumbo91 are not included.
They were read through the GitHub API at a pinned commit on 2026-12-09; no code was run and no code is copied.

Each row keeps: the printed text (`value_text`, exactly as printed, including the source's own separators such
as Panta Rhei's `!`), the number read from it (`value_reading`, with `value_reading_basis` saying how; the
exact value is `parse_printed(value_reading)`), a short quote and its commit-pinned permalink, the commit sha
(`origin.commit`), the license as reported by GitHub, the paper DOI or arXiv link where one exists, the
genuineness flag (`output_claimed`, `conditional`, `selected_relation`, `fit`, `input`) with its basis, any
survey flags (internal inconsistencies, mislabelled references, print/formula mismatches), the unit conversion
(an exact factor, e.g. `1/1000` for MeV → GeV, `100` for h → H0), and the measurement rows it is compared with
(`compares_to`). No z value and no classification is stored.

## Scoring rule (approved by Damian on 2026-12-09)

`python -m toedata.external` scores every row live against the current measurement rows (ledger `measurement`
rows and records with role `measured`, `measured_reference` or `bound`) and writes
`reports/external_theories.md` and `.json`; `--check` fails if they are stale.

- z = (prediction − measured) / σ, where σ is the measured uncertainty on the side facing the prediction (plus
  side when the prediction is above the center, minus side when below).
- Uncertainties are never combined: not with the theory's own band, not statistical with systematic, not across
  measurements. Each keeps its printed label in the report.
- |z| ≤ 1 verified_1sigma; |z| ≤ 2 verified_2sigma; 2 < |z| ≤ 3 tension_2to3sigma; |z| > 3 falsified.
  Limits: within_upper_limit / above_upper_limit.
- **Fitted, circular or formula-searched predictions (`fit`, `input`, `selected_relation`) cannot count as
  verified, but a miss beyond 3σ still counts as falsified.** They are reported as not_testable_circular unless
  falsified. (Approved by Damian on 2026-12-09.)
- When half a unit of the print's last decimal digit exceeds σ, the print cannot resolve the measurement: the
  row is falsified if even the nearest point of the print interval is beyond 3σ, else
  not_testable_print_precision. Integers and exact fractions are read as exact claims.
- When several measurements are compared (e.g. Planck vs SH0ES H0, the DESI DR2 combinations, S8 surveys),
  each is scored and listed side by side; none is averaged or chosen over another. The headline class is the one
  against the first listed measurement.

Rounding: z is computed and classified as an exact rational (`fractions.Fraction`) from the exact printed
values, so a z of exactly 1, 2 or 3 falls in the lower class. The report shows z rounded half-to-even to 4
decimals, for display only.

This rule applies to outside theories only. It adds no gate, tolerance or freeze to the FSOT ledger and does not
change how `prediction` rows are admitted.

# Guarded symbolic regression: pilot on FRB 20201124A (FAST)

REPORT-ONLY / HYPOTHESIS TEST awaiting Damian's review. Touches no ledger, rule, gate, tolerance, score, label mapping or freeze.

## Summary

We let a free equation-finding program (PySR) search the 1,863 FAST bursts from FRB 20201124A (Xu et al. 2022, Nature 609, 685) for formulas, with six guards fixed in advance so it cannot turn into a numerology machine: unit checks, a simplicity penalty, held-out days, shuffled and synthetic null data, a settings file locked by its hash before the run, and no language model judging anything.

- **What survived:** the fluence_shape formula (1 of 3 targets).
- **Fluence shape:** the selected formula for the number of bursts per 0.1 dex of fluence is `sqrt(exp(F * -0.24430421077472073) * 4508.153491937312) + 0.2419988731157413`. In plain words: the count per decade of fluence is nearly flat just above the completeness limit and falls to half by about 5.8 Jy ms, then keeps dropping exponentially, so bursts run out above a few Jy ms. It beats the best power law on the held-out days by 0.188 nats per burst; none of the 199 power-law null data sets did as well (p = 0.005, Holm 0.015). It survives: the burst sizes have a scale (a cut-off), they are not scale-free.
- **Waits inside an opening (< 1 s):** the locked selection rule picked a plain constant from 132 training waits, i.e. no law. Some bigger formulas on the search's shortlist did a little better on the held-out days, but they are not counted (see below). The power check shows why this is not a 'no': a planted law as weak as frb_flow's ρ ≈ 0.24 link was also missed with this few waits, while a strong one was found.
- **Quiet time between openings (≥ 1 s):** a plain constant again from 1251 training waits: nothing about the last burst or the opening that just ended predicts how long the source stays quiet. This matches frb_flow's 'no memory across the long gaps'.
  The power check here found 2 of 2 planted laws (shares 0.5, 0.06), so with 1251 waits a real link of even the weak size would have shown up.
- **Locked settings:** `symreg/configs/pilot_fast_v1.json`, sha256 `b58702734b89c0d1bb8613422aa0b85f30c1ffd9d4295158abdd2f20919ae05d` (locked 2026-12-09 5:23 PM EST, committed and pushed before the first real run). Data tables hash `2614d8aa338de04da638d42ccd75860b8c7125ddd366c05d90b31fea27014aae`.

## How to read the numbers

- **Held-out skill (waits):** how much of the scatter in log(wait) on the held-out days the formula explains beyond a constant typical wait. 0 = no better, 1 = perfect. Training used the first 60% of observing days only.
- **Held-out skill (fluence shape):** how much more likely the held-out bursts are under the formula than under the best power law, in nats per burst (> 0 = better than a power law).
- **Day-CV:** the same formula with its constants refitted on 4 of 5 blocks of days and scored on the fifth.
- **Null p:** the identical search was rerun on data where any real link was destroyed (waits shuffled within each day, or replaced by random waits; fluences drawn from a power law). p is the share of those runs that did at least as well as the real data. Holm corrects for testing three targets.
- **MDL-BIC:** how the one answer per run is chosen from the shortlist (training data only): misfit + cost of each fitted constant + cost of writing the formula down. A bigger formula has to pay for its extra pieces.

## Results

| target | selected formula | train / test | held-out skill | day-CV mean | null p (shuffled / synthetic) | Holm p | verdict |
|---|---|---|---|---|---|---|---|
| wait_inside | `0.045983545852187946` | 132 / 45 | 0.0000 | n/a | 1.000 / 1.000 | 1.000 | does not survive (the search's answer was a plain constant (no law); no held-out gain; no day-CV gain; does not beat the null) |
| wait_between | `80.21746451726565` | 1251 / 390 | 0.0000 | n/a | 1.000 / 1.000 | 1.000 | does not survive (the search's answer was a plain constant (no law); no held-out gain; no day-CV gain; does not beat the null) |
| fluence_shape | `sqrt(exp(F * -0.24430421077472073) * 4508.153491937312) + 0.2419988731157413` | 35 / 434 | 0.1882 | 0.1719 | n/a / 0.005 | 0.015 | **survives** |

Null runs per target: wait_inside 199 (perm 149, synth 50), wait_between 199 (perm 149, synth 50), fluence_shape 199 (synth 199). Share of null runs whose answer was a plain constant: wait_inside 1.00, wait_between 1.00, fluence_shape 0.01.

Fluence shape details: training power-law index a = 1.290 (dN/dF ∝ F^-a); formula peak 0.053 Jy ms = 1.00× the 53 mJy ms completeness limit; day-CV gains 0.146, 0.164, 0.175, 0.178, 0.196 nats per burst. Null held-out gains: median -0.0104, 95th percentile 0.0013.

## The search's shortlist (Pareto front) on the real data

Every formula below passed the unit check. Only the lowest MDL-BIC one is the answer; the held-out column for the others is shown for transparency and is **not** a finding, because picking the best of these by their held-out score would be choosing after seeing the test data (the nulls were not run that way).

**wait_inside**

| size | formula | MDL-BIC | held-out skill |
|---|---|---|---|
| 1 | `0.045983545852187946` ← answer | -32.5 | 0.0000 |
| 3 | `W_prev + 0.03827971114534196` | -24.5 | 0.0500 |
| 5 | `(F_next * 0.00406820453387079) + 0.039841308897717684` | -12.4 | 0.0208 |
| 6 | `sqrt(sqrt(sqrt(F_prev)) * 0.002394939658090594)` | -14.4 | 0.0530 |
| 7 | `((F_next * F_prev) * 0.002085661413897052) + 0.040763856293261805` | -5.6 | -0.0273 |
| 8 | `(sqrt(F_next * F_prev) * 0.011065302373161747) + 0.0347063002037943` | -4.0 | 0.0328 |
| 9 | `(sqrt(sqrt(F_next * F_prev)) * 0.02459946817288966) + 0.024248587376586545` | 0.8 | 0.0700 |
| 11 | `(sqrt(sqrt(F_next * F_prev) + 0.04148375466427093) * 0.025431771232568578) + 0.022766921007341904` | 15.9 | 0.0667 |
| 13 | `(((F_prev * -0.12714146283626546) + sqrt(sqrt(F_next) * F_prev)) * 0.021390777150634074) + 0.030211062645681436` | 25.7 | 0.0654 |
| 14 | `(sqrt(F_prev * F_next) * (((W_prev * F_next) * -0.09864952613595879) + 0.016285278376579393)) + 0.03246173385869924` | 30.4 | 0.0231 |

**wait_between**

| size | formula | MDL-BIC | held-out skill |
|---|---|---|---|
| 1 | `80.21746451726565` ← answer | 719.9 | 0.0000 |
| 3 | `W_next + 80.20974099672964` | 730.7 | -0.0000 |
| 5 | `(W_next * 1624.836612770896) + 68.27335078118999` | 745.1 | 0.0005 |
| 7 | `square((sqrt(W_next) * 14.827810941990105) + 7.713829341823391)` | 755.9 | 0.0013 |
| 11 | `((sqrt(W_next) + square(W_next * 6.79703616241639)) * 241.81783087387973) + 59.129232598523764` | 784.7 | 0.0002 |
| 12 | `(sqrt(square(square(W_next) * 322.18761455686337) + W_next) * 241.81783087387973) + 59.129232598523764` | 789.9 | 0.0008 |
| 14 | `((square(square(1.4374842190063084 * W_next) * 322.18761455686337) + sqrt(W_next)) * 241.81783087387973) + 59.129232598523764` | 807.7 | 0.0011 |

**fluence_shape**

| size | formula | MDL-BIC | held-out skill |
|---|---|---|---|
| 1 | `39.08571345458786` | 1269.1 | -0.2152 |
| 5 | `(1.6825342801478471 / F) + 33.33272099544646` | 1225.8 | -0.1900 |
| 7 | `((3.32531022387058 / F) + 30.10637666312235) * 1.032047850442632` | 1217.7 | -0.1830 |
| 8 | `(exp(F * -0.2490980150526662) * 62.891823147931284) + 5.3555042693093435` | 464.7 | 0.1391 |
| 9 | `sqrt(exp(F * -0.24430421077472073) * 4508.153491937312) + 0.2419988731157413` ← answer | 311.6 | 0.1882 |

## Power check: can the pipeline find a law that is really there?

A relief-valve law (wait = constant × input × random scatter) was planted in the real inputs at two strengths, then the same locked pipeline was run. 'share' is the part of the log-wait scatter the planted law carries; 0.06 is about the size of the ρ ≈ 0.24 link frb_flow measured.

| target | planted | share | found | held-out skill | p vs the real nulls |
|---|---|---|---|---|---|
| wait_inside | wait = c * F_prev * scatter | 0.5 | `F_prev * 0.07418857732750568` | 0.5424 | 0.005 |
| wait_inside | wait = c * F_prev * scatter | 0.06 | `0.04453355241800432` | 0.0000 | 1.000 |
| wait_between | wait = c * E_open * scatter | 0.5 | `E_open * 110.69111703148711` | 0.4795 | 0.005 |
| wait_between | wait = c * E_open * scatter | 0.06 | `E_open * 94.84357203173803` | 0.0163 | 0.005 |

## Comparison with the engineering analogues

The signatures each analogue predicts were written into the locked config before the run (`analogue_signatures`).

- **wait_inside:** agrees with choked_flow (no surviving dependence of the wait on burst size); disagrees with relief_valve (wait ~ F); stick_slip_time_predictable; stick_slip_slip_predictable.
- **wait_between:** agrees with memoryless_trigger (quiet time does not depend on what came before); disagrees with relief_valve refilling one reservoir (quiet time would grow with E_open).
- **fluence_shape:** agrees with a size limit: roughly flat per decade of fluence, then a fall-off above a few Jy ms. That rules out a pure power law (self_organised_criticality with no size limit) and fits a release with a capped capacity (relief valve with a finite reservoir); a finite-size stick-slip system (tapered Gutenberg-Richter law) gives the same shape, so the two are not told apart here; disagrees with self_organised_criticality without a size limit (pure power law); relief_valve with a single fixed threshold, as far as it predicts a peak inside the range (the selected formula has none).

Put together: (1) burst sizes have a cut-off scale of a few Jy ms, so the source is not scale-free; that argues against pure earthquake-style criticality and fits a release with limited capacity, but a finite-size stick-slip system looks the same, so it does not single out the relief valve. (2) Between openings the quiet time is unpredictable from anything before it, and the power check says a link even as weak as ρ ≈ 0.24 would have been caught: whatever opens the gate is not a reservoir refilling to a set level. (3) Inside an opening the data (177 waits) are too few for this strict method to confirm or rule out the size-wait link frb_flow saw; the next step there is more repeater data (e.g. FAST's FRB 20121102A burst list), not a looser rule.

## Next: the repeated-miss patterns (reports/fsot_data_map.md)

The guards (lock, unit check, MDL-BIC, held-out split, nulls, power check) are generic and reusable. Pointing them at the data map's miss tables needs three things first, in a new locked config: (1) a table builder for residuals with each source's own uncertainty, scored with a chi-square loss rather than log-scatter; (2) held-out by whole domain or probe class (e.g. learn on BAO and CMB rows, predict lensing, masers and sirens), with nulls that shuffle residuals across rows; (3) sourced inputs per row (redshift, scale, probe type), since the miss tables do not carry them yet. Those tables are small (about 14 H0 rows, 36 leaves, 56 outside-theory quantities), so the power check will matter: with this few points only a strong law can be found.

## What this does not do

- It does not touch FSOT's scored predictions, the ledger, any rule, gate, tolerance, label mapping or freeze.
- No FSOT constant was offered to the search; nothing here is evidence for or against a specific FSOT number.
- The unit check lets constants carry units (PySR's default), so it blocks adding unlike quantities and putting quantities with units inside exp/log, but it cannot block a single constant × power-law product.
- The earlier frb_flow pass had already looked at this table, so the lock protects the search settings, not true blindness.

## Config versions

- `pilot_fast_v1.json`: sha256 `b58702734b89c0d1bb8613422aa0b85f30c1ffd9d4295158abdd2f20919ae05d`, locked 2026-12-09 5:23 PM EST, before the first run on the real FAST table; reason: first version of the pilot, approved by Damian 2026-12-09 5:08 PM EST
- `resid_v2.json`: sha256 `792c02d1672d3d97fde59ce8f6d07579d4013ea2acb4aa24881a7438bc7964b9`, locked 2026-12-09 6:14 PM EST, before any search on the real residual tables; reason: v2: residual tables with per-row sourced inputs, held-out by domain/probe class/theory, approved by Damian 2026-12-09 6:05 PM EST

## Reproduce

See `symreg/README.md`. Software: SymbolicRegression.jl 2.7.2, julia 1.13.4, pysr 2.7.3, python 3.13.5. Data: `vendor/fast-frb20201124a/` (Xu et al. 2022, doi:10.1038/s41586-022-05071-8; figshare doi:10.6084/m9.figshare.19688818, CC BY 4.0; download steps and checksums in its SOURCES.md). No new data were fetched for this pilot.

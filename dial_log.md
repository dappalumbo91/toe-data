# Dial log

Recurring record of what was tried on the ledger, what it did, and the boundary that stops a repeat. Read this before fitting another galaxy function or rescoring a leaf. Append a dated entry. Do not reopen a closed entry with the same expression, the same split, or the same columns.

A pass on a dial bar is |z| ≤ 1 on the named measurement. A pass on SPARC is every scored outermost science-sample point inside the tabulated V_obs error, with no new knob per galaxy. Held-out confirmed count stays 0 until a leaf is checked on a bar it was not aimed at. Nothing in this file is a `prediction` row.

An expression that lands inside |z| ≤ 1 is still not a leaf when it pastes the measured scale, or when it divides a theory quote that is not a seed. Log that boundary. Do not store it.

## How to add an entry

Copy the block below to the top of the entries, above the older ones. Status is `closed` when the same try must not be run again, `partial` when one piece worked and the rest set the boundary, `open` when it has not been tried.

```
### YYYY-MM-DD — short name
- Status:
- Tried:
- Result:
- Boundary:
- Do not:
```

## Entries

### 2026-12-08 — named integers 1, 2, 3, and 6
- Status: closed for these four integers on the working abundance leaves and on exponents 4 and 6. None adopted.
- Tried: A seed in the engine is one of π, e, φ, γ, and Catalan's constant, or a named composite built only from those. An integer is a count written in an expression. The counts already standing in stored leaves are 1, 2, 3, and 6. Each was multiplied by Y_p, by D/H, by (D/H)², by Y_p(D/H)², and by (He-3/H)(D/H). The same four integers were also placed over π^4 e^6, π^6 e^4, π^4 e^4, and π^6 e^6.
- Result: Two products land in a window, and they are the same product. 1·Y_p(D/H)² = 1.5850572×10⁻¹⁰ is the plateau hit from the previous entry, z = −0.050. 3·Y_p(D/H)² = 4.7551716×10⁻¹⁰, z = +0.049 on the Fields yield and z = +10.5 on the plateau. The integers 2 and 6 do not land. No integer over the bare exponents 4 and 6 lands in either lithium window. Counts stay 31 predictions and 11 hypotheses.
- Boundary: The yield and the plateau differ by a factor 2.95. The integer 3 is the species count in N_eff = 3 + 2·POOF·SUCTION. Multiplying the surface composition by that count lands on the yield because the gap is about 3, inside a yield uncertainty of 15%. The 3 is not a lithium branching ratio. Exponents 4 and 6 remain the deuterium powers. They are not seeds, and they do not reach lithium.
- Do not: Store 3·Y_p(D/H)². Call 3, 4, or 6 a seed. Scan further integers. Treat the species count as the factor that turns the stellar surface into the primordial yield.

### 2026-12-08 — which lithium hits are the kind that already worked
- Status: closed for compositions of the written BBN leaves to powers 0, 1, and 2, and for the shortest census hits. None adopted.
- Tried: The leaves that already land inside a dial are Y_p = θ_S sin(1) and D/H = 1/(π⁴ e⁶). The written helium-3 sibling is POOF/(π⁴ e⁴ φ²). Every product of those three, each raised to 0, 1, or 2, was evaluated on the plateau dial and on the Fields yield window. Separately, the exponent-cap-12 census was sorted by exponent sum. A hit counts as the same kind as deuterium only when the numerator is 1 and the only exponents are 4 and 6 on π and e.
- Result: One composition lands in a window. Y_p (D/H)² = 1.5850572×10⁻¹⁰, z = −0.050 on the plateau and z = −4.35 on the yield. The product with a parent-nucleus reading, (He-3/H)(D/H) = 2.8050395×10⁻¹⁰, is outside both: z = +4.02 on the plateau and z = −2.66 on the yield. (He-3/H)² = 1.2150964×10⁻¹⁰, z = −1.28 on the plateau. No composition hits the yield window. In the census, no product hits both windows. No dial hit uses only exponents 4 and 6. The shortest yield hits have exponent sum 18: POOF/(π¹¹ e⁷) = 4.7571636×10⁻¹⁰, z = +0.052 on the yield and z = +10.5 on the plateau; POOF/(π¹² e⁶) = 4.1161642×10⁻¹⁰, z = −0.839 on the yield. The shortest plateau hits have exponent sum 19: SUCTION/(π¹¹ e⁸) = 1.6765375×10⁻¹⁰, z = +0.255; POOF/(π¹² e⁷) = 1.5142522×10⁻¹⁰, z = −0.286. Each of those is one power of e or π away from a yield hit. The three numerator-1 products on π and e only are 1/(π¹¹ e¹⁰), 1/(π¹⁰ e¹¹), and 1/(π¹² e⁹), all at exponent sum 21, z = −0.190, +0.612, and −0.883 on the plateau. Counts stay 31 predictions and 11 hypotheses.
- Boundary: The plateau window and the yield window do not overlap, so one monomial cannot be both numbers. The grid spacing of this family is a factor of e or π, and the lithium problem is a factor of about 3, so neighboring cells cover the two targets. The one composition of the leaves that already worked lands on the stellar surface and misses the yield. The composition that follows the parent nucleus lands between them. Deuterium's own exponents, 4 and 6, do not reach either lithium window.
- Do not: Store Y_p (D/H)². Store POOF/(π¹¹ e⁷) or SUCTION/(π¹¹ e⁸). Treat a one-power shift between the plateau and the yield as a physical distinction. Reopen powers 0..2 of Y_p, D/H, and He-3/H.

### 2026-12-08 — seed hunt for the lithium decade
- Status: closed for three declared families. No expression was adopted. A later seed has to be unique at a lower complexity than this census, and it has to be written down before it is compared with the dial.
- Tried: Products of the irrationals already in the engine, with no coefficient other than 1 and no pasted 10⁻¹⁰. Family A is the BBN-block pattern: numerator 1, POOF, SUCTION, or θ_S, over π^a e^b φ^c, exponents 0 through 7. Seven is the highest power the block already writes. Family B is the same pattern with the cap moved to 12, declared with the census and not after a miss. Family C is the six foundational irrationals π, e, φ, γ, Catalan's constant, and ln 2, each to an integer power from −7 to +7, numerator 1. A sub-unity base shrinks the product only with a positive exponent, so the sign is free. Every family was also counted in windows of the dial's own relative half-width, ±18.75%, centered on neighboring decades.
- Result: Family A has 2044 products. None fall in (1.6 ± 0.3)×10⁻¹⁰, and none fall in the Fields window (4.72 ± 0.72)×10⁻¹⁰. The nearest is SUCTION/(π⁷ e⁷ φ⁷) = 1.5289517×10⁻⁹, z = +45.6 on the dial. Family B has 8784 products and 145 inside the dial, 136 inside the Fields window. The same-width windows hold 209, 182, 145, 103, and 64 products at 1.6×10⁻⁸, 10⁻⁹, 10⁻¹⁰, 10⁻¹¹, and 10⁻¹². The simplest dial hit is SUCTION/(π¹¹ e⁸) = 1.6765375×10⁻¹⁰, z = +0.255 on the dial and z = −4.23 on the Fields window, exponent sum 19. The closest to the center is SUCTION/(π⁸ e¹¹ φ) = 1.5995279×10⁻¹⁰, z = −0.0016, exponent sum 20, one of the 145. Family C has 11390624 products and 528 inside the dial. The neighboring windows hold 11396, 3289, 528, 15, and 0. The Fields window holds 1381. The simplest dial hit is ln2·γ⁷/(π⁷ e⁷ φ⁷) = 1.53875068×10⁻¹⁰, z = −0.204 on the dial and z = −4.42 on the Fields window, absolute exponent sum 29. Deuterium's leaf 1/(π⁴ e⁶) has exponent sum 10. Counts stay 31 predictions and 11 hypotheses.
- Boundary: Inside the powers the block already uses, these seeds do not reach 10⁻¹⁰. Past that cap, the dial window is a crowded bin, and the bin above it is more crowded. Every simple hit that lands on the plateau misses the quoted yield by about the same factor the lithium problem already is. A search this wide can sit on the center of a ±19% bar. That proximity is the count of formulas, not a derivation.
- Do not: Adopt SUCTION/(π⁸ e¹¹ φ), SUCTION/(π¹¹ e⁸), or ln2·γ⁷/(π⁷ e⁷ φ⁷). Raise the cap again. Add another irrational after seeing this count. Treat a z near 0 from this census as a leaf.

### 2026-12-08 — pure-seed BBN siblings, the freeze-out chain
- Status: closed for the neutron-lifetime leaf, for opening a helium-3 residual, and for scoring the neutron-proton gap as a dial. Lithium stays open only as a primordial abundance whose smallness is earned the way deuterium's is.
- Tried: The same BBN block already writes three pure-seed siblings beside the pasted lithium spine. `τ_n = π^7·θ_S` was scored once against the ledger dial 879.4 ± 0.6 s. `He-3/H = POOF/(π^4 e^4 φ^2)` was set next to Fields equation (24). `Δm = γ^4/|Chaos| + P_var` was set next to the CODATA MeV gap. The review's "about 1.8" stellar-depletion allowance was multiplied by the lithium dial center and set next to the Fields lithium center. No exponent was searched.
- Result: `π^7·θ_S` = 878.5928513922832 s. Against 879.4 ± 0.6 s, z = −1.345. The catalog's own target line is 878.4 ± 0.5 s, where the same leaf is z = +0.386. Helium-3 evaluates to 1.102314090701526×10⁻⁵. Equation (24) is (10.03 ± 0.90)×10⁻⁶, and the ledger says no dial exists so no residual is computed. The mass-gap leaf is 1.2933328005542 MeV against CODATA 1.29333251 ± 0.00000038 MeV, z = +0.765, on a row with `use_for_dial` = 0. The review's about-1.8 times 1.6×10⁻¹⁰ is about 2.9×10⁻¹⁰. The Fields center is 4.72×10⁻¹⁰. The two centers still differ by about 1.8×10⁻¹⁰, larger than the yield's own ±0.72×10⁻¹⁰. That 1.8 was not sharpened into a new sigma. Counts stay 31 predictions and 11 hypotheses.
- Boundary: Helium and deuterium match their observed bars and do not pass through this lifetime. The lifetime leaf tracks an older center and misses the dial the review inserts into the network. Helium-3 has no bar. The nucleon gap is not a dial. The plateau is a stellar surface the review calls a lower bound, and the depletion it still allows does not reach the quoted yield. A seed formula for lithium has to earn a primordial abundance. Fitting the surface, and searching powers until the surface or the yield appears, are the pasted scale again.
- Do not: Retune `π^7·θ_S` onto 879.4. Store the lifetime, the helium-3 leaf, or the nucleon gap. Open a helium-3 residual. Square the deuterium leaf or walk exponents to manufacture 10⁻¹⁰. Treat the about-1.8 as a measured depletion factor.

### 2026-12-08 — lithium expressions that already exist
- Status: closed for the skeleton, the tuned coefficient, PRED-005's handwritten 2.85, and the entropy-depletion factor. Open only for a closed form on the seeds that emits the abundance without a pasted 10⁻¹⁰ and without the Fields quote.
- Tried: On pin `aeb2adad`, engine `vendor/fsot_compute.py`. The catalog spine is `5.6e-10*(SUCTION+POOF)/(PI*GAMMA^2)`. The anomalies file replaces 5.6e-10 with 5.5729e-10 and says that coefficient was tuned to the observed 1.6×10⁻¹⁰. PRED-005 stores the handwritten factor 2.85 against a slogan gap of 3. `poof_factor` itself is formula 2.8 and equals 0.1534822148944508. The entropy factor is `(1 + POOF/SUCTION)*PHI` times `(1 - shadow*(POOF+SUCTION)/SUCTION)`, with shadow = POOF·sin(θ_S). One check multiplied the separate Li-7 binding leaf φ⁴ − Ω by 10⁻¹⁰ and by the same dimensionless ratio. One check divided Fields equation (25) by each factor.
- Result: The dimensionless piece `(SUCTION+POOF)/(π γ²)` is 0.28710568944016334. The spine is 1.6077918608649147×10⁻¹⁰, z = +0.026 on (1.6 ± 0.3)×10⁻¹⁰. The tuned coefficient is 1.6000112966810863×10⁻¹⁰, z = +0.000038. The prefactor that hits the dial center is 5.572860653231539×10⁻¹⁰, which is the tuned 5.5729×10⁻¹⁰. φ⁴ − Ω = 5.559971388193718, and that binding leaf times 10⁻¹⁰ times the ratio is 1.5962994186749396×10⁻¹⁰, z = −0.012. The entropy factor is 3.009489653397356. The hub scores it against a frozen 3.0. The ledger ratio of the Fields center to the dial center is 4.72/1.6 = 2.95. Equation (25) divided by 3.009489653397356 is 1.5683722303785567×10⁻¹⁰, z = −0.105. Divided by the handwritten 2.85 it is z = +0.187. Divided by the review's 3.1 it is z = −0.258. None of those quotients is a seed expression. The dial residual stays z = 4.00. Counts stay 31 predictions and 11 hypotheses.
- Boundary: The seed piece is a pure number near 0.3. The 10⁻¹⁰ is the measured abundance scale written into the formula, and 5.5729×10⁻¹⁰ is that scale adjusted onto the center. A factor near 3 is the gap slogan, not ⁷Li/H. Dividing the quoted yield by the factor uses an imported number. Landing inside the bar by either route is not a derivation.
- Do not: Store the spine, the tuned coefficient, PRED-005, or the entropy factor. Retune 5.5729. Replace 5.6×10⁻¹⁰ with (φ⁴ − Ω)×10⁻¹⁰. Divide equation (25) by 2.85, by 3, by 3.009489653397356, or by 3.1 and call the quotient a leaf. Treat "within 10% of 3" as the dial.

### 2026-12-08 — Goroff 209/2880 on this pin
- Status: closed as a search of FSOT-2.1-Lean at this pin. The coefficient stays a copied rational. `gravity-loops` stays degree-null.
- Tried: Searched the pinned hub for the rational 209/2880, the decimal 0.072569, and a two-loop gravity derivation, in Python, Lean, Markdown, JSON, and YAML.
- Result: No expression prints 209/2880. The matches on nearby integers were 9! = 362880 and unrelated decimals. The 1986 journal article stays unread. The stored coefficient remains the copy from Gies equation (1), Alvarez equation (4), the Caltech thesis equation (6.10) and Table 1, and van de Ven equation (6.30).
- Boundary: This row is a copied rational, not a fit target. A nearby decimal would be a different number. Nothing on this pin derives it.
- Do not: Invent a seed combination that approximates 209/2880. Search this same pin again for that rational. Substitute another paper for the unread 1986 journal. Set `gravity-loops` to 0 or to 203/80.

### 2026-12-08 — leftover after Φ is a whole-galaxy offset, not a header column
- Status: closed as a search of the stored SPARC columns. Open only for a property that is not in those columns.
- Tried: On the 77 even-sorted training galaxies, the outermost residual z of the frozen lognormal was correlated with the stored header: log luminosity, log disk scale, disk surface brightness, Hubble type, log HI mass, inclination, quality, log distance, V_flat when it is nonzero, log g_bar, log outer radius, and the outer gas share of V_bar². Separately, each training galaxy's points were checked for a shared sign.
- Result: The largest header correlation is log g_bar at −0.28. Type is −0.18, inclination +0.17, distance −0.15. Luminosity, size, surface brightness, HI mass, gas share, quality, and radius are all inside ±0.11. Of 76 training galaxies with at least five points, 69 keep 70% of their points on the same side of the curve or inside |z| < 1. The rms of the per-galaxy median z is 4.18. The median scatter along a single galaxy is 2.18. Galaxy median z runs from −4.63 at the 16th percentile to +2.41 at the 84th.
- Boundary: The miss that remains after Φ(g_bar) is mostly a shift of the whole galaxy. It is not organized by any column on `sparc_galaxy` or by gas fraction or radius. A free scale per galaxy would eat that shift and is the same freedom as a halo normalization.
- Do not: Add luminosity, size, surface brightness, type, HI mass, inclination, quality, distance, V_flat, radius, or gas share as a second argument on the strength of these correlations. Do not fit a per-galaxy multiplier, Υ_i, or halo mass.

### 2026-12-08 — one function of baryonic acceleration
- Status: partial, then closed for any further Φ(g_bar) alone.
- Tried: g_obs = g_bar + Φ(g_bar), with Φ a lognormal hump. Parameters were fixed by chi-square on the even-sorted science-sample names only: Φ_max = 8.038135×10⁻¹¹ m/s², g_peak = 2.253934×10⁻¹⁰ m/s², width 1.0 dex. The odd names were scored once. A narrower rational hump was a control, not a second attempt after seeing the check.
- Result: With Φ = 0 the odd half has 76 of 76 outermost points short, median |z| = 7.65. With the lognormal, the odd half has 19 short, 23 inside the tabulated error, and 34 too fast, median |z| = 2.95. Decade medians of V_obs²/V_bar² on that half sit near the curve: 4.75 against 5.03, 2.45 against 2.81, 1.32 against 1.30, 1.05 against 1.03. In the 10⁻¹² decade the middle 68% of the points spans 3.19 to 7.19. NGC1090, in the odd half, is 160 km/s observed, 92 km/s baryonic, 191 km/s on the curve, at 30 kpc. The blue curve in the dashboard is this frozen test.
- Boundary: The sample median is a function of g_bar. The galaxy-to-galaxy width at fixed g_bar is larger than the tabulated velocity error. Another shape that is still only a function of g_bar can move the median and cannot put every outermost point inside its error.
- Do not: Refit the lognormal. Try a wider hump, a power law, or any other Φ(g_bar) with no second argument. Store the blue curve as a prediction.

### 2026-12-08 — mass-to-light ratio along equation (7)
- Status: closed.
- Tried: Υ_bul = 1.4 Υ_disk, one ratio for the whole science sample, and also one ratio per galaxy chosen only to touch that galaxy's outer error bar. Rows stay at Υ_disk = 0.5 and Υ_bul = 0.7.
- Result: Υ_disk = 0.2 and 0.5 leave the outermost shortfall at 153 of 153. Υ_disk = 1 leaves 142. Υ_disk = 5 leaves 48. The fewest is 25 of 153 near Υ_disk ≈ 10, and at that setting about 2932 points are faster than V_obs. Per galaxy, the outer point wants a median Υ_disk of 3.28 and the inner quarter wants 0.71. On 146 of 153 galaxies the ratio that catches the edge makes another point too fast.
- Boundary: The inner disk and the outer disk do not want the same stellar mass-to-light ratio. One global ratio, and one ratio per galaxy, both fail the error bar somewhere on the curve.
- Do not: Scan Υ again. Replace 0.5 and 0.7 on the stored rows.

### 2026-12-08 — reshuffle of the mass equation (2) already counts
- Status: closed.
- Tried: Read the outermost V_obs²/V_bar² as the mass factor a rearrangement of the same gas and 3.6 μm disk would have to supply. Equation (2) at the last point already includes the Newtonian pull of the whole disk.
- Result: Median outermost V_obs²/V_bar² is 4.27, minimum 1.48, maximum 16.03. 144 of 153 galaxies exceed 2 and 87 exceed 4. NGC1003 is 115 km/s against a baryonic 43.5 km/s.
- Boundary: Sliding the counted mass around does not multiply it. The outer speed needs more pull than those columns contain.
- Do not: Reinterpret the gap as a radial lag of V_gas and V_disk.

### 2026-12-08 — catalog leaves against the dial bars
- Status: partial. Inside comparisons stay. Outside leaves stay hypotheses. Held-out count stays 0.
- Tried: Pinned FSOT-2.1-Lean, engine SHA-256 `aeb2adad6e80f487772c5df90a2e3dda71624ab831a6a83b94ab471ac9aac170`, commit `b866a509`. Leaves were stored only when |z| ≤ 1 on the ledger dial.
- Result: 31 predictions inside a bar, 11 hypotheses. The anchors are inside: α⁻¹ z = −0.53, α z = +0.56, m_p/m_e z = −0.66. The Hubble seed 68.445 is z ≈ +2.01 against Planck 2018 and z ≈ −6.24 against the local ladder. |Vud| z ≈ +2.04, |Vcd| z ≈ +1.04, sin²θ23 z ≈ +4.53 on the other octant, atmospheric splitting z ≈ −3.63 against this ledger's Δm²3ℓ. qed-alpha and qcd-nucleon stay not_derived with a null degree.
- Boundary: A leaf aimed at a bar is a comparison, not a held-out confirmation. A miss is not repaired by retuning the same expression or by pointing it at a different bar.
- Do not: Rescore these leaves. Use `seed_alpha_inv` or the engine constant ALPHA as the fine-structure leaf. Average the two H0 bars. Relabel sin²θ23 onto the other octant or the atmospheric splitting onto Δm²32. Install law 13. Load FSUFT-U prose numbers.

### 2026-12-09 — lithium as a lower bound, Li-7 in the total
- Status: stored (Damian, 3:45 PM EST). Held-out count stays 0.
- Tried: FSOT's η leaf through PRyMordial (PRIMAT rates) against the PDG 2026 review-24 lower bound, row 5555, scored one-sided.
- Result: ⁷Li/H = 5.497 × 10⁻¹⁰ against (1.45 ± 0.25) × 10⁻¹⁰ read as a lower bound: z = 0, inside_limit. The two-sided row 422 gives z = +16.19. The total stays 77.3907 over 35 leaves.
- Boundary: this is a derived leaf, not an engine leaf; it is consistent only because the bound is one-sided. The abundance is still a factor 3.8 above the plateau; a bound cannot tell a high prediction from a correct one.
- Do not: Score it against the two-sided row and the one-sided row in the same total. Retune η or add a depletion factor to move it.

### 2026-12-09 — both lithium rows scored (4:05 PM EST)
- Status: stored (Damian: "Loosen the one-row rule so both lithium rows count"). Held-out count stays 0.
- Tried: the same Li-7 derived value against #422 (two-sided, normal side rule) and #5555 (lower bound, one-sided), each as its own leaf. #422 is a dial bar again.
- Result: z = +16.188 against #422 (z² = 262.05) and z = 0 against #5555. 36 leaves; total z² 339.4424 (was 77.3907 over 35).
- Boundary: the rule change is approved by Damian, Dec 9, 2026, and applies only to the Li-7 pair. No new freeze: the total went up.
- Do not: Average or combine the two lithium rows. Extend the multi-dial allowance to other observables without asking.

## Still open

These have no entry above that closes them.

- A lithium expression whose factor is not the integer 3 borrowed from the neutrino count, and not one power of e or π. Named integers 1, 2, 3, and 6 are closed. Compositions of Y_p, D/H, and He-3/H to powers 0..2 are closed. The shortest census hits are closed. Families A, B, and C are closed. There is no primordial lithium dial. The Fields quote is not one.
- SPARC outermost fraction, still 1. The closed routes are Υ, a reshuffle of the counted mass, Φ(g_bar) alone, the stored header columns, and a per-galaxy scale. A next galaxy expression needs a reason that is not one of those.

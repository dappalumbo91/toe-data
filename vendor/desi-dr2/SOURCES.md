# DESI DR2 Results II, Table V (w_a column)

Source: DESI Collaboration (M. Abdul Karim et al.), "DESI DR2 Results II: Measurements of Baryon Acoustic Oscillations and
Cosmological Constraints", Phys. Rev. D 112, 083515 (2025), arXiv:2503.14738 (v3, 9 Oct 2025). Licence on arXiv: CC BY 4.0.

| file | link | sha256 |
|---|---|---|
| arXiv PDF v3 (referenced, 12,175,089 bytes, not committed because of its size; the CC BY 4.0 licence would allow it) | https://arxiv.org/pdf/2503.14738v3 | `1e82f26e4cc3901b16168cd147f252bfa804f9c3caad3f4f7e3532640d237841` |

Download steps: `curl -L -o desi_dr2.pdf https://arxiv.org/pdf/2503.14738v3 && sha256sum desi_dr2.pdf`, then
`pdftotext -layout desi_dr2.pdf -` and read Table V (page 21).

`desi_dr2_table5_wa.tsv` copies the w_a column of Table V for the w0waCDM and w0waCDM+ΩK blocks, every data combination the
table prints, as printed ("−" is the printed minus sign). The table caption says: "Results quoted for all parameters are the
marginalized posterior means and 68% credible intervals in each case where two-sided constraints are possible, or the 68%
upper limits when only one-sided constraints are possible." So `kind` is `two_sided` (mean and 68% credible interval) or
`upper68` (68% upper limit). The DESI+CMB row agrees with eq. (25) and the DESI+(θ∗, ωb, ωbc)CMB row with eq. (24) of the
same paper. w_a is printed jointly with w0 and is strongly correlated with it; a w_a-only z ignores that correlation.

Is DR2 the latest DESI release with w0/w_a? A web search on Dec 9, 2026 found no later DESI collaboration release printing
w0/w_a (later papers re-analyse DR2 BAO with other data). DR2 Results II is used.

Ledger status: the 18 rows are in `data/ledger/measurement/desi-dr2.jsonl` (ids 5556–5573, observable `w_a`, use_for_dial 0). Damian approved the mapping on Dec 9, 2026 (3:45 PM EST): rows 42 and 43 of `data/label_mapping.jsonl` (`68pct` two-sided → `68% interval`; the three 68% upper limits unmapped, `limit_kind` upper). Every combination is kept side by side; none is the w_a dial and w_a is in no total. Written by `tools/ledger_desi_wa.py`.

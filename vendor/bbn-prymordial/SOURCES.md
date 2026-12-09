# PRyMordial BBN runs for fsot_refine (Dec 9, 2026)

Code: PRyMordial, https://github.com/vallima/PRyMordial at commit `725d8a8db3ad5ea2630580d825c9d0d69ed76533` (2026-05-08).
Paper: A.-K. Burns, T. M. P. Tait, M. Valli, "PRyMordial: the first three minutes, within and beyond the standard model",
Eur. Phys. J. C 84, 86 (2024), arXiv:2307.07061. License GPL-3.0: the code is not vendored here, only its outputs.

AlterBBN was the first choice; its download page (alterbbn.hepforge.org) returned a bot-check page to curl, so it was
not installed. PRIMAT (Mathematica) and PArthENoPE were not used.

Reproduce:

```
git clone https://github.com/vallima/PRyMordial && cd PRyMordial && git checkout 725d8a8db3ad5ea2630580d825c9d0d69ed76533
python3 -m venv ../venv && ../venv/bin/pip install numpy scipy numba mpmath
cp <toe-data>/vendor/bbn-prymordial/run_prym.py ..      # one run: label mode value DeltaNeff tau_n smallnet
python ../drive.py      # FSOT inputs from the pinned engine; D/H-route secant (paths in the scripts are the box's)
python ../drive2.py     # PRIMAT rate set, repeats
python ../drive3.py     # NACRE II rate set (NACRE=1)
```

`results.json` holds the inputs, flags, versions and every output used by `fsot_refine`. Nothing in toe-data runs
PRyMordial at test time; the report reads this file.

## Lithium-pattern grid (Dec 9, 2026)

`li_grid.json` comes from `grid.py` and `grid2.py`, run on a copy of the PRyMordial checkout with two print lines added after
the verbose `YBe7 =` print in `PRyM/PRyM_main.py` (`YLi6` and `YHe3` at the end of BBN), so the Li-6 abundance and the 7Be share
of mass-7 can be read. No physics was changed. Each config is one subprocess run; rate shifts use PRyMordial's own
`p_<reaction>` (shift in units of that rate's tabulated sigma) with `NP_nuclear_flag = True`.

## Input tables (reference, added Dec 9, 2026)

`prymordial_inputs.json` lists every file under `PRyMrates/` (nuclear rates and thermodynamic tables) at commit
`725d8a8db3ad5ea2630580d825c9d0d69ed76533` with bytes, sha256 and the raw GitHub URL, plus the git tree hash of `PRyMrates`.
The tables are not copied (GPL-3.0 code repository; the rates come from the PRIMAT and NACRE II compilations). Check a fresh
clone with `git rev-parse HEAD:PRyMrates` and `sha256sum`.

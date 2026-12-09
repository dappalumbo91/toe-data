# symreg: guarded symbolic regression (report-only)

Searches data for equations with [PySR](https://github.com/MilesCranmer/PySR) (free, Apache-2.0) and refuses to call a
formula a finding unless it passes six guards, all fixed in a locked config before the search sees real data:

1. **Units**: every formula is unit-checked (PySR's units plus an independent check in `symreg/expr.py`).
2. **Simplicity**: the answer is the Pareto-front formula with the lowest MDL-BIC on training data.
3. **Held-out data**: train on the first 60% of observing days, score on the rest; plus 5-fold cross-validation by day.
4. **Nulls**: the same search is rerun on shuffled and synthetic data; p = how often the null does as well.
5. **Locked settings**: `configs/*.json` hashes are in `configs/LOCK.json`; the runner refuses a changed config.
6. **Language model**: may only propose mechanisms or operator sets into a new locked config; never judges results.

Touches no toe-data ledger, rule, gate, tolerance, score, label mapping or freeze.

## Re-running (all free, CPU only)

```
python3 -m venv venv && . venv/bin/activate
export JULIA_DEPOT_PATH=$PWD/julia_depot PYTHON_JULIAPKG_PROJECT=$PWD/juliapkg_env PYTHON_JULIACALL_THREADS=1
pip install pysr==2.7.3 numpy scipy pandas sympy     # first import downloads Julia + SymbolicRegression.jl (~2 GB)
python -m symreg.run_pysr --config symreg/configs/pilot_fast_v1.json --work <scratch dir> --workers 4
python -m symreg                                    # writes reports/symreg_pilot.md + .json from symreg/results/
```

Runs are deterministic (`deterministic=True`, serial, fixed seeds). Data: `vendor/fast-frb20201124a/` (see its SOURCES.md).

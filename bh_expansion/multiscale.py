"""Multi-scale variant: the same release function at a hierarchy of scales, per-scale weights set by Poof (not fitted).

Reading used (proposal): scale n = 0 is stellar-mass black holes (the single-scale run). Each further scale n ≥ 1 releases
Poof times what the previous scale released, with the same star-formation-history time profile. The total coupling is
    Ξ_multi = Ξ_0 · Σ_{n≥0} Poof^n = Ξ_0 / (1 − Poof).
The sum is geometric and bounded: extra scales add at most Poof/(1 − Poof) = 18.1% on top of scale 0.
Two alternatives are shown and labelled: weights (Poof + suction)^n (the Omni-Solver LOCK8 'inter-scale coupling' pair), and
adding the supermassive-black-hole channel from its measured local mass density (Lacy et al. 2024).
"""
from __future__ import annotations


def series(q: float, n_terms: int | None = None) -> float:
    """Σ q^n, n = 0..n_terms−1 (None: infinite)."""
    if n_terms is None:
        return 1.0 / (1.0 - q)
    return sum(q ** n for n in range(n_terms))


def scale_table(xi0: float, q: float, n_show: int = 6) -> list[dict]:
    return [{"scale_n": n, "weight_q^n": q ** n, "Xi_n": xi0 * q ** n} for n in range(n_show)]

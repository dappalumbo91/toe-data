"""Background cosmology with black-hole-sourced vacuum energy (Croker et al. 2024 eqs. 6-8), pure Python.

Damian's statement 'energy cannot be created or destroyed, it changes form' is the covariant continuity equation with an
exchange term Q between baryons and the new form:
    dρ_b/dt + 3Hρ_b = −Q,     dρ_X/dt + 3H(1+w)ρ_X = +Q,     Q = Ξ ψ(t) a^−3  (physical mass-energy rate into black holes).
'Distributed throughout the expansion' means the converted energy is spread with the cosmic volume. If the new form is
vacuum-like (w = −1) its physical density no longer dilutes, which is the same thing as black holes gaining mass as a^k with
k = −3w = 3 (Farrah et al. 2023 footnote 3). So k = 3 is fixed by the w = −1 reading, not fitted. What is NOT fixed by energy
conservation is Ξ: how much mass becomes black hole per unit of star formation. That comes from the stellar IMF (printed),
or is fitted (Croker et al. 2024, Ξ = 1.39, assuming all dark energy is black holes).

Units: ω = Ω h² (densities in units of 3(100 km/s/Mpc)²/8πG), ψ in M⊙ yr−1 Mpc−3 (comoving), z* integral from fsot_refine.cosmo.
"""
from __future__ import annotations

import bisect
import math

from fsot_refine import cosmo as K

GM_SUN = 1.3271244e20  # IAU 2015 B3 nominal
M_SUN = GM_SUN / K.G_SI
YR_S = K.GYR_S / 1e9
H100_SI = 1e5 / K.MPC_M  # 100 km/s/Mpc in s^-1
RHO_C100 = 3 * H100_SI ** 2 / (8 * math.pi * K.G_SI) * K.MPC_M ** 3 / M_SUN  # M⊙ Mpc^-3 for h = 1
H100_YR = H100_SI * YR_S


def psi_md14(z: float) -> float:
    """Madau & Dickinson (2014) eq. (15), Salpeter 0.1-100 M⊙."""
    return 0.015 * (1 + z) ** 2.7 / (1 + ((1 + z) / 2.9) ** 5.6)


def psi_mf17(z: float) -> float:
    """Madau & Fragos (2017) eq. (1), Kroupa IMF."""
    return 0.01 * (1 + z) ** 2.6 / (1 + ((1 + z) / 3.2) ** 6.2)


SFRD = {"MD14 (Salpeter)": psi_md14, "MF17 (Kroupa)": psi_mf17}


def _pl_mass(a: float, lo: float, hi: float) -> float:
    """∫ m · m^−a dm on [lo, hi]."""
    p = 2.0 - a
    return (hi ** p - lo ** p) / p if abs(p) > 1e-12 else math.log(hi / lo)


def imf_mass_fraction_above(m_cut: float, imf: str, m_lo: float = 0.1, m_hi: float = 100.0) -> float:
    """Fraction of the mass formed in stars with m ≥ m_cut. Salpeter: slope 2.35 (MD14). Kroupa: 1.3 below 0.5 M⊙, 2.3 above."""
    if imf == "salpeter":
        return _pl_mass(2.35, m_cut, m_hi) / _pl_mass(2.35, m_lo, m_hi)
    if imf == "kroupa":
        c2 = 0.5 ** (2.3 - 1.3)  # continuity at 0.5 M⊙: k1 m^-1.3 = k2 m^-2.3 → k2 = k1·0.5
        tot = _pl_mass(1.3, m_lo, 0.5) + c2 * _pl_mass(2.3, 0.5, m_hi)
        return c2 * _pl_mass(2.3, max(m_cut, 0.5), m_hi) / tot
    raise ValueError(imf)


class Early:
    """Early-universe inputs (unchanged by black holes, which form at z ≲ 20): Planck 2018 TT,TE,EE+lowE+lensing."""

    def __init__(self, wb: float, wc: float, t0: float, neff: float, z_star: float, n: int = 3000):
        self.bg = K.Background(wb, wc, t0, neff, z_star, n=n)
        self.wb, self.wc = wb, wc
        self.wnu = self.bg.wnu0
        self.wm = self.bg.w_m0()  # baryons + CDM + massive neutrino today (no conversion)
        self.wr = self.bg.w_rad0()
        self.z_star = z_star

    def fixed_low(self, z: float) -> float:
        """Matter + radiation at z ≲ 30 (the 0.06 eV state is non-relativistic there: y0/(1+z) > 11)."""
        a1 = 1 + z
        return self.wm * a1 ** 3 + self.wr * a1 ** 4


class BHCosmo:
    """Flat cosmology: early matter/radiation + black-hole vacuum energy ω_BH(z) − converted baryons + residual Λ.

    For a given Ξ, h is set by the CMB acoustic angle: D_M(z*) = r*/θ* (Planck printed), so early physics is untouched.
    """

    def __init__(self, early: Early, psi, xi: float, dm_target: float, z_form: float = 20.0, n: int = 1500, xi_all: bool = False):
        self.e, self.psi, self.xi, self.z_form, self.n = early, psi, xi, z_form, n
        self.dm_target = dm_target
        self.u_form = math.log1p(z_form)
        self.us = [self.u_form * i / n for i in range(n + 1)]
        self.wbh = [0.0] * (n + 1)
        self.mlost = [0.0] * (n + 1)
        self.wl = 0.0
        self.h = 0.6736
        self.xi_all = xi_all
        self._solve()

    # ---- background pieces
    def _interp(self, arr, u):
        if u >= self.u_form:
            return 0.0  # nothing has formed before z_form
        x = u / self.u_form * self.n
        i = min(int(x), self.n - 1)
        f = x - i
        return arr[i] * (1 - f) + arr[i + 1] * f

    def bh_terms(self, z: float) -> float:
        u = math.log1p(z)
        if u >= self.u_form:
            return 0.0
        return self._interp(self.wbh, u) - self._interp(self.mlost, u) * (1 + z) ** 3

    def e2(self, z: float) -> float:
        return self.e.fixed_low(z) + self.bh_terms(z) + self.wl

    def _tables(self, e2fun):
        """Cumulative integrals from z_form down: ω_BH(z) = Ξ/ρc ∫ψ(1+z)³ dt, m_lost(z) = Ξ/ρc ∫ψ dt, dt = du/H."""
        n, us = self.n, self.us
        fe = [0.0] * (n + 1)
        fm = [0.0] * (n + 1)
        for i, u in enumerate(us):
            z = math.expm1(u)
            hyr = math.sqrt(e2fun(z)) * H100_YR
            p = self.psi(z)
            fm[i] = p / hyr
            fe[i] = p * (1 + z) ** 3 / hyr
        du = self.u_form / n
        we, wm = [0.0] * (n + 1), [0.0] * (n + 1)
        for i in range(n - 1, -1, -1):
            we[i] = we[i + 1] + 0.5 * (fe[i] + fe[i + 1]) * du
            wm[i] = wm[i + 1] + 0.5 * (fm[i] + fm[i + 1]) * du
        return we, wm

    def dm_star(self) -> float:
        """D_M(z*) in Mpc: Simpson on the fsot_refine.cosmo grid (exact radiation and neutrinos) plus the black-hole terms."""
        bg = self.e.bg
        du = bg.umax / bg.n
        s = 0.0
        for i, (u, a1, fixed) in enumerate(bg.grid):
            extra = 0.0
            if u < self.u_form:
                extra = self._interp(self.wbh, u) - self._interp(self.mlost, u) * a1 ** 3
            f = a1 / math.sqrt(fixed + extra + self.wl)
            s += f * (1 if i in (0, bg.n) else 4 if i % 2 else 2)
        return K.C_KMS / 100.0 * s * du / 3.0

    def _solve(self):
        e = self.e
        we1, wm1 = self._tables(lambda z: e.fixed_low(z) + (0.6736 ** 2 - e.wm - e.wr))
        for _ in range(4):
            if self.xi_all:
                # Ξ such that the residual Λ is zero at the h solving the acoustic angle (a one-parameter fit, labelled as such)
                def resid(h):
                    xi = (h * h - e.wm - e.wr) / (we1[0] - wm1[0]) * RHO_C100
                    self.xi = xi
                    self.wbh = [xi * v / RHO_C100 for v in we1]
                    self.mlost = [xi * v / RHO_C100 for v in wm1]
                    self.wl = h * h - e.wm - e.wr - self.wbh[0] + self.mlost[0]
                    return self.dm_star() - self.dm_target
            else:
                self.wbh = [self.xi * v / RHO_C100 for v in we1]
                self.mlost = [self.xi * v / RHO_C100 for v in wm1]

                def resid(h):
                    self.wl = h * h - e.wm - e.wr - self.wbh[0] + self.mlost[0]
                    return self.dm_star() - self.dm_target
            self.h = K.solve(resid, 0.55, 0.85, tol=1e-9)
            resid(self.h)
            we1, wm1 = self._tables(self.e2)

    # ---- outputs
    def omega_bh0(self) -> float:
        return self.wbh[0] / self.h ** 2

    def omega_de0(self) -> float:
        return (self.wbh[0] + self.wl) / self.h ** 2

    def baryon_survival(self) -> float:
        return 1 - self.mlost[0] / self.e.wb

    def dc(self, z: float, steps: int = 400) -> float:
        """Comoving distance in Mpc (Simpson in z)."""
        if z <= 0:
            return 0.0
        n = steps if steps % 2 == 0 else steps + 1
        hz = z / n
        s = 0.0
        for i in range(n + 1):
            f = 1 / math.sqrt(self.e2(i * hz))
            s += f * (1 if i in (0, n) else 4 if i % 2 else 2)
        return K.C_KMS / 100.0 * s * hz / 3

    def w_eff(self, z: float, dz: float = 1e-3) -> float:
        """w of the effective dark energy (everything beyond today's matter a^-3 and radiation a^-4)."""
        def rde(zz):
            return self.e2(zz) - (self.e.wm - self.mlost[0]) * (1 + zz) ** 3 - self.e.wr * (1 + zz) ** 4
        lo, hi = max(z - dz, 0.0), z + dz
        dln = (math.log(rde(hi)) - math.log(rde(lo))) / (math.log1p(hi) - math.log1p(lo))
        return -1 + dln / 3.0

    def rho_de_eff(self, z: float) -> float:
        return self.e2(z) - (self.e.wm - self.mlost[0]) * (1 + z) ** 3 - self.e.wr * (1 + z) ** 4


def sfr_moments(early: Early, psi, z_form: float = 20.0, n: int = 1500, h: float = 0.6736):
    """∫ψ dt and ∫ψ(1+z)³ dt (M⊙ Mpc^-3) on the Planck ΛCDM background."""
    wl = h * h - early.wm - early.wr
    du = math.log1p(z_form) / n
    m0 = m3 = 0.0
    for i in range(n + 1):
        u = i * du
        z = math.expm1(u)
        hyr = math.sqrt(early.fixed_low(z) + wl) * H100_YR
        w = 0.5 if i in (0, n) else 1.0
        m0 += w * psi(z) / hyr * du
        m3 += w * psi(z) * (1 + z) ** 3 / hyr * du
    return m0, m3

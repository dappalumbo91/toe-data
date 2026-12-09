"""Background cosmology for the rebuild proposals: flat ΛCDM or CPL dark energy w(a) = w0 + wa(1 − a).

Pure Python (CI installs only mpmath). Physics as in fsot_refine/cosmo.py (photons from T0, N_eff neutrinos with one 0.06 eV
state, CDM + baryons), plus:
- CPL dark energy: ρ_DE(a)/ρ_DE0 = a^(−3(1+w0+wa)) · exp(−3 wa (1 − a))  (Chevallier & Polarski 2001; Linder 2003);
- the comoving sound horizon r_s(z) = ∫_z^∞ c_s dz / H, c_s = c / √(3(1 + R)), R = 3ρ_b / (4ρ_γ) (Hu & Sugiyama 1996);
- r_d from the Aubourg et al. (2015) eq. (16) fit to CAMB (0.021% for N_eff = 3.046).
Distances in Mpc, H in km/s/Mpc.
"""
from __future__ import annotations

import math

from fsot_refine import cosmo as C0

C_KMS = C0.C_KMS


class Model:
    def __init__(self, wb: float, wc: float, h: float, t0: float = 2.7255, neff: float = 3.046, w0: float = -1.0, wa: float = 0.0):
        self.wb, self.wc, self.h, self.t0, self.neff, self.w0, self.wa = wb, wc, h, t0, neff, w0, wa
        self.wg = C0.omega_gamma(t0)
        tnu = (4.0 / 11.0) ** (1.0 / 3.0) * t0
        self.y0 = C0.M_NU_EV * C0.EV_J / (C0.KB * tnu)
        self.per = neff / 3.0 * C0.FNU * self.wg
        self._fdc = {}
        self.wnu0 = self.per * self._fd(self.y0)
        self.wde = h * h - wb - wc - self.wg - 2.0 * self.per - self.wnu0

    def _fd(self, y: float) -> float:
        """ρ_ν(y)/ρ_ν(0) for one state, y = m/T_ν: log-spaced table (interpolated), exact limits outside it."""
        return _fd_ratio(y)

    def w_m0(self) -> float:
        return self.wb + self.wc + self.wnu0

    def de(self, a1: float) -> float:
        """ρ_DE(z)/ρ_DE0 with a1 = 1 + z."""
        a = 1.0 / a1
        return a ** (-3.0 * (1.0 + self.w0 + self.wa)) * math.exp(-3.0 * self.wa * (1.0 - a))

    def E2h2(self, a1: float) -> float:
        """(H/100)^2."""
        return ((self.wb + self.wc) * a1 ** 3 + (self.wg + 2.0 * self.per) * a1 ** 4
                + self.per * a1 ** 4 * self._fd(self.y0 / a1) + self.wde * self.de(a1))

    def H(self, z: float) -> float:
        return 100.0 * math.sqrt(self.E2h2(1.0 + z))

    def DM(self, z: float, n: int = 2000) -> float:
        """Comoving distance, Simpson in u = ln(1+z)."""
        n += n % 2
        um = math.log1p(z)
        s = 0.0
        for i in range(n + 1):
            a1 = math.exp(um * i / n)
            f = a1 / math.sqrt(self.E2h2(a1))
            s += f * (1 if i in (0, n) else 4 if i % 2 else 2)
        return C_KMS / 100.0 * s * um / n / 3.0

    def DH(self, z: float) -> float:
        return C_KMS / self.H(z)

    def DV(self, z: float) -> float:
        return (z * self.DM(z) ** 2 * self.DH(z)) ** (1.0 / 3.0)

    def rs(self, z: float, n: int = 3000) -> float:
        """Comoving sound horizon at z (photon-baryon fluid)."""
        n += n % 2
        u0, u1 = math.log1p(z), math.log1p(1e9)
        s = 0.0
        for i in range(n + 1):
            a1 = math.exp(u0 + (u1 - u0) * i / n)
            R = 3.0 * self.wb / (4.0 * self.wg) / a1
            f = a1 / math.sqrt(self.E2h2(a1)) / math.sqrt(3.0 * (1.0 + R))
            s += f * (1 if i in (0, n) else 4 if i % 2 else 2)
        return C_KMS / 100.0 * s * (u1 - u0) / n / 3.0

    def z_star(self) -> float:
        return C0.z_star(self.wb, self.w_m0())

    def r_drag(self) -> float:
        """Aubourg et al. 2015 eq. (16): r_d = 55.154 exp(−72.3 (ω_ν + 0.0006)²) / (ω_cb^0.25351 ω_b^0.12807) Mpc."""
        return 55.154 * math.exp(-72.3 * (self.wnu0 + 0.0006) ** 2) / ((self.wb + self.wc) ** 0.25351 * self.wb ** 0.12807)


_LY = [-3.0 + 7.0 * i / 700 for i in range(701)]  # log10 y from 1e-3 to 1e4
_TAB = [C0._fd(10.0 ** ly) / C0._FD0 for ly in _LY]
_NR = 1.5 * 1.2020569031595942 / C0._FD0  # large y: ∫x²√(x²+y²)/(eˣ+1) → y·(3/2)ζ(3)


def _fd_ratio(y: float) -> float:
    if y <= 1e-3:
        return 1.0
    if y >= 1e4:
        return _NR * y
    t = (math.log10(y) + 3.0) * 100.0
    i = min(int(t), 699)
    f = t - i
    return _TAB[i] * (1 - f) + _TAB[i + 1] * f


def solve_h(f, lo=0.5, hi=0.95):
    return C0.solve(f, lo, hi, 1e-8)

"""Flat-ΛCDM background used by the cosmology proposals (pure Python, no fitted numbers).

Physics: Friedmann equation with photons (T0), N_eff neutrinos (one state of 0.06 eV, Planck 2018 VI base model, the rest
massless, each carrying N_eff/3 of the standard (7/8)(4/11)^(4/3) photon-relative density), CDM + baryons, and Λ closing a
flat universe. z* from Hu & Sugiyama (1996) eq. (E-1). Constants: SI exact definitions, IAU 2012 B2 au and IAU 2015 B2
parsec, CODATA 2022 G (toe-data codata_2022 row), Julian year.
"""
from __future__ import annotations

import math

C_KMS = 299792.458
KB = 1.380649e-23
HBAR = 1.054571817e-34
C_MS = 299792458.0
G_SI = 6.67430e-11
MPC_M = 648000.0 / math.pi * 149597870700.0 * 1e6
GYR_S = 365.25 * 86400.0 * 1e9
EV_J = 1.602176634e-19
FNU = 7.0 / 8.0 * (4.0 / 11.0) ** (4.0 / 3.0)
M_NU_EV = 0.06  # Planck 2018 VI base model: one massive eigenstate of 0.06 eV ("Ωm includes ... 0.06 eV")


def omega_gamma(t0: float) -> float:
    """Photon ω_γ = ρ_γ / ρ_crit(h=1), ρ_γ = (π²/15)(k T)^4 /(ħ³c⁵) as mass density."""
    rho = math.pi ** 2 / 15.0 * (KB * t0) ** 4 / (HBAR ** 3 * C_MS ** 5)
    h100 = 1e5 / MPC_M
    rho_c = 3.0 * h100 ** 2 / (8.0 * math.pi * G_SI)
    return rho / rho_c


def _fd(y: float) -> float:
    """∫ x² √(x²+y²) /(e^x+1) dx, Simpson on [0, 50]."""
    n, a, b = 600, 0.0, 40.0
    hstep = (b - a) / n
    s = 0.0
    for i in range(n + 1):
        x = a + i * hstep
        f = x * x * math.sqrt(x * x + y * y) / (math.exp(x) + 1.0)
        s += f * (1 if i in (0, n) else 4 if i % 2 else 2)
    return s * hstep / 3.0


_FD0 = 7.0 * math.pi ** 4 / 120.0


class Background:
    def __init__(self, wb: float, wc: float, t0: float, neff: float, zmax: float, n: int = 3000):
        self.wb, self.wc, self.t0, self.neff = wb, wc, t0, neff
        self.wg = omega_gamma(t0)
        tnu = (4.0 / 11.0) ** (1.0 / 3.0) * t0
        self.y0 = M_NU_EV * EV_J / (KB * tnu)
        self.per = neff / 3.0 * FNU * self.wg  # one state's relativistic share
        self.wnu0 = self.per * _fd(self.y0) / _FD0  # massive state today
        # grid in u = ln(1+z), Simpson
        self.n = n if n % 2 == 0 else n + 1
        self.umax = math.log1p(zmax)
        self.grid = []
        cache = {}
        for i in range(self.n + 1):
            u = self.umax * i / self.n
            a1 = math.exp(u)
            ky = round(self.y0 / a1, 6)
            if ky not in cache:
                cache[ky] = _fd(self.y0 / a1) / _FD0
            fixed = (wb + wc) * a1 ** 3 + (self.wg + 2.0 * self.per) * a1 ** 4 + self.per * a1 ** 4 * cache[ky]
            self.grid.append((u, a1, fixed))

    def w_rad0(self) -> float:
        return self.wg + 2.0 * self.per

    def w_m0(self) -> float:
        """Planck's ω_m: baryons + CDM + the massive neutrino today."""
        return self.wb + self.wc + self.wnu0

    def w_lambda(self, h: float) -> float:
        return h * h - self.wb - self.wc - self.w_rad0() - self.wnu0

    def comoving_distance(self, h: float) -> float:
        """D_M(zmax) in Mpc for flat geometry."""
        wl = self.w_lambda(h)
        du = self.umax / self.n
        s = 0.0
        for i, (u, a1, fixed) in enumerate(self.grid):
            f = a1 / math.sqrt(fixed + wl)
            s += f * (1 if i in (0, self.n) else 4 if i % 2 else 2)
        return C_KMS / 100.0 * s * du / 3.0


def z_star(wb: float, wm: float) -> float:
    g1 = 0.0783 * wb ** -0.238 / (1.0 + 39.5 * wb ** 0.763)
    g2 = 0.560 / (1.0 + 21.1 * wb ** 1.81)
    return 1048.0 * (1.0 + 0.00124 * wb ** -0.738) * (1.0 + g1 * wm ** g2)


def age_gyr(bg: "Background", h: float) -> float:
    """t0 = ∫ dz /((1+z) H) on a Background built with zmax = 1e8."""
    wl = bg.w_lambda(h)
    du = bg.umax / bg.n
    s = 0.0
    for i, (u, a1, fixed) in enumerate(bg.grid):
        f = 1.0 / math.sqrt(fixed + wl)
        s += f * (1 if i in (0, bg.n) else 4 if i % 2 else 2)
    hub_gyr = MPC_M / 1e5 / GYR_S  # 1/(100 km/s/Mpc) in Gyr
    return hub_gyr * s * du / 3.0


def solve(f, lo: float, hi: float, tol: float = 1e-9) -> float:
    flo = f(lo)
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        fm = f(mid)
        if (fm > 0) == (flo > 0):
            lo, flo = mid, fm
        else:
            hi = mid
        if hi - lo < tol:
            break
    return 0.5 * (lo + hi)

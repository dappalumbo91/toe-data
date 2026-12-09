"""What each H0 method would report if the universe followed a BHCosmo, when the method is analysed the standard way.

Every method's published H0 assumes flat ΛCDM (or a local kinematic expansion), so the prediction for a method is: build the
method's observable from the black-hole cosmology, then run the method's own fit on it. The same code is validated by running
it on the real data first (DESI DR2 BAO ledger rows; Pantheon+ Hubble-flow distances).
"""
from __future__ import annotations

import math
from pathlib import Path

from fsot_refine import cosmo as K

ROOT = Path(__file__).resolve().parent.parent
C = K.C_KMS
Q0, J0 = -0.55, 1.0  # Riess et al. 2022 Hubble-flow convention


def r_drag(wcb: float, wb: float, wnu: float) -> float:
    """Croker et al. 2024 (and Aubourg et al. 2015 eq. 16) fitting form, Mpc."""
    return 55.154 * math.exp(-72.3 * (wnu + 0.0006) ** 2) / (wcb ** 0.25351 * wb ** 0.12807)


class LCDM:
    """Flat ΛCDM with the same radiation and 0.06 eV neutrino as the early inputs."""

    def __init__(self, early, wcb: float, h: float):
        self.e, self.wcb, self.h = early, wcb, h
        self.wm = wcb + early.wnu
        self.wl = h * h - self.wm - early.wr

    def e2(self, z):
        a1 = 1 + z
        return self.wm * a1 ** 3 + self.e.wr * a1 ** 4 + self.wl

    def dm_star(self):
        bg = self.e.bg
        du = bg.umax / bg.n
        shift = self.wcb - (bg.wb + bg.wc)
        s = 0.0
        for i, (u, a1, fixed) in enumerate(bg.grid):
            f = a1 / math.sqrt(fixed + shift * a1 ** 3 + self.wl)
            s += f * (1 if i in (0, bg.n) else 4 if i % 2 else 2)
        return C / 100.0 * s * du / 3.0


def dc_table(e2, zmax: float, dz: float = 0.005):
    """Cumulative comoving distance on a uniform z grid (trapezoid on a fine grid)."""
    n = int(math.ceil(zmax / dz))
    zs = [i * dz for i in range(n + 1)]
    out = [0.0]
    prev = 1 / math.sqrt(e2(0.0))
    for i in range(1, n + 1):
        cur = 1 / math.sqrt(e2(zs[i]))
        mid = 1 / math.sqrt(e2(zs[i] - dz / 2))
        out.append(out[-1] + dz / 6 * (prev + 4 * mid + cur))
        prev = cur
    return zs, [C / 100.0 * v for v in out]


def interp(zs, ys, z):
    dz = zs[1] - zs[0]
    i = min(int(z / dz), len(zs) - 2)
    f = z / dz - i
    return ys[i] * (1 - f) + ys[i + 1] * f


# ---------------- BAO
def bao_vector(e2, rd, bins):
    zs, dcs = dc_table(e2, 2.35)
    out = []
    for b in bins:
        z = b["z"]
        dm = interp(zs, dcs, z)
        dh = C / 100.0 / math.sqrt(e2(z))
        if b["kind"] == "dv":
            out.append(((z * dm * dm * dh) ** (1 / 3) / rd,))
        else:
            out.append((dm / rd, dh / rd))
    return out


def chi2_bao(model_vec, bins):
    s = 0.0
    for m, b in zip(model_vec, bins):
        if b["kind"] == "dv":
            s += ((m[0] - b["val"][0]) / b["err"][0]) ** 2
        else:
            d1, d2 = m[0] - b["val"][0], m[1] - b["val"][1]
            s1, s2, r = b["err"][0], b["err"][1], b["r"]
            det = 1 - r * r
            s += (d1 * d1 / s1 / s1 + d2 * d2 / s2 / s2 - 2 * r * d1 * d2 / s1 / s2) / det
    return s


def nelder_mead(f, x0, step, tol=1e-10, maxit=600):
    n = len(x0)
    pts = [list(x0)] + [[x0[j] + (step[j] if j == i else 0) for j in range(n)] for i in range(n)]
    vals = [f(p) for p in pts]
    for _ in range(maxit):
        order = sorted(range(n + 1), key=lambda i: vals[i])
        pts, vals = [pts[i] for i in order], [vals[i] for i in order]
        if abs(vals[-1] - vals[0]) < tol:
            break
        cen = [sum(p[j] for p in pts[:-1]) / n for j in range(n)]
        xr = [cen[j] + (cen[j] - pts[-1][j]) for j in range(n)]
        fr = f(xr)
        if fr < vals[0]:
            xe = [cen[j] + 2 * (cen[j] - pts[-1][j]) for j in range(n)]
            fe = f(xe)
            pts[-1], vals[-1] = (xe, fe) if fe < fr else (xr, fr)
        elif fr < vals[-2]:
            pts[-1], vals[-1] = xr, fr
        else:
            xc = [cen[j] + 0.5 * (pts[-1][j] - cen[j]) for j in range(n)]
            fc = f(xc)
            if fc < vals[-1]:
                pts[-1], vals[-1] = xc, fc
            else:
                pts = [pts[0]] + [[pts[0][j] + 0.5 * (p[j] - pts[0][j]) for j in range(n)] for p in pts[1:]]
                vals = [vals[0]] + [f(p) for p in pts[1:]]
    i = min(range(n + 1), key=lambda k: vals[k])
    return pts[i], vals[i]


def fit_bao(early, bins, wb_fit, theta=None, wc_prior=None):
    """Flat-ΛCDM fit the way DESI reports it. theta = (D_M(z*)/r_d target, fractional error); wc_prior = (mean, σ)."""
    wnu = early.wnu

    def chi2(p):
        if wc_prior is None:
            om, h = p
            wcb = om * h * h - wnu
        else:
            wc, h = p
            wcb = wc + wb_fit
        if wcb <= 0.05 or not 0.4 < h < 1.0:
            return 1e12
        m = LCDM(early, wcb, h)
        rd = r_drag(wcb, wb_fit, wnu)
        s = chi2_bao(bao_vector(m.e2, rd, bins), bins)
        if theta is not None:
            s += ((m.dm_star() / rd / theta[0] - 1) / theta[1]) ** 2
        if wc_prior is not None:
            s += ((wcb - wb_fit - wc_prior[0]) / wc_prior[1]) ** 2
        return s

    x0 = [0.30, 0.68] if wc_prior is None else [0.12, 0.68]
    p, v = nelder_mead(chi2, x0, [0.01, 0.01])
    if wc_prior is None:
        om, h = p
    else:
        om = (p[0] + wb_fit + wnu) / p[1] ** 2
        h = p[1]
    return {"H0": 100 * h, "Omega_m": om, "chi2": v}


# ---------------- local kinematic ladder
def kin_factor(z):
    return 1 + 0.5 * (1 - Q0) * z - (1 - Q0 - 3 * Q0 * Q0 + J0) * z * z / 6


def pantheon_rows():
    path = ROOT / "vendor" / "Pantheon+SH0ES.dat"
    lines = path.read_text().split("\n")
    head = lines[0].split()
    out = []
    for ln in lines[1:]:
        if not ln.strip():
            continue
        v = ln.split()
        out.append({k: v[i] for i, k in enumerate(head)})
    return out


def local_h0(e2, zlist):
    """H0 a kinematic Hubble-flow fit (q0 = −0.55, j0 = 1) would return for d_L from e2, equal weights in magnitude."""
    zs, dcs = dc_table(e2, max(zlist) + 0.01, dz=0.0005)
    acc = 0.0
    for z in zlist:
        dl = (1 + z) * interp(zs, dcs, z)
        acc += math.log10(C * z * kin_factor(z) / dl)
    return 10 ** (acc / len(zlist))


def pantheon_local_h0(rows):
    """Validation on data: H0 from Pantheon+SH0ES MU_SH0ES of the SH0ES Hubble-flow sample, diagonal weights."""
    num = den = 0.0
    zl = []
    for r in rows:
        if r["USED_IN_SH0ES_HF"] != "1":
            continue
        z, mu, err = float(r["zHD"]), float(r["MU_SH0ES"]), float(r["MU_SH0ES_ERR_DIAG"])
        zl.append(z)
        dl = 10 ** ((mu - 25) / 5)
        w = 1 / err ** 2
        num += w * math.log10(C * z * kin_factor(z) / dl)
        den += w
    return 10 ** (num / den), zl


def sn_omega_m(e2_true, zlist, early):
    """Flat-ΛCDM Ω_m that a supernova shape fit (free magnitude offset) would return."""
    zmax = max(zlist) + 0.01
    zt, dt = dc_table(e2_true, zmax, dz=0.002)
    mu_t = [5 * math.log10((1 + z) * interp(zt, dt, z)) for z in zlist]

    def cost(om):
        h = 1.0
        wl = 1 - om
        zz, dd = dc_table(lambda z: om * (1 + z) ** 3 + wl, zmax, dz=0.002)
        r = [mu_t[i] - 5 * math.log10((1 + z) * interp(zz, dd, z)) for i, z in enumerate(zlist)]
        m = sum(r) / len(r)
        return sum((x - m) ** 2 for x in r)

    lo, hi = 0.15, 0.50
    g = (math.sqrt(5) - 1) / 2
    a, b = hi - g * (hi - lo), lo + g * (hi - lo)
    fa, fb = cost(a), cost(b)
    for _ in range(40):
        if fa < fb:
            hi, b, fb = b, a, fa
            a = hi - g * (hi - lo)
            fa = cost(a)
        else:
            lo, a, fa = a, b, fb
            b = lo + g * (hi - lo)
            fb = cost(b)
    return 0.5 * (lo + hi)


def lensing_h0(e2_true, om_sn, configs):
    """H0 a flat-ΛCDM time-delay analysis with Ω_m = om_sn returns for D_Δt from e2_true, per (z_l, z_s)."""
    out = []
    zt, dt = dc_table(e2_true, 2.6, dz=0.002)
    zl_, dl_ = dc_table(lambda z: om_sn * (1 + z) ** 3 + 1 - om_sn, 2.6, dz=0.002)
    for zl, zs in configs:
        def ddt(zs_, ds_):
            a, b = interp(zs_, ds_, zl), interp(zs_, ds_, zs)
            return a * b / (b - a)
        out.append({"z_l": zl, "z_s": zs, "H0": 100 * ddt(zl_, dl_) / ddt(zt, dt)})
    return out


# ---------------- direction (data, not a prediction)
def radec_to_gal(ra, dec):
    ra, dec = math.radians(ra), math.radians(dec)
    rag, decg, lncp = math.radians(192.85948), math.radians(27.12825), math.radians(122.93192)
    sb = math.sin(dec) * math.sin(decg) + math.cos(dec) * math.cos(decg) * math.cos(ra - rag)
    b = math.asin(sb)
    y = math.cos(dec) * math.sin(ra - rag)
    x = math.sin(dec) * math.cos(decg) - math.cos(dec) * math.sin(decg) * math.cos(ra - rag)
    l = lncp - math.atan2(y, x)
    return math.degrees(l) % 360, math.degrees(b)


def angsep(l1, b1, l2, b2):
    l1, b1, l2, b2 = map(math.radians, (l1, b1, l2, b2))
    c = math.sin(b1) * math.sin(b2) + math.cos(b1) * math.cos(b2) * math.cos(l1 - l2)
    return math.degrees(math.acos(max(-1, min(1, c))))


def _solve4(A, y):
    n = len(y)
    M = [row[:] + [y[i]] for i, row in enumerate(A)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(M[r][c]))
        M[c], M[p] = M[p], M[c]
        for r in range(n):
            if r != c:
                f = M[r][c] / M[c][c]
                M[r] = [M[r][k] - f * M[c][k] for k in range(n + 1)]
    return [M[i][n] / M[i][i] for i in range(n)]


def _inv4(A):
    n = len(A)
    cols = []
    for j in range(n):
        e = [1.0 if i == j else 0.0 for i in range(n)]
        cols.append(_solve4(A, e))
    return [[cols[j][i] for j in range(n)] for i in range(n)]


def pantheon_dipole(rows, zmin=0.023, zmax=0.15, hf_only=True):
    """Weighted least squares Δμ = a0 + d·n̂ on Pantheon+SH0ES Hubble-flow residuals (diagonal errors; covariance not used)."""
    h0, _ = pantheon_local_h0(rows)
    data = []
    seen = set()
    for r in rows:
        if hf_only and r["USED_IN_SH0ES_HF"] != "1":
            continue
        z = float(r["zHD"])
        if not zmin <= z <= zmax or r["CID"] in seen:
            continue
        seen.add(r["CID"])
        mu, err = float(r["MU_SH0ES"]), float(r["MU_SH0ES_ERR_DIAG"])
        l, b = radec_to_gal(float(r["RA"]), float(r["DEC"]))
        lr, br = math.radians(l), math.radians(b)
        n = (math.cos(br) * math.cos(lr), math.cos(br) * math.sin(lr), math.sin(br))
        dl = C * z * kin_factor(z) / h0
        res = mu - (5 * math.log10(dl) + 25)
        data.append((res, err, n))
    A = [[0.0] * 4 for _ in range(4)]
    y = [0.0] * 4
    for res, err, n in data:
        x = (1.0,) + n
        w = 1 / err ** 2
        for i in range(4):
            y[i] += w * x[i] * res
            for j in range(4):
                A[i][j] += w * x[i] * x[j]
    p = _solve4(A, y)
    cov = _inv4(A)
    d = p[1:]
    amp = math.sqrt(sum(v * v for v in d))
    # δH/H = −(ln10/5) Δμ; dipole in H points opposite to the Δμ dipole
    k = math.log(10) / 5
    amp_h = k * amp
    var_amp = sum(d[i] * d[j] * cov[i + 1][j + 1] for i in range(3) for j in range(3)) / amp ** 2
    lh = math.degrees(math.atan2(-d[1], -d[0])) % 360
    bh = math.degrees(math.asin(-d[2] / amp))
    return {"n_sne": len(data), "z_range": [zmin, zmax], "H0_monopole_kinematic": h0, "dipole_dH_over_H": amp_h,
            "dipole_dH_over_H_err": k * math.sqrt(var_amp), "direction_higher_H_l_deg": lh, "direction_higher_H_b_deg": bh,
            "covariance_used": "diagonal MU_SH0ES_ERR_DIAG only"}

import json, subprocess, sys
sys.path.insert(0, '/workspace/toe-data/engine/FSOT-2.1-Lean/vendor')
import fsot_compute as F
from mpmath import ln, fabs
H = float(100*(1+F.S_COSM*F.A_BLEED/F.A_IN))/100
Om = float(F.C_EFF*F.C_FACTOR*ln(F.PI)); wc = float((1-F.S_CHEM)*F.PHI*F.A_IN)
wnu = 0.14314 - 0.022383 - 0.12011  # Planck 2018 VI Table 1 Plik best fit (one 0.06 eV neutrino)
wb_cosmo = Om*H*H - wc - wnu
wb_leaf = float(fabs(F.S_COSM)*(1-F.S_CHEM)); eta_leaf = float(F.POOF**11/(F.PI*F.GAMMA))
DH = float(1/(F.PI**4*F.E**6)); NEFF = float(3+2*F.POOF*F.SUCTION); TAU = "878.4"
NSM = 3.04438852027702  # PRyMordial's own SM N_eff (run planck_check)
dN = f"{NEFF-NSM:.10f}"
def run(lab, mode, val, neff=dN):
    p = subprocess.run(["../venv/bin/python", "../run_prym.py", lab, mode, repr(val), neff, TAU, "0"], cwd="/workspace/toe-audit/bbn/PRyMordial",
                       env={"PYTHONPATH": ".", "PATH": "/usr/bin:/bin"}, capture_output=True, text=True)
    r = json.loads(p.stdout.strip().splitlines()[-1]); print(r, flush=True); return r
res = [run("planck_omega_b_sm_neff", "wb", 0.02237, "sm"), run("planck_omega_b", "wb", 0.02237),
       run("engine_eta_leaf", "eta", eta_leaf), run("engine_omega_b_leaf", "wb", wb_leaf), run("omega_m_h2_route", "wb", wb_cosmo)]
# D/H route: secant on ln eta so that PRyM D/H equals FSOT's D/H
import math
a, b = res[2], res[1]
x0, f0 = math.log(a["eta0b"]), math.log(a["DH_e5"]*1e-5/DH)
x1, f1 = math.log(b["eta0b"]), math.log(b["DH_e5"]*1e-5/DH)
for i in range(8):
    x2 = x1 - f1*(x1-x0)/(f1-f0)
    r = run(f"dh_route_iter{i}", "eta", math.exp(x2)); f2 = math.log(r["DH_e5"]*1e-5/DH)
    x0, f0, x1, f1 = x1, f1, x2, f2
    if abs(f2) < 2e-5: break
r["label"] = "dh_route"; res.append(r)
json.dump({"inputs": {"H0": H*100, "Omega_m": Om, "omega_c": wc, "omega_nu": wnu, "omega_b_cosmo": wb_cosmo, "omega_b_leaf": wb_leaf,
           "eta_leaf": eta_leaf, "D_H": DH, "N_eff": NEFF, "N_eff_sm_prym": NSM, "tau_n": float(TAU)}, "runs": res},
          open("/workspace/toe-audit/bbn/runs/results.json", "w"), indent=1)
print("done")

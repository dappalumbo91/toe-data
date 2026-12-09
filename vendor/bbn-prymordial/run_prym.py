"""Run PRyMordial (vallima/PRyMordial) for one input set. argv: label mode value deltaNeff_target tau_n smallnet
mode = eta (eta0b) | wb (Omega_b h^2). deltaNeff_target: target N_eff ('sm' to leave DeltaNeff=0)."""
import json, sys, time
lab, mode, val, neff, tau, small = sys.argv[1:7]
import PRyM.PRyM_init as I
I.verbose_flag = False
I.smallnet_flag = small == "1"
I.julia_flag = False
I.tau_n = float(tau) * I.second
if mode == "eta":
    I.eta0b = float(val); I.Omegabh2 = I.eta0b / I.Omegabh2_to_eta0b
else:
    I.Omegabh2 = float(val); I.eta0b = I.Omegabh2_to_eta0b * I.Omegabh2
if neff != "sm":
    I.DeltaNeff = float(neff)
import os
I.nacreii_flag = os.environ.get("NACRE") == "1"
I.ReloadKeyRates()
import PRyM.PRyM_main as M
t = time.time()
r = M.PRyMclass().PRyMresults()
out = dict(label=lab, mode=mode, input=float(val), eta0b=I.eta0b, Omegabh2=I.Omegabh2, DeltaNeff=I.DeltaNeff, tau_n=float(tau), smallnet=I.smallnet_flag, nacreii=I.nacreii_flag,
           Neff=float(r[0]), YP_CMB=float(r[3]), YP_BBN=float(r[4]), DH_e5=float(r[5]), He3H_e5=float(r[6]), Li7H_e10=float(r[7]), seconds=time.time()-t)
print(json.dumps(out))

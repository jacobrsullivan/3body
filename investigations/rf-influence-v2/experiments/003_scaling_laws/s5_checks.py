"""Checks that the report rests on. DEVELOPMENT DATA. Writes results/003_scaling_laws/checks.json."""
import json, os, warnings
import numpy as np
import pandas as pd
from sl_common import load, scoring_sample, load_curves, near_pairs, right_count, best_single_radius, OUT

warnings.simplefilter("ignore")
s = load(); S = scoring_sample(s); cur = load_curves(S.uid)
out = {"note": "DEVELOPMENT DATA of campaign 1; nothing here is a test result"}
# 1. near pairs and medians against REPORT_round4.md of campaign 1 (sections 1 and 4)
want = {"N2": (255, 185, 181, 218), "N3": (256, 185, 183, 201), "K": (128, 104, 106, 94), "U4": (244, 192, 213, None)}
chk = {}
for st, w in want.items():
    g = S[(S.set == st) & (S.role == "in_scope")]
    npf = near_pairs(cur[cur.uid.isin(g.uid)], g.set_index("uid").rho50)
    rR = right_count(npf, g.set_index("uid").P_R); rV = right_count(npf, g.set_index("uid").P_V)
    cut, rc = best_single_radius(npf, cur[cur.uid.isin(g.uid)].rho.unique())
    got = (rR[1], rR[0], rV[0], rc if w[3] is not None else None)
    chk[st] = {"near_pairs, right R, right V, right C0 (here)": got, "campaign 1": w, "equal": list(got) == list(w),
               "C0 cut": cut, "median x_R": float(g[g.rho50_code == 0].x_R.median()), "median x_V": float(g[g.rho50_code == 0].x_V.median())}
out["near_pairs_against_campaign_1"] = chk
# 2. recomputed scales of the reference orbits against the stored ones
f = s[s.ell_here.notna()]
out["orbits_integrated_here"] = int(len(f))
out["largest_closure_error_here"] = float(f.closure_here.max())
out["largest_closure_error_here_without_devR2b"] = float(f[f.set != "devR2b"].closure_here.max())
out["largest_rel_diff_ell"] = float((f.ell_here / f.ell - 1).abs().max())
enc = f.set.isin(["A", "devA", "devR2b"])
out["largest_rel_diff_d_min_outside_A_devA_devR2b"] = float((f[~enc].d_min_here / f[~enc].d_min - 1).abs().max())
out["largest_rel_diff_d_min_in_A_devA_devR2b (2,048 samples miss close approaches)"] = float((f[enc].d_min_here / f[enc].d_min - 1).abs().max())
out["largest_rel_diff_r_max"] = float((f.r_max_here / f.r_max - 1).abs().max())
# 3. counts
su = pd.read_csv(os.path.join(OUT, "candidates_summary.csv")); su = su[su.candidate != "one radius (constant)"]
out["candidates_scored"] = int(len(su))
for k in ("N2", "N3"):
    for t in ("LOGO", "LOSO", "in"):
        out[f"candidates ahead of rule R on {k} in share and abs median x, {t}"] = int(su[f"beats rule R on {k}, {t} (share and abs median x)"].sum())
out["ahead on both N2 and N3, LOGO"] = su[(su["beats rule R on N2, LOGO (share and abs median x)"] == 1) & (su["beats rule R on N3, LOGO (share and abs median x)"] == 1)].candidate.tolist()
out["ahead on both N2 and N3, LOSO"] = su[(su["beats rule R on N2, LOSO (share and abs median x)"] == 1) & (su["beats rule R on N3, LOSO (share and abs median x)"] == 1)].candidate.tolist()
sc = pd.read_csv(os.path.join(OUT, "candidates_scores.csv"))
base = sc[sc.scheme == "no fit here"]
g8 = ~base.left_out.str.startswith("G08h")
out["mean share right over the eight groups"] = {c: float(q.share_right.mean()) for c, q in base[g8].groupby("candidate")}
out["best candidate by mean share over eight groups, LOGO"] = su.sort_values("mean share right, 8 groups, LOGO", ascending=False)[["candidate", "mean share right, 8 groups, LOGO"]].head(3).values.tolist()
json.dump(out, open(os.path.join(OUT, "checks.json"), "w"), indent=1, default=str)
print(json.dumps(out, indent=1, default=str))

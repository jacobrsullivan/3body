"""Round 4 design, scout "rule", step 3b: candidate forms of the radius on ALL development data.

DESIGN PHASE of round 4. Every number here is HINDSIGHT on development orbits: the 512 in-scope
orbits of the six round-3 test sets and the 343 in-scope orbits of the seven earlier development
sets (r4_data.py). Nothing here is a test and no verdict attaches to any comparison. A form chosen
from these tables has to be frozen and tested on fresh families.

Reads results/130_round4_design/rule/candidates_per_orbit.csv (r4_candidates.py) and the share
curves of the orbits (through r4_data.py). Writes forms_tables.md, forms_summary.json and
forms_per_set.csv beside it. Nothing is integrated.

Statistics: r4_stats.py (the definitions of PROTOCOL_ROUND3.md section 2).
Leave-one-family-out: a form with one free number is fitted on six of the seven families and
scored on the seventh. Fit rule (fixed before the tables were looked at): the value, on a grid of
0.025 decades, with the largest mean over the fitting families of the share of near pairs right;
among equal values the one with the smallest mean of |median x|.
"""
import json
import math

import numpy as np
import pandas as pd

import r4_data as D
import r4_stats as S

ORDER = list(D.R3_SETS + D.DEV_SETS)
FAMILIES = ["opened", "case1", "case2", "equal_mass", "lagrange", "hier_retro", "hier_pro"]
C_E = 1.41
REG = "0.25_0.5_1"


def rad(lam):
    lam = np.asarray(lam, dtype=float)
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(lam > 0, 1.0 / np.sqrt(np.where(lam > 0, lam, 1.0)), np.inf)


class Data:
    def __init__(self):
        self.recs = D.all_records()
        c = pd.read_csv(D.OUT / "candidates_per_orbit.csv").set_index("key")
        assert (c["status"] == "ok").all()
        self.c = c.loc[[r["key"] for r in self.recs]].reset_index()
        self.set = np.array([r["set"] for r in self.recs])
        self.family = np.array([r["family"] for r in self.recs])
        self.rho50 = np.array([r["rho50"] for r in self.recs])
        self.code = np.array([r["code"] for r in self.recs])
        po, pr, py = [], [], []
        for i, r in enumerate(self.recs):
            rr, yes = S.near_pairs(r)
            po += [i] * len(rr)
            pr += list(rr)
            py += list(yes)
        self.po, self.pr, self.py = np.array(po), np.array(pr), np.array(py, dtype=bool)
        self.n_near = np.bincount(self.po, minlength=len(self.recs))

    def right(self, pred):
        """near pairs right per orbit"""
        p = np.asarray(pred, dtype=float)
        ok = (self.pr <= p[self.po]) == self.py
        ok &= ~np.isnan(p[self.po])
        return np.bincount(self.po, weights=ok, minlength=len(self.recs))

    def x(self, pred):
        p = np.asarray(pred, dtype=float)
        with np.errstate(divide="ignore", invalid="ignore"):
            x = np.log10(self.rho50 / p)
        x[(self.code != 0) | ~np.isfinite(p) | (p <= 0)] = np.nan
        return x

    def stats(self, pred, mask):
        x = self.x(pred)[mask]
        x = x[np.isfinite(x)]
        k, n = self.right(pred)[mask].sum(), self.n_near[mask].sum()
        out = {"orbits": int(mask.sum()), "with_x": int(len(x)), "near_pairs": int(n), "near_right": int(k), "share": float(k / n) if n else math.nan}
        if len(x):
            q16, q50, q84 = np.percentile(x, [16, 50, 84])
            out.update({"median_x": float(q50), "half_width": float((q84 - q16) / 2), "within_factor_2": int((np.abs(x) <= math.log10(2)).sum())})
        else:
            out.update({"median_x": math.nan, "half_width": math.nan, "within_factor_2": 0})
        return out


def forms(dt):
    """name -> (label, function of the free number, grid or None). A fixed candidate has grid None."""
    c = dt.c
    E = c["E_perp"].to_numpy(float)
    rg = rad(c["lam_all_" + REG])
    rgK = rad(c["lam_K_" + REG])
    rgS = rad(c["lam_S_" + REG])
    r1 = rad(c["lam_all_1_1_1"])
    r1K = rad(c["lam_K_1_1_1"])
    cov = c["rho_cov"].to_numpy(float)
    s2, sf = c["reg_rho_S2"].to_numpy(float), c["reg_rho_self"].to_numpy(float)
    rgm, Erms = rad(c["lam_mean_all"]), c["E_rms"].to_numpy(float)
    rgmK = rad(c["lam_mean_K"])
    grid = 10.0 ** np.arange(-1.5, 1.5001, 0.025)
    fx = {}
    fx["P4"] = ("P3* = min(rho_geo, 1.41 / E_perp), basis-free cloud (the round-3 form, constants unchanged)", lambda _=None: np.minimum(rg, C_E / E), None)
    fx["reg_P"] = ("registered P of round 3 (frozen basis, 128 directions)", lambda _=None: c["reg_P"].to_numpy(float), None)
    fx["rho_geo4"] = ("rho_geo without the cap, basis-free cloud", lambda _=None: rg, None)
    fx["PK"] = ("PK = min(rho_geo without sign-definite lines, 1.41 / E_perp)", lambda _=None: np.minimum(rgK, C_E / E), None)
    fx["rho_geoK"] = ("rho_geo without sign-definite lines, no cap", lambda _=None: rgK, None)
    fx["PS"] = ("min(rho_geo with single-mode lines only, 1.41 / E_perp)", lambda _=None: np.minimum(rgS, C_E / E), None)
    fx["rho_S2"] = ("rho_S2 (estimate of rounds 1 and 2; closed form, no tuned number)", lambda _=None: s2, None)
    fx["rho_self"] = ("rho_self (closed form, no tuned number)", lambda _=None: sf, None)
    fx["cov"] = ("rho_cov x 0.637, basis-free cloud, no cap", lambda _=None: 0.637 * cov, None)
    fx["cov_cap"] = ("min(rho_cov x 0.637, 1.41 / E_perp), basis-free cloud", lambda _=None: np.minimum(0.637 * cov, C_E / E), None)
    fx["closed"] = ("min(rho_geo of the mean ray, 1.41 / E_rms): closed form, no cloud", lambda _=None: np.minimum(rgm, C_E / Erms), None)
    fx["PU"] = ("PU = min(rho_geo with ONE fraction 1/4 for every order and without sign-definite lines, 1.41 / E_perp)",
                lambda _=None: np.minimum(0.5 * r1K, C_E / E), None)
    fx["PU_all"] = ("min(rho_geo with one fraction 1/4 for every order, all lines, 1.41 / E_perp)", lambda _=None: np.minimum(0.5 * r1, C_E / E), None)
    fx["PU_nocap"] = ("rho_geo with one fraction 1/4 for every order and without sign-definite lines, no cap", lambda _=None: 0.5 * r1K, None)
    fx["PU_C1"] = ("min(rho_geo with one fraction 1/4 and without sign-definite lines, 1 / E_perp)", lambda _=None: np.minimum(0.5 * r1K, 1.0 / E), None)
    for f in ("0.25_0.25_1", "0.25_0.5_0.5", "0.15_0.5_1", "0.4_0.5_1"):
        fx["PK_f" + f] = ("min(rho_geo without sign-definite lines, fractions %s, 1.41 / E_perp)" % f.replace("_", ", "),
                          (lambda v: (lambda _=None: np.minimum(v, C_E / E)))(rad(c["lam_K_" + f])), None)
    for cc in (0.71, 1.0, 2.0):
        fx["P4_C%g" % cc] = ("min(rho_geo, %g / E_perp)" % cc, (lambda v: (lambda _=None: np.minimum(rg, v / E)))(cc), None)
    for cc in (0.71, 1.0):
        fx["PK_C%g" % cc] = ("min(rho_geo without sign-definite lines, %g / E_perp)" % cc, (lambda v: (lambda _=None: np.minimum(rgK, v / E)))(cc), None)
    for col in c.columns:
        if col.startswith("lam_all_") and col[8:] not in (REG, "hi", "lo") and not col.startswith("lam_all_mean"):
            f = col[8:]
            fx["P4_f" + f] = ("min(rho_geo with fractions %s, 1.41 / E_perp)" % f.replace("_", ", "),
                              (lambda v: (lambda _=None: np.minimum(v, C_E / E)))(rad(c[col])), None)
    ft = {}
    ft["P4_Cfit"] = ("min(rho_geo, C / E_perp), C fitted", lambda C: np.minimum(rg, C / E), grid)
    ft["PK_Cfit"] = ("min(rho_geo without sign-definite lines, C / E_perp), C fitted", lambda C: np.minimum(rgK, C / E), grid)
    ft["cap_fit"] = ("C / E_perp alone, C fitted", lambda C: C / E, grid)
    ft["geo_fit"] = ("c x rho_geo (no cap), c fitted", lambda a: a * rg, grid)
    ft["first_fit"] = ("min(c x rho_geo with every fraction 1, 1.41 / E_perp), c fitted", lambda a: np.minimum(a * r1, C_E / E), grid)
    ft["firstK_fit"] = ("min(c x rho_geo without sign-definite lines and with every fraction 1, 1.41 / E_perp), c fitted", lambda a: np.minimum(a * r1K, C_E / E), grid)
    ft["PU_Cfit"] = ("min(rho_geo with one fraction 1/4 and without sign-definite lines, C / E_perp), C fitted", lambda C: np.minimum(0.5 * r1K, C / E), grid)
    ft["PUall_Cfit"] = ("min(rho_geo with one fraction 1/4, all lines, C / E_perp), C fitted", lambda C: np.minimum(0.5 * r1, C / E), grid)
    ft["S2_fit"] = ("c x rho_S2, c fitted", lambda a: a * s2, grid)
    ft["self_fit"] = ("c x rho_self, c fitted", lambda a: a * sf, grid)
    ft["cov_fit"] = ("c x rho_cov (no cap), c fitted", lambda a: a * cov, grid)
    ft["cov_cap_fit"] = ("min(c x rho_cov, 1.41 / E_perp), c fitted", lambda a: np.minimum(a * cov, C_E / E), grid)
    ft["closed_fit"] = ("min(c x rho_geo of the mean ray, 1.41 / E_rms), c fitted (closed form)", lambda a: np.minimum(a * rgm, C_E / Erms), grid)
    ft["closedK_fit"] = ("min(c x rho_geo of the mean ray without sign-definite lines, 1.41 / E_rms), c fitted (closed form)", lambda a: np.minimum(a * rgmK, C_E / Erms), grid)
    ft["one_radius"] = ("one radius for every orbit, fitted", lambda a: np.full(len(E), a * 0.01), grid)
    return fx, ft


def fit(dt, fn, grid, fam_mask):
    """Best grid value on the families of fam_mask (dict family -> mask)."""
    best = None
    for v in grid:
        p = fn(v)
        k = dt.right(p)
        x = dt.x(p)
        shares, meds = [], []
        for m in fam_mask.values():
            shares.append(k[m].sum() / dt.n_near[m].sum())
            xx = x[m]
            xx = xx[np.isfinite(xx)]
            meds.append(abs(np.median(xx)) if len(xx) else 9.0)
        key = (round(float(np.mean(shares)), 9), -float(np.mean(meds)))
        if best is None or key > best[0]:
            best = (key, float(v))
    return best[1], best[0][0]


def f3(v, sign=True):
    return "-" if v is None or not math.isfinite(v) else (f"{v:+.3f}" if sign else f"{v:.3f}")


def main():
    dt = Data()
    fx, ft = forms(dt)
    masks = {s: dt.set == s for s in ORDER}
    fam = {f: dt.family == f for f in FAMILIES}
    allm = np.ones(len(dt.recs), dtype=bool)
    out = {"orbits": int(len(dt.recs)), "per_set": {s: int(m.sum()) for s, m in masks.items()}, "per_family": {f: int(m.sum()) for f, m in fam.items()},
           "fixed": {}, "fitted": {}}
    md = ["# Candidate forms of the radius on all development data: tables\n",
          "Built by `experiments/130_round4_design/rule/r4_forms.py`. **Every comparison below is hindsight on development data** "
          f"({len(dt.recs)} in-scope orbits: the six round-3 test sets and seven earlier development sets). No verdict attaches. "
          "x = log10(measured rho_50 / predicted radius); half width = half of the 16 % to 84 % range of x; a near pair is an (orbit, rung) pair "
          "with the rung within half a decade of the orbit's rho_50.\n"]
    # check against the frozen reports
    chk = {}
    for s in D.R3_SETS:
        j = json.loads((D.RUN / s / "analysis" / f"r3_analysis_{s}.json").read_text())["candidates"]["PE"]
        st = dt.stats(fx["reg_P"][1](), masks[s])
        got = None
        for k in ("near_right_share", "share_near_right", "near"):
            if isinstance(j, dict) and k in j:
                got = j[k]
        chk[s] = {"mine": st, "frozen_keys": list(j.keys())[:12] if isinstance(j, dict) else None}
    out["check_frozen_keys"] = {s: v["frozen_keys"] for s, v in chk.items()}

    # ---- fixed candidates
    per_set_rows = []
    for name, (label, fn, _) in fx.items():
        p = fn()
        r = {"label": label, "sets": {s: dt.stats(p, m) for s, m in masks.items()}, "families": {f: dt.stats(p, m) for f, m in fam.items()},
             "pooled": dt.stats(p, allm)}
        r["mean_family_share"] = float(np.mean([r["families"][f]["share"] for f in FAMILIES]))
        r["mean_family_abs_median"] = float(np.mean([abs(r["families"][f]["median_x"]) for f in FAMILIES]))
        r["max_family_abs_median"] = float(np.max([abs(r["families"][f]["median_x"]) for f in FAMILIES]))
        r["mean_family_half_width"] = float(np.mean([r["families"][f]["half_width"] for f in FAMILIES]))
        out["fixed"][name] = r
        for s in ORDER:
            per_set_rows.append({"candidate": name, "set": s, **r["sets"][s]})
    pd.DataFrame(per_set_rows).to_csv(D.OUT / "forms_per_set.csv", index=False)

    def table(key, title, sign):
        md.append(f"**{title}**\n")
        md.append("| Candidate | " + " | ".join(ORDER) + " |\n|---|" + "---|" * len(ORDER))
        for name, r in out["fixed"].items():
            md.append(f"| {r['label']} | " + " | ".join(f3(r["sets"][s][key], sign) for s in ORDER) + " |")
        md.append("")

    md.append("## 1. Fixed candidates, per set\n")
    md.append("Sets: A, D, C2, L, H, U are the round-3 test sets; devA (opened family), devD (`roadmap_case1`), devC2 and devC2p (`roadmap_case2`), devR2b (equal masses), "
              "devL (Lagrange), devH (hier114) the earlier development sets. In-scope orbits per set: " + ", ".join(f"{s} {int(m.sum())}" for s, m in masks.items()) + ".\n")
    table("median_x", "Median x", True)
    table("half_width", "Half width of x", False)
    table("share", "Share of near pairs right", False)
    md.append("**Per family and pooled** (a family pools its sets; 'mean of families' weights the seven families alike)\n")
    md.append("| Candidate | share of near pairs right: " + " | ".join(FAMILIES) + " | mean of families | all orbits pooled | mean of abs(median x) over families | largest abs(median x) of a family | mean half width |\n|---|" + "---|" * (len(FAMILIES) + 5))
    for name, r in out["fixed"].items():
        md.append(f"| {r['label']} | " + " | ".join(f3(r["families"][f]["share"], False) for f in FAMILIES)
                  + f" | {r['mean_family_share']:.3f} | {r['pooled']['share']:.3f} | {r['mean_family_abs_median']:.3f} | {r['max_family_abs_median']:.3f} | {r['mean_family_half_width']:.3f} |")
    md.append("")
    md.append("| Candidate | median x: " + " | ".join(FAMILIES) + " |\n|---|" + "---|" * len(FAMILIES))
    for name, r in out["fixed"].items():
        md.append(f"| {r['label']} | " + " | ".join(f3(r["families"][f]["median_x"]) for f in FAMILIES) + " |")
    md.append("")

    # ---- fitted forms: all families, own family, leave one family out
    md.append("## 2. Forms with one fitted number: fitted on all seven families, on each family alone, and with one family left out\n")
    md.append("Fit rule: see the head of `r4_forms.py`. 'Own' is the value that suits a family alone; the spread of the 'own' values says how far one number can serve every family. "
              "'Left out' scores a family with the value fitted on the six others.\n")
    for name, (label, fn, grid) in ft.items():
        v_all, sh_all = fit(dt, fn, grid, fam)
        r = {"label": label, "fitted_on_all": v_all, "mean_family_share_fitted_on_all": sh_all, "own": {}, "left_out": {}}
        for f in FAMILIES:
            v_own, _ = fit(dt, fn, grid, {f: fam[f]})
            v_lo, _ = fit(dt, fn, grid, {g: m for g, m in fam.items() if g != f})
            r["own"][f] = {"value": v_own, **dt.stats(fn(v_own), fam[f])}
            r["left_out"][f] = {"value": v_lo, **dt.stats(fn(v_lo), fam[f])}
        r["lofo_mean_share"] = float(np.mean([r["left_out"][f]["share"] for f in FAMILIES]))
        r["lofo_mean_abs_median"] = float(np.mean([abs(r["left_out"][f]["median_x"]) for f in FAMILIES]))
        r["lofo_max_abs_median"] = float(np.max([abs(r["left_out"][f]["median_x"]) for f in FAMILIES]))
        r["lofo_mean_half_width"] = float(np.mean([r["left_out"][f]["half_width"] for f in FAMILIES]))
        r["own_spread_decades"] = float(np.log10(max(r["own"][f]["value"] for f in FAMILIES) / min(r["own"][f]["value"] for f in FAMILIES)))
        r["sets_fitted_on_all"] = {s: dt.stats(fn(v_all), m) for s, m in masks.items()}
        out["fitted"][name] = r
        md.append(f"**{label}.** Fitted on all seven families: {v_all:.3g}.\n")
        md.append("| | " + " | ".join(FAMILIES) + " |\n|---|" + "---|" * len(FAMILIES))
        md.append("| own value | " + " | ".join(f"{r['own'][f]['value']:.3g}" for f in FAMILIES) + " |")
        md.append("| value fitted with the family left out | " + " | ".join(f"{r['left_out'][f]['value']:.3g}" for f in FAMILIES) + " |")
        md.append("| left out: median x | " + " | ".join(f3(r["left_out"][f]["median_x"]) for f in FAMILIES) + " |")
        md.append("| left out: half width of x | " + " | ".join(f3(r["left_out"][f]["half_width"], False) for f in FAMILIES) + " |")
        md.append("| left out: share of near pairs right | " + " | ".join(f3(r["left_out"][f]["share"], False) for f in FAMILIES) + " |")
        md.append(f"\nLeft out, mean over the seven families: share {r['lofo_mean_share']:.3f}, abs(median x) {r['lofo_mean_abs_median']:.3f} (largest {r['lofo_max_abs_median']:.3f}), "
                  f"half width {r['lofo_mean_half_width']:.3f}. Spread of the own values: {r['own_spread_decades']:.2f} decades.\n")

    md.append("**Summary of section 2** (left-out scores; mean over the seven families)\n")
    md.append("| Form | fitted on all | spread of the own values, decades | share of near pairs right | abs(median x) | largest abs(median x) | half width |\n|---|---|---|---|---|---|---|")
    for name, r in out["fitted"].items():
        md.append(f"| {r['label']} | {r['fitted_on_all']:.3g} | {r['own_spread_decades']:.2f} | {r['lofo_mean_share']:.3f} | {r['lofo_mean_abs_median']:.3f} | {r['lofo_max_abs_median']:.3f} | {r['lofo_mean_half_width']:.3f} |")
    md.append("\nThe same four numbers for the fixed candidates (no number fitted here; their constants were tuned in round 3 on the opened family and on the Lagrange family):\n")
    md.append("| Candidate | share of near pairs right, mean of families | abs(median x), mean of families | largest | half width, mean |\n|---|---|---|---|---|")
    for name in ("P4", "PU", "PU_all", "PU_nocap", "PU_C1", "PK", "rho_geo4", "rho_geoK", "rho_S2", "rho_self", "cov", "cov_cap", "closed", "P4_C1", "PK_C1", "P4_C0.71", "PK_C0.71"):
        r = out["fixed"][name]
        md.append(f"| {r['label']} | {r['mean_family_share']:.3f} | {r['mean_family_abs_median']:.3f} | {r['max_family_abs_median']:.3f} | {r['mean_family_half_width']:.3f} |")
    md.append("")

    # ---- two numbers at once: the factor on rho_geo (every fraction 1) and the cap constant
    md.append("## 2b. Two numbers fitted at once, with one family left out\n")
    md.append("Form: min(c x rho_geo with every fraction 1, C / E_perp), with and without the sign-definite lines; c on a grid of 0.025 decades from 0.25 to 1.26, "
              "C on a grid of 0.05 decades from 0.4 to 3.2; the same fit rule. A uniform fraction f for every order is c squared.\n")
    cgrid = 10.0 ** np.arange(-0.6, 0.1001, 0.025)
    Cgrid = 10.0 ** np.arange(-0.4, 0.5001, 0.05)
    c_ = dt.c
    E_ = c_["E_perp"].to_numpy(float)
    out["joint"] = {}
    for tag, base in (("without sign-definite lines", rad(c_["lam_K_1_1_1"])), ("all lines", rad(c_["lam_all_1_1_1"]))):
        pre = {}
        for a in cgrid:
            for C in Cgrid:
                p = np.minimum(a * base, C / E_)
                pre[(a, C)] = (dt.right(p), dt.x(p))

        def jfit(fams):
            best = None
            for (a, C), (k, x) in pre.items():
                shares, meds = [], []
                for f in fams:
                    m = fam[f]
                    shares.append(k[m].sum() / dt.n_near[m].sum())
                    xx = x[m]
                    xx = xx[np.isfinite(xx)]
                    meds.append(abs(np.median(xx)))
                key = (round(float(np.mean(shares)), 9), -float(np.mean(meds)))
                if best is None or key > best[0]:
                    best = (key, (float(a), float(C)))
            return best[1]
        r = {"all": jfit(FAMILIES), "left_out": {}, "own": {}}
        for f in FAMILIES:
            a, C = jfit([g for g in FAMILIES if g != f])
            r["left_out"][f] = {"c": a, "C": C, **dt.stats(np.minimum(a * base, C / E_), fam[f])}
            a, C = jfit([f])
            r["own"][f] = {"c": a, "C": C}
        r["lofo_mean_share"] = float(np.mean([r["left_out"][f]["share"] for f in FAMILIES]))
        r["lofo_mean_abs_median"] = float(np.mean([abs(r["left_out"][f]["median_x"]) for f in FAMILIES]))
        r["lofo_max_abs_median"] = float(np.max([abs(r["left_out"][f]["median_x"]) for f in FAMILIES]))
        r["lofo_mean_half_width"] = float(np.mean([r["left_out"][f]["half_width"] for f in FAMILIES]))
        out["joint"][tag] = r
        md.append(f"**{tag}.** Fitted on all seven families: c = {r['all'][0]:.3g} (fraction {r['all'][0] ** 2:.2f}), C = {r['all'][1]:.3g}.\n")
        md.append("| | " + " | ".join(FAMILIES) + " |\n|---|" + "---|" * len(FAMILIES))
        md.append("| own (c, C) | " + " | ".join(f"{r['own'][f]['c']:.2f}, {r['own'][f]['C']:.2f}" for f in FAMILIES) + " |")
        md.append("| (c, C) fitted with the family left out | " + " | ".join(f"{r['left_out'][f]['c']:.2f}, {r['left_out'][f]['C']:.2f}" for f in FAMILIES) + " |")
        md.append("| left out: median x | " + " | ".join(f3(r["left_out"][f]["median_x"]) for f in FAMILIES) + " |")
        md.append("| left out: half width of x | " + " | ".join(f3(r["left_out"][f]["half_width"], False) for f in FAMILIES) + " |")
        md.append("| left out: share of near pairs right | " + " | ".join(f3(r["left_out"][f]["share"], False) for f in FAMILIES) + " |")
        md.append(f"\nLeft out, mean over the seven families: share {r['lofo_mean_share']:.3f}, abs(median x) {r['lofo_mean_abs_median']:.3f} (largest {r['lofo_max_abs_median']:.3f}), "
                  f"half width {r['lofo_mean_half_width']:.3f}.\n")

    # ---- the choice of the FORM itself, with one family left out
    md.append("## 2c. Choosing the form with one family left out\n")
    md.append("The leave-one-family-out scores above protect a fitted number, not the choice of the form, which was made with all seven families in view. "
              "Here the form is chosen without the left-out family as well: for each family, each of six forms is fitted (where it has a number) on the six other families, "
              "the form with the largest mean share of near pairs right on those six is taken, and it is scored on the family left out.\n")
    pool = {"P3* (fixed)": ("P4", None), "PK (fixed)": ("PK", None), "min(c x rho_geo, every fraction 1, all lines; 1.41 / E_perp)": (None, "first_fit"),
            "min(c x rho_geo, every fraction 1, no sign-definite lines; 1.41 / E_perp)": (None, "firstK_fit"), "min(c x rho_cov, 1.41 / E_perp)": (None, "cov_cap_fit"),
            "c x rho_S2": (None, "S2_fit")}
    out["nested"] = {}
    md.append("| Family left out | form chosen on the six others | its mean share on the six | runner-up and its mean share | number fitted | left out: share of near pairs right | median x | half width |\n|---|---|---|---|---|---|---|---|")
    for f in FAMILIES:
        train = {g: m for g, m in fam.items() if g != f}
        scored = []
        for lab, (fixed, fitted) in pool.items():
            if fixed:
                pr = fx[fixed][1]()
                val = None
            else:
                val, _ = fit(dt, ft[fitted][1], ft[fitted][2], train)
                pr = ft[fitted][1](val)
            k = dt.right(pr)
            sh = float(np.mean([k[m].sum() / dt.n_near[m].sum() for m in train.values()]))
            scored.append((sh, lab, val, pr))
        scored.sort(key=lambda z: -z[0])
        sh, lab, val, pr = scored[0]
        st = dt.stats(pr, fam[f])
        out["nested"][f] = {"chosen": lab, "train_share": sh, "runner_up": scored[1][1], "runner_up_share": scored[1][0], "value": val, **st}
        md.append(f"| {f} | {lab} | {sh:.3f} | {scored[1][1]}: {scored[1][0]:.3f} | {'-' if val is None else '%.3g' % val} | {st['share']:.3f} | {f3(st['median_x'])} | {f3(st['half_width'], False)} |")
    nm = out["nested"]
    out["nested_mean_share"] = float(np.mean([nm[f]["share"] for f in FAMILIES]))
    out["nested_mean_abs_median"] = float(np.mean([abs(nm[f]["median_x"]) for f in FAMILIES]))
    md.append(f"\nMean over the seven left-out families: share {out['nested_mean_share']:.3f}, abs(median x) {out['nested_mean_abs_median']:.3f}. "
              f"The same means for the fixed P3*: {out['fixed']['P4']['mean_family_share']:.3f} and {out['fixed']['P4']['mean_family_abs_median']:.3f}.\n")

    # ---- paired differences against P4, bootstrap over orbits inside each family
    md.append("## 3. Paired differences in the share of near pairs right: candidate minus P3*\n")
    md.append("95 % percentile intervals from 2,000 resamples of the orbits of a family (orbits resampled; neighbouring orbits resemble each other, so the intervals are too narrow). Reported; no verdict.\n")
    rng = np.random.default_rng([130, 3])
    base = fx["P4"][1]()
    kb = dt.right(base)
    pairs = {"PU": fx["PU"][1](), "PU_all": fx["PU_all"][1](), "PK": fx["PK"][1](), "PK_C1": fx["PK_C1"][1](), "P4_C1": fx["P4_C1"][1](), "rho_S2": fx["rho_S2"][1](), "cov_cap": fx["cov_cap"][1](), "closed": fx["closed"][1](),
             "reg_P": fx["reg_P"][1]()}
    out["paired_vs_P4"] = {}
    md.append("| Candidate minus P3* | " + " | ".join(FAMILIES) + " |\n|---|" + "---|" * len(FAMILIES))
    for name, p in pairs.items():
        kc = dt.right(p)
        cells, out["paired_vs_P4"][name] = [], {}
        for f in FAMILIES:
            idx = np.nonzero(fam[f])[0]
            d0 = (kc[idx].sum() - kb[idx].sum()) / dt.n_near[idx].sum()
            draws = rng.integers(0, len(idx), size=(2000, len(idx)))
            dd = (kc[idx][draws].sum(axis=1) - kb[idx][draws].sum(axis=1)) / dt.n_near[idx][draws].sum(axis=1)
            lo, hi = np.percentile(dd, [2.5, 97.5])
            out["paired_vs_P4"][name][f] = {"difference": float(d0), "lo": float(lo), "hi": float(hi)}
            cells.append(f"{d0:+.3f} [{lo:+.3f}, {hi:+.3f}]")
        md.append(f"| {out['fixed'][name]['label']} | " + " | ".join(cells) + " |")
    md.append("")

    # ---- the hierarchical families along X
    md.append("## 4. The two hierarchical families along the period ratio X\n")
    c = dt.c
    X = c["X"].to_numpy(float)
    E = c["E_perp"].to_numpy(float)
    cands = {"P3*": fx["P4"][1](), "PU": fx["PU"][1](), "PU, all lines": fx["PU_all"][1](), "PK": fx["PK"][1](), "PK, C = 0.71": fx["PK_C0.71"][1](), "P3*, C = 0.71": fx["P4_C0.71"][1](), "1.41 / E_perp": C_E / E, "rho_S2": fx["rho_S2"][1](),
             "rho_cov x 0.637": fx["cov"][1]()}
    out["along_X"] = {}
    for label, fam_name, edges in (("prograde (set U)", "hier_pro", [3, 4, 5.5, 7, 9]), ("retrograde (sets H and devH)", "hier_retro", [1, 1.5, 2.5, 4, 5.5, 9])):
        md.append(f"**{label}**: median x per band of X\n")
        md.append("| Band of X | orbits | median rho_50 | sign-definite line carries the level of rho_geo (orbits) | " + " | ".join(cands) + " | median log10(rho_50 x E_perp) |\n|---|---|---|---|" + "---|" * (len(cands) + 1))
        out["along_X"][fam_name] = []
        for lo, hi in zip(edges[:-1], edges[1:]):
            m = fam[fam_name] & (X >= lo) & ((X < hi) | ((hi == edges[-1]) & (X <= hi)))
            if not m.any():
                continue
            row = {"band": f"{lo:g} to {hi:g}", "orbits": int(m.sum()), "median_rho50": float(np.median(dt.rho50[m])),
                   "definite_main": int((c.loc[m, "main_all_class"] == "definite").sum()),
                   "log10_rho50_E": float(np.median(np.log10(dt.rho50[m] * E[m])))}
            for k, p in cands.items():
                xx = dt.x(p)[m]
                row[k] = float(np.nanmedian(xx))
            out["along_X"][fam_name].append(row)
            md.append(f"| {row['band']} | {row['orbits']} | {row['median_rho50']:.3g} | {row['definite_main']} | " + " | ".join(f3(row[k]) for k in cands) + f" | {row['log10_rho50_E']:+.3f} |")
        md.append("")

    # ---- which lines carry the level, per set
    md.append("## 5. Which resonance line carries the level of rho_geo, per set\n")
    md.append("'Carries the level': the line that gives the level for most of the rays (by weight) whose level lies between the levels read at the shares 0.45 and 0.55. "
              "Classes: single (one mode alone), indefinite (sigma_1 k_1 sigma_2 k_2 > 0), sign-definite (sigma_1 k_1 sigma_2 k_2 < 0).\n")
    md.append("| Set | orbits | Krein signs (sigma_1, sigma_2): count | single | indefinite | sign-definite | orbits whose rho_geo changes when sign-definite lines are left out | median log10(rho_geo without them / rho_geo) on those | cap binds for P3* | for PK | for PU |\n|---|---|---|---|---|---|---|---|---|---|---|")
    out["lines"] = {}
    rg, rgK = rad(c["lam_all_" + REG]), rad(c["lam_K_" + REG])
    for s, m in masks.items():
        g = c[m]
        sig = (g["sigma_1"].astype(int).astype(str) + "," + g["sigma_2"].astype(int).astype(str)).value_counts().to_dict()
        cls = g["main_all_class"].value_counts().to_dict()
        ch = m & (np.abs(rgK / rg - 1) > 1e-9)
        with np.errstate(divide="ignore"):
            medch = float(np.median(np.log10(rgK[ch] / rg[ch]))) if ch.any() else math.nan
        row = {"orbits": int(m.sum()), "signs": sig, "classes": cls, "changed": int(ch.sum()), "median_log_ratio_changed": medch,
               "cap_binds_P4": int((C_E / E[m] < rg[m]).sum()), "cap_binds_PK": int((C_E / E[m] < rgK[m]).sum()),
               "cap_binds_PU": int((C_E / E[m] < 0.5 * rad(c.loc[m, "lam_K_1_1_1"])).sum()),
               "rho_geoK_infinite": int(np.isinf(rgK[m]).sum())}
        out["lines"][s] = row
        md.append(f"| {s} | {row['orbits']} | " + "; ".join(f"({k}): {v}" for k, v in sig.items()) + f" | {cls.get('single', 0)} | {cls.get('indefinite', 0)} | {cls.get('definite', 0)} | "
                  f"{row['changed']} | {f3(medch)} | {row['cap_binds_P4']} | {row['cap_binds_PK']} | {row['cap_binds_PU']} |")
    md.append("")

    # ---- the cap constant where the cap could matter
    md.append("## 6. The constant of the cap, family by family\n")
    md.append("For the orbits on which the cap could be the smaller radius (rho_geo without sign-definite lines times E_perp above 0.6): the median of rho_50 x E_perp is the constant C that "
              "would put the median x of C / E_perp at 0 there.\n")
    md.append("| Set | such orbits | of in-scope | median rho_50 x E_perp | half width of log10(rho_50 x E_perp) | half width of log10 rho_50 on the same orbits |\n|---|---|---|---|---|---|")
    out["cap_constant"] = {}
    for s, m in masks.items():
        mm = m & (rgK * E > 0.6) & (dt.code == 0)
        if mm.sum() < 5:
            continue
        v = np.log10(dt.rho50[mm] * E[mm])
        lr = np.log10(dt.rho50[mm])
        row = {"orbits": int(mm.sum()), "of": int(m.sum()), "C": float(10 ** np.median(v)), "half_width": float((np.percentile(v, 84) - np.percentile(v, 16)) / 2),
               "half_width_rho50": float((np.percentile(lr, 84) - np.percentile(lr, 16)) / 2)}
        out["cap_constant"][s] = row
        md.append(f"| {s} | {row['orbits']} | {row['of']} | {row['C']:.2f} | {row['half_width']:.3f} | {row['half_width_rho50']:.3f} |")
    md.append("")
    # ---- one refitted radius per set (not a prediction: fitted on the outcomes it is scored on)
    md.append("## 7. For reference: one radius per set, refitted on the outcomes of the set (C0 of round 3)\n")
    md.append("| | " + " | ".join(ORDER) + " |\n|---|" + "---|" * len(ORDER))
    out["C0"] = {}
    cells_c, cells_s, cells_p, cells_u = [], [], [], []
    for s, m in masks.items():
        recs = [r for r, k in zip(dt.recs, m) if k]
        ladders = {tuple(np.round(r["rungs"], 12)) for r in recs}
        cut, k = S.best_cut(recs)
        out["C0"][s] = {"cut": cut, "share": k / int(dt.n_near[m].sum()), "ladders": len(ladders)}
        cells_c.append(f"{cut:.3g}")
        cells_s.append(f"{out['C0'][s]['share']:.3f}")
        cells_p.append(f"{out['fixed']['P4']['sets'][s]['share'] - out['C0'][s]['share']:+.3f}")
        cells_u.append(f"{out['fixed']['PU']['sets'][s]['share'] - out['C0'][s]['share']:+.3f}")
    md.append("| best single radius | " + " | ".join(cells_c) + " |")
    md.append("| its share of near pairs right | " + " | ".join(cells_s) + " |")
    md.append("| P3* minus it | " + " | ".join(cells_p) + " |")
    md.append("| PU minus it | " + " | ".join(cells_u) + " |")
    md.append("\nSets devD, devL hold orbits measured on two ladders; the cuts are taken on the union of their rungs.\n")

    # ---- the order limit of the lines
    fo = D.OUT / "candidates_orders_per_orbit.csv"
    if fo.exists():
        co = pd.read_csv(fo).set_index("key").loc[[r["key"] for r in dt.recs]].reset_index()
        md.append("## 8. The largest order of a line that is counted (one fraction 1/4, cap 1.41 / E_perp)\n")
        md.append("'Without sign-definite lines' is PU at the order limit 4. Lines of order 5 and 6 are formed from the stored angles; the frozen twist calculation checks nearness to lines of order at most 4 only.\n")
        md.append("| Lines | order limit | share of near pairs right: " + " | ".join(FAMILIES) + " | mean of families | mean abs(median x) | largest abs(median x) | mean half width | median x: " + " | ".join(FAMILIES) + " |\n|---|---|" + "---|" * (2 * len(FAMILIES) + 4))
        out["orders"] = {}
        for name, lab in (("K", "without sign-definite lines"), ("all", "all lines")):
            for cap in (2, 3, 4, 5, 6):
                pr = np.minimum(0.5 * rad(co[f"lam_{name}_o{cap}"]), C_E / E)
                st = {f: dt.stats(pr, fam[f]) for f in FAMILIES}
                rr = {"families": st, "mean_share": float(np.mean([st[f]["share"] for f in FAMILIES])),
                      "mean_abs_median": float(np.mean([abs(st[f]["median_x"]) for f in FAMILIES])),
                      "max_abs_median": float(np.max([abs(st[f]["median_x"]) for f in FAMILIES])),
                      "mean_half_width": float(np.mean([st[f]["half_width"] for f in FAMILIES]))}
                out["orders"][f"{name}_o{cap}"] = rr
                md.append(f"| {lab} | {cap} | " + " | ".join(f3(st[f]["share"], False) for f in FAMILIES) + f" | {rr['mean_share']:.3f} | {rr['mean_abs_median']:.3f} | {rr['max_abs_median']:.3f} | {rr['mean_half_width']:.3f} | "
                          + " | ".join(f3(st[f]["median_x"]) for f in FAMILIES) + " |")
        md.append("")
    (D.OUT / "forms_tables.md").write_text("\n".join(md) + "\n")
    (D.OUT / "forms_summary.json").write_text(json.dumps(out, indent=1, default=str) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()

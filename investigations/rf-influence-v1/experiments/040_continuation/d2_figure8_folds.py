"""Add-on to d_figure8.py part "anti": locate the fold of each branch (zero of the tangent's
mass component) from the stored branch files and compare it with the root of the margin.

Usage:  .env/bin/python experiments/040_continuation/d2_figure8_folds.py
Reads results/040_continuation/figure8_anti_<variant>_<sign>_branch.jsonl and figure8_summary.json;
writes results/040_continuation/figure8_anti_folds.json.
"""
import json

import numpy as np

import common
from rfi import continuation as co

T8 = 6.32591398

if __name__ == "__main__":
    summ = json.loads((common.OUT / "figure8_summary.json").read_text())
    out = {}
    for variant in ("theta0", "L0"):
        cons = (("T", T8), ("theta", 0.0)) if variant == "theta0" else (("T", T8), ("L", 0.0))
        for tag, sign in (("plus", 1.0), ("minus", -1.0)):
            f = common.OUT / f"figure8_anti_{variant}_{tag}_branch.jsonl"
            if not f.exists():
                continue
            pts = [json.loads(ln) for ln in f.read_text().splitlines()]
            path = co.MassPath([1.0, 1.0, 1.0], [sign, -sign, 0.0])
            k = [i for i in range(len(pts) - 1) if pts[i]["t_lam"] * pts[i + 1]["t_lam"] < 0]
            key = f"{variant}_{tag}"
            if not k:
                out[key] = {"fold": None}
                continue
            a, b = pts[k[0]], pts[k[0] + 1]
            fs = co.FullStateProblem(cons, a["y"][:12], a["masses"])
            sec = np.array(b["y"] + [b["lam"]]) - np.array(a["y"] + [a["lam"]])

            def g(sol, fs=fs, path=path, sec=sec):
                t = co.tangent(fs, path, np.asarray(sol["x"], float), np.ones(fs.n + 1))[0]
                return (t if t @ sec > 0 else -t)[fs.n]
            r = co.locate_root(fs, path, a, b, g)
            st = co.stability(r["sol"]["state"], r["masses"], r["sol"]["T"], r["sol"]["theta"])
            root = (summ.get("anti", {}).get(variant, {}).get(tag, {}).get("margin_root") or {}).get("double", {})
            out[key] = {"fold_delta": r["lam"], "t_lam_at_fold": r["g"], "margin_at_fold": st["margin"],
                        "rho_at_fold": st["rho"], "theta_at_fold": r["sol"]["theta"],
                        "L_at_fold": co.scale_invariants(r["sol"]["state"], r["masses"], r["sol"]["T"])["L"],
                        "margin_root_delta": root.get("lam"),
                        "fold_minus_margin_root": (r["lam"] - root["lam"]) if root.get("lam") is not None else None}
            print(key, out[key], flush=True)
    common.dump(out, "figure8_anti_folds.json")

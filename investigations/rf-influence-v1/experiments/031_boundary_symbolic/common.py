"""Shared helpers for experiment 031 (boundary, symbolic). Development tier only."""
from __future__ import annotations

import json
import os
import pathlib
import sys

for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
EXP = ROOT / "experiments" / "031_boundary_symbolic"
RES = ROOT / "results" / "031_boundary_symbolic"
RES.mkdir(parents=True, exist_ok=True)
FIG = EXP / "figures"
FIG.mkdir(parents=True, exist_ok=True)

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

LABELS = ROOT / "results" / "labels_rung0" / "liliao_large__roadmap_case2.jsonl"
TABLE = RES / "dev_table.csv"


def build_table() -> pd.DataFrame:
    """Join masses (rfi.catalog, development tier) with labeller A's output."""
    from rfi import catalog
    assert catalog.tier("liliao_large", "roadmap_case2") == "dev"
    recs = catalog.load("liliao_large", "roadmap_case2")
    mass = {}
    for r in recs:
        m = [float(x) for x in r["masses"]]
        mass[r["id"]] = (m, float(r["period"]) if "period" in r else float("nan"))
    rows = []
    for line in LABELS.read_text().splitlines():
        if not line.strip():
            continue
        d = json.loads(line)
        run = d["runs"][-1]
        a, b = run["coeffs"]
        rho = sorted(x[0] for x in run["rho"])
        im = max(abs(x[1]) for x in run["rho"])
        m, T = mass[d["id"]]
        rows.append(dict(id=d["id"], m1=m[0], m2=m[1], m3=m[2], T=T, a=a, b=b,
                         rho_lo=rho[0], rho_hi=rho[1], rho_im=im, margin=d["margin"],
                         margin_err=d.get("margin_err", float("nan")), verdict=d["verdict"]))
    df = pd.DataFrame(rows).sort_values(["m1", "m2"]).reset_index(drop=True)
    df["m1"] = df["m1"].round(4)
    df["m2"] = df["m2"].round(4)
    df["stable"] = (df["verdict"] == "stable").astype(int)
    return df


def load_table() -> pd.DataFrame:
    if not TABLE.exists():
        df = build_table()
        df.to_csv(TABLE, index=False, float_format="%.17g")
    return pd.read_csv(TABLE)


def add_features(df: pd.DataFrame) -> pd.DataFrame:
    """Candidate variables with physical meaning. m3 = 1 in this family."""
    d = df.copy()
    M = d.m1 + d.m2 + d.m3
    d["M"] = M
    d["mu1"], d["mu2"], d["mu3"] = d.m1 / M, d.m2 / M, d.m3 / M
    d["sigma2"] = (d.m1 * d.m2 + d.m2 * d.m3 + d.m3 * d.m1) / M**2
    d["sigma3"] = d.m1 * d.m2 * d.m3 / M**3
    d["beta"] = 27 * d["sigma2"]
    d["l1"], d["l2"] = np.log(d.m1), np.log(d.m2)
    d["q12"] = d.m1 / d.m2
    d["lq12"] = d["l1"] - d["l2"]
    d["s12"] = d.m1 + d.m2
    d["ls12"] = np.log(d["s12"])
    d["p12"] = d.m1 * d.m2
    d["red12"] = d.m1 * d.m2 / (d.m1 + d.m2)
    return d


def balanced_accuracy(y, yhat) -> float:
    y = np.asarray(y).astype(bool)
    yhat = np.asarray(yhat).astype(bool)
    tp = np.sum(y & yhat); tn = np.sum(~y & ~yhat)
    p = np.sum(y); n = np.sum(~y)
    if p == 0 or n == 0:
        return float("nan")
    return 0.5 * (tp / p + tn / n)

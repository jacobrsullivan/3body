"""Step 3: development comparison of the two settings of P2 that were left open after the first
Lagrange test: the saturation scale of the loss (q50, q10, edge; one scale per search, not pooled)
and the variable set
(V7 = the seven scale-free variables; RAW2 = x1, x2 only). Selection rules 'loss' and 'sign' are
both evaluated from the same searches (no extra search).

    .env/bin/python experiments/031_boundary_symbolic/03_variants.py lagrange
    .env/bin/python experiments/031_boundary_symbolic/03_variants.py dev

Outputs: results/031_boundary_symbolic/variants/ (fronts, formulas, scores per variant) and
variants_<family>.csv (one row per variant, split, selection rule).
"""
import sys
from common import *  # noqa: F401,F403
import p2lib as L
import p2_procedure as P

VARSETS = {"V7": L.FROZEN["variables"], "RAW2": ["x1", "x2"]}
# Lagrange was run first with three scales and three splits (18 searches). After seeing that the
# scale "edge" recovers Routh's form there, the development family was run with the two extreme
# scales and two splits only (16 searches), to save machine time.
GRID = {"lagrange": (("q50", "q10", "edge"), ("S1", "S2", "S2r")),
        "dev": (("q50", "edge"), ("S1", "S2r"))}


def main(which):
    import runner as jobs
    out = RES / "variants"
    out.mkdir(exist_ok=True)
    if which == "dev":
        df, h1, h2 = load_table(), 0.1, 0.1
    else:
        df, h1, h2 = P.lagrange_table(), 0.4, 0.05
    SCALES, SPLITS = GRID[which]
    plans, alljobs = {}, []
    for sc in SCALES:
        for vn, vs in VARSETS.items():
            for sp in SPLITS:
                tag = f"{which}_{sc}_{vn}"
                plans[(sc, vn, sp)], jb = P.prepare(df, sp, tag, out, h1, h2, vs, {"sat_scale": sc})
                alljobs += jb
    fp = out / f"{which}__fronts.jsonl"
    print(len(alljobs), "searches")
    jobs.run(alljobs, fp, workers=4)
    fronts = {r["id"]: r for r in jobs.read(fp)}
    rows = []
    for (sc, vn, sp), plan in plans.items():
        for rule in ("loss", "sign"):
            plan["settings"] = {"sat_scale": sc, "selection": rule}
            formula, tables, F, block = P.finish(df, plan, fronts, h1, h2)
            L.dump(formula, out / f"{plan['tag']}__{sp}__{rule}__formula.json")
            for name, t in tables.items():
                t.to_csv(out / f"{plan['tag']}__{sp}__{name}__front.csv", index=False)
            Ft = P.true_margin(df.a.values, df.b.values)
            r = dict(family=which, scale=sc, variables=vn, split=sp, selection=rule, size=formula["total_size"],
                     constants=formula["total_constants"], evals=formula["n_loss_evaluations"])
            for w in ("train", "valid", "test"):
                s = L.score_decision(df.m1.values, df.m2.values, Ft, F, block, h1, h2, w)
                r.update({f"{w}_ba": s["balanced_accuracy"], f"{w}_fwd_med": s["fwd_median"], f"{w}_fwd_p95": s["fwd_p95"],
                          f"{w}_rev_p95": s["rev_p95"], f"{w}_fwd_max": s["fwd_max"], f"{w}_rev_max": s["rev_max"]})
            r["equations"] = " ; ".join(f"{k}: {p['equation']}" for k, p in formula["parts"].items() if p["active"])
            rows.append(r)
    t = pd.DataFrame(rows)
    t.to_csv(RES / f"variants_{which}.csv", index=False)
    pd.set_option("display.width", 250)
    print(t.drop(columns=["equations", "family", "evals"]).to_string(float_format=lambda x: f"{x:.3f}"))
    print("total loss evaluations:", sum(r["n_loss_evaluations"] for r in fronts.values()))


if __name__ == "__main__":
    main(sys.argv[1])

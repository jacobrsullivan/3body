"""Step 9 (side experiment, not part of P2): does three times the search effort put Routh's form on
the front for the one Lagrange split (S8) where the frozen effort returned an expression in mu1
and sigma3 instead? Same inputs as p2_procedure.py lagrange, split S8, niterations 900.

Output: results/031_boundary_symbolic/effort/ (fronts, formula, scores), printed summary.
"""
from common import *  # noqa: F401,F403
import p2lib as L
import p2_procedure as P
import runner


def main():
    out = RES / "effort"
    out.mkdir(exist_ok=True)
    df = P.lagrange_table()
    plan, jobs = P.prepare(df, "S8", "lagrange_it900", out, 0.4, 0.05)
    for j in jobs:
        j["settings"] = {"niterations": 900}
    fp = out / "lagrange_it900__fronts.jsonl"
    runner.run(jobs, fp, workers=2)
    fronts = {r["id"]: r for r in runner.read(fp)}
    formula, tables, F, block = P.finish(df, plan, fronts, 0.4, 0.05)
    L.dump(formula, out / "lagrange_it900__S8__formula.json")
    for name, t in tables.items():
        t.to_csv(out / f"lagrange_it900__S8__{name}__front.csv", index=False)
        pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 110)
        print(t[["size", "scale_rule", "train_sign", "valid_sign", "valid_sign_se", "chosen_sign", "equation"]].sort_values(["size", "scale_rule"]).to_string())
    sc = P.score_all(df, F, block, 0.4, 0.05)
    sc.to_csv(out / "lagrange_it900__S8__scores.csv", index=False)
    print({k: (v.get("equation"), v.get("size")) for k, v in formula["parts"].items()})
    print(sc[(sc.block == "test") & (sc.model == "P2 formula")].to_string())
    print("loss evaluations:", formula["n_loss_evaluations"])


if __name__ == "__main__":
    main()

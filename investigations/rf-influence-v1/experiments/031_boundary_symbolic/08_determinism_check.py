"""Step 8: are the searches reproducible? Several searches were run twice with identical inputs
(the same training sample, target scale, variables and settings): once by 03_variants.py and once
by p2_procedure.py. This script compares the two Pareto fronts expression by expression.

Pairs: variants id "<fam>_<scale>_V7|<split>|<target>"  <->  P2 id "<tag>|<split>|<target>|<scale>"
for the splits and scales that both runs cover. The first 12 Lagrange variant searches ran under
rfi.jobs with Julia's default thread count, everything else under runner.py with one thread, so
the Lagrange pairs also compare the two thread settings.

Output: results/031_boundary_symbolic/determinism_check.csv
"""
from common import *  # noqa: F401,F403
import runner


def main():
    rows = []
    for fam, tag in (("dev", "dev_roadmap_case2"), ("lagrange", "lagrange")):
        va = {r["id"]: r for r in runner.read(RES / "variants" / f"{fam}__fronts.jsonl")}
        p2 = {r["id"]: r for r in runner.read(RES / "p2" / f"{tag}__fronts.jsonl")}
        for vid, v in va.items():
            head, sp, tgt = vid.split("|")
            _, scale, vs = head.split("_")
            pid = f"{tag}|{sp}|{tgt}|{scale}"
            if vs != "V7" or pid not in p2:
                continue
            a = [(f["size"], f["equation"]) for f in v["front"]]
            b = [(f["size"], f["equation"]) for f in p2[pid]["front"]]
            rows.append(dict(variants_id=vid, p2_id=pid, identical_front=a == b, n_front=len(a),
                             evals_variants=v["n_loss_evaluations"], evals_p2=p2[pid]["n_loss_evaluations"]))
    t = pd.DataFrame(rows)
    t.to_csv(RES / "determinism_check.csv", index=False)
    pd.set_option("display.width", 200)
    print(t.to_string())
    print("identical:", int(t.identical_front.sum()), "of", len(t))


if __name__ == "__main__":
    main()

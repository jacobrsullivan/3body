"""Experiment 083, part 2 add-on (EXPLORATORY): the linear prediction of the departure ratio of
the 832 neighbours of part 2 up to 8,000 periods. Same construction as departure_linear.py
(reduced monodromy at the neighbour's base point, the tool's own shape excursion), with the
running maximum read at 1,000, 2,000, 4,000 and 8,000 periods.
Output: results/083_opening1_remeasure/part2_linear.jsonl (one line per orbit). Resumable.
"""
import argparse
import json
import time

import numpy as np

import remeasure_lib as rl
from remeasure_lib import nb, pl
from departure_linear import shape_of, var_grid

from rfi import jobs  # noqa: E402

N_MAX = 8000
HOR = (1000, 2000, 4000, 8000)


def work(item):
    orb, rows = item["orb"], item["rows"]
    t_cpu = time.process_time()
    out = {"id": orb["id"]}
    try:
        masses, T, ell, u = orb["masses"], orb["period"], orb["ell"], orb["u"]
        g = nb.metric_diagonal(masses, 2, ell, u)
        curve = nb.reference_shape_curve(orb)
        res = []
        for r in rows:
            x, info = nb.sample_neighbour(orb, r["rho"], r["rho_index"], r["k"], r["base_seed"], "uniform")
            if info["phase"] != r["phase"]:
                raise RuntimeError(f"draw not reproduced for {r['id']}")
            xb = nb.base_point(orb, info["phase"])
            X, Phi = var_grid(xb, masses, T, 16)
            B = nb.normal_basis(xb, masses, 2, ell, u)
            Mred = B.T @ (g[:, None] * (Phi[16] @ B))
            c = np.empty((N_MAX, 4))
            c[0] = B.T @ (g * (x - xb))
            for n in range(1, N_MAX):
                c[n] = Mred @ c[n - 1]
            PB = Phi[:16] @ B
            per = np.empty(N_MAX)
            for a in range(0, N_MAX, 2000):                    # in blocks, to bound memory
                pts = X[None, :16, :] + np.einsum("jab,nb->nja", PB, c[a:a + 2000])
                per[a:a + 2000] = nb.shape_excursion(shape_of(pts, ell).reshape(-1, 3), curve).reshape(-1, 16).max(axis=1)
            run = np.maximum.accumulate(per)
            res.append({"id": r["id"], "k": r["k"], "lin_first": float(per[0]),
                        **{f"lin_exc_{h}": float(run[h - 1]) for h in HOR}})
        out["neighbours"] = res
        out["status"] = "ok"
    except Exception as exc:  # noqa: BLE001
        out["status"] = "error"
        out["error"] = repr(exc)[:400]
    out["cpu"] = time.process_time() - t_cpu
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=1)
    a = ap.parse_args()
    assert 1 <= a.workers <= 4
    cfg = rl.cfg()
    seeds = {"iso": int(cfg["o3"]["run"]["base_seed"]), "isox": int(cfg["o3"]["extra"]["base_seed"])}
    prep = rl.prep_ok()
    sel = json.loads((rl.OUT / "selection.json").read_text())
    ids = [i for name in sel["part2"] for i in sel["part2"][name]]
    jy = pl.y_index(cfg)
    by = {}
    for r in rl.stored_neighbours(ids):
        if r["rho_index"] == jy and r.get("status") != "error":
            by.setdefault(r["orbit"], []).append({"id": r["id"], "rho": r["rho"], "rho_index": jy, "k": r["k"],
                                                  "base_seed": seeds[r["id"].split("|")[1]], "phase": r["phase"]})
    items = [{"id": oid, "orb": prep[oid]["orb"], "rows": by[oid]} for oid in ids]
    out = rl.OUT / "part2_linear.jsonl"
    pl.drop_error_lines(out)
    print(json.dumps(jobs.run(work, items, out, workers=a.workers, log_every=1))[:300], flush=True)


if __name__ == "__main__":
    main()

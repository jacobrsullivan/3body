"""Experiment 020, supplementary DIAGNOSTIC (uses the true answer; it is not a candidate).

Question: when the K-truncated field gives the wrong verdict for a label-stable orbit, is that
because the genuine index pairs are still wrong, or because truncation has moved the four
symmetry-forced multipliers (time shift / energy, rotation / angular momentum) away from 1, which
the blind rule cannot see (it subtracts their exact sum, 4)?

For each orbit and K the full set of four index values rho = lambda + 1/lambda of the truncated
8 x 8 monodromy matrix is computed. The two closest to the label's indices are called "genuine"
(this matching is the oracle step), the other two "symmetry". Recorded: the error of the genuine
pair, whether the genuine pair alone would be called stable, and the distance of the symmetry pair
from 2.

Sample (fixed seed): 60 label-stable orbits of the case2 sample, 30 of case1, the 10 label-stable
benchmarks. Clock p = 1.5 and plain time.

    .env/bin/python experiments/020_hill_dev/run_symmetry_sector.py [--workers=N]

Output: results/020_hill_dev/symmetry_sector.jsonl
"""
import json
import math
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common  # noqa: E402
from rfi import dynamics as dyn, hill, jobs, labels  # noqa: E402


def sub_sample():
    """Stable orbits are chosen by the labels already computed by run_study.py."""
    out = []
    rng = np.random.default_rng(common.SEED + 30)
    for sub, n in (("benchmarks", None), ("case2", 60), ("case1", 30)):
        done = {r["id"]: r for r in jobs.read(common.OUT / f"study__{sub}.jsonl")}
        its = [it for it in common.items(sub) if done.get(it["id"], {}).get("label", {}).get("verdict") == "stable"]
        its = sorted(its, key=lambda r: r["id"])
        if n is not None:
            its = [its[i] for i in sorted(rng.choice(len(its), n, replace=False))]
        out += its
    return out


def four_indices(M):
    S = M + np.linalg.inv(M)
    ev = np.linalg.eigvals(S)
    ev = ev[np.argsort(ev.real)]
    return [complex(0.5 * (ev[2 * i] + ev[2 * i + 1])) for i in range(4)]


def work(rec):
    s0 = dyn.flatten(rec["q0"], rec["v0"])
    m, T, th = [float(x) for x in rec["masses"]], float(rec["period"]), float(rec["relative_rotation"])
    ref = labels.analyse_double(s0, m, T, rec["dim"], th)
    rho_ref = sorted(r[0] for r in ref["rho"])
    out = {"id": rec["id"], "subset": rec["subset"], "rho_ref": rho_ref, "margin_ref": ref["margin"], "clocks": {}}
    for p in (0.0, 1.5):
        tab = hill.table_auto(s0, m, T, rec["dim"], th, p)
        rows = {}
        for K in common.KLIST + common.KEXT:
            blind = hill.floquet_ode(tab, K)
            Mh, ls = hill.truncated_monodromy(tab, K)
            row = {"blind_margin": blind["margin"], "blind_stable": bool(blind["margin"] > 0)}
            if Mh is None or ls > 300:
                row["overflow"] = True
            else:
                rho = four_indices(Mh * math.exp(ls))
                left = list(range(4))
                gen = []
                for target in rho_ref:                       # oracle matching
                    j = min(left, key=lambda i: abs(rho[i] - target))
                    left.remove(j)
                    gen.append(rho[j])
                sym = [rho[i] for i in left]
                row.update({"genuine_err": float(max(abs(g - t) for g, t in zip(gen, rho_ref))),
                            "genuine_stable": bool(all(abs(g.imag) < 1e-9 and abs(g.real) < 2 for g in gen)
                                                   and abs(gen[0] - gen[1]) > 0),
                            "sym_defect": float(max(abs(x - 2.0) for x in sym)),
                            "sym_real_gt2": bool(any(x.real > 2 + 1e-9 or abs(x.imag) > 1e-9 for x in sym)),
                            "overflow": False})
            rows[str(K)] = row
        out["clocks"][str(p)] = rows
    return json.loads(json.dumps(out, default=float).replace("NaN", "null").replace("-Infinity", '"-inf"')
                      .replace("Infinity", '"inf"'))


if __name__ == "__main__":
    workers = min(4, int(next((a.split("=")[1] for a in sys.argv[1:] if a.startswith("--workers=")), 4)))
    its = sub_sample()
    print(len(its), "orbits", flush=True)
    print(jobs.run(work, its, common.OUT / "symmetry_sector.jsonl", workers=workers, chunksize=1, log_every=20))

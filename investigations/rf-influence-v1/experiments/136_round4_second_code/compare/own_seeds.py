"""Round 4, comparison (agent label compare-1): how much the second code's "own directions" cloud
moves with the seed of its own generator, on development orbits.

Supplementary to the tolerance rule: T_own is fixed from the stored table of the second code
(own seed 136004). This script answers one question that the second-code author left open
("only one seed of my generator was tried"): is the 1.10 % of H#039 a usual value for that orbit?

The second code experiments/136_round4_second_code/code/r4second.py is imported read-only and
called through its function `predict(row, clouds=...)` with further seeds of its own generator
(numpy PCG64); the file is not edited. The reference is the library's registered cloud (seed 1)
from results/136_round4_second_code/compare/lib_dev.csv.

Orbits: the development orbits that either code flags ill-conditioned for a form (16 further
seeds and the stored seed), and every 14th development orbit (4 further seeds and the stored seed).
No stand-in, no orbit of a round-4 test family. No neighbour is integrated.

    python -B own_seeds.py --workers 3
"""
from __future__ import annotations

import argparse
import csv
import json
import multiprocessing as mp
import os
import pathlib
import sys
import time

os.environ.setdefault("PYTHONDONTWRITEBYTECODE", "1")
sys.dont_write_bytecode = True
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CODE = ROOT / "experiments" / "136_round4_second_code" / "code"
OUT = ROOT / "results" / "136_round4_second_code" / "compare"
INP = ROOT / "results" / "136_round4_second_code" / "inputs" / "dev_prep.jsonl"
STORED_SEED = 136004
SEEDS_MANY = [STORED_SEED] + list(range(136005, 136021))     # the stored seed and 16 further
SEEDS_FEW = [STORED_SEED] + list(range(136005, 136009))      # the stored seed and 4 further
QS = ("P_R", "P_V", "rho_geo", "rho_res", "E_perp", "flag_cap_R", "flag_cap_V", "flag_ill_R", "flag_ill_V", "ratio_R", "ratio_V")


def work(job):
    line, seeds = job
    if str(CODE) not in sys.path:
        sys.path.insert(0, str(CODE))
    import r4second as S
    row = json.loads(line)
    assert "#" in row["id"] and not row["id"].startswith("r4")       # development orbits only
    clouds = tuple(("o%d" % s, "own", s) for s in seeds)
    res = S.predict(row, clouds=clouds, with_k_check=False)
    out = []
    for s in seeds:
        out.append({"id": row["id"], "own_seed": s, "status": res["status"],
                    **{q: res.get("%s_o%d" % (q, s)) for q in QS}})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=3)
    a = ap.parse_args()
    if a.workers > 3:
        raise SystemExit("at most 3 workers beside the parent")
    lines = [l for l in INP.read_text().splitlines() if l.strip()]
    ids = [json.loads(l)["id"] for l in lines]
    with (OUT / "lib_dev.csv").open(newline="") as fh:
        lib = {r["id"]: r for r in csv.DictReader(fh)}
    with (ROOT / "results" / "136_round4_second_code" / "second" / "dev_second.csv").open(newline="") as fh:
        sec = {r["id"]: r for r in csv.DictReader(fh)}
    ill = [i for i in ids if "1" in (lib[i]["ill_conditioned_R"], lib[i]["ill_conditioned_V"], sec[i]["flag_ill_R_s1"], sec[i]["flag_ill_V_s1"])]
    sample = [i for n, i in enumerate(ids) if n % 14 == 0 and i not in ill]
    jobs = [(lines[ids.index(i)], SEEDS_MANY) for i in ill] + [(lines[ids.index(i)], SEEDS_FEW) for i in sample]
    t0 = time.time()
    rows = []
    with mp.get_context("spawn").Pool(a.workers) as pool:
        for n, out in enumerate(pool.imap(work, jobs, chunksize=1)):
            rows.extend(out)
            if (n + 1) % 10 == 0:
                print("%d of %d orbits, %.0f s" % (n + 1, len(jobs), time.time() - t0), flush=True)
    for r in rows:
        l = lib[r["id"]]
        r["group"] = "ill-conditioned" if r["id"] in ill else "every 14th"
        for q in ("P_R", "P_V", "rho_geo", "rho_res", "E_perp"):
            r["lib_s1_" + q] = float(l[q])
            r["rel_" + q] = abs(float(r[q]) / float(l[q]) - 1.0)
        s = sec[r["id"]]
        r["stored_seed_reproduced"] = "" if r["own_seed"] != STORED_SEED else int(
            all(float(s[q + "_own"]) == float(r[q]) for q in ("P_R", "P_V", "rho_geo", "rho_res", "E_perp")))
    with (OUT / "own_seeds_per_orbit.csv").open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({k: (repr(v) if isinstance(v, float) else v) for k, v in r.items()})
    print("done: %d orbits (%d ill-conditioned, %d sampled), %d rows, %.0f s wall" % (len(jobs), len(ill), len(sample), len(rows), time.time() - t0), flush=True)


if __name__ == "__main__":
    main()

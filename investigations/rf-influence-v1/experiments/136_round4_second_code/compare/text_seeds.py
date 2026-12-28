"""Round 4, comparison (agent label compare-1): the library's cloud with further seeds of the
text's generator (step R4-6), on the development orbits that carry the flag "ill-conditioned".

Supplementary to the tolerance rule. Question: on H#039 the second code's own directions lie
below the library's registered cloud for 16 of 17 seeds of its generator. Is the registered cloud
(seed 1) of that orbit a high draw of the text's generator, or do the two generators differ in
the mean? The library is called as `predict(orb, twist, K, m, seed=s, second_seed=None)` for
s = 1 (the registered cloud, to see that the stored value comes back) and s = 3, ..., 18.
(Seed 2 is in lib_dev.csv.) The library file is imported read-only.

Development orbits only; no neighbour is integrated.

    python -B text_seeds.py --workers 3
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
LIB = ROOT / "experiments" / "132_round4_rule"
OUT = ROOT / "results" / "136_round4_second_code" / "compare"
INP = ROOT / "results" / "136_round4_second_code" / "inputs" / "dev_prep.jsonl"
SEEDS = [1] + list(range(3, 19))
QS = ("P_R", "P_V", "rho_geo", "rho_res", "E_perp", "cap_binds_R", "cap_binds_V", "ill_conditioned_R", "ill_conditioned_V",
      "conditioning_factor_R", "conditioning_factor_V")


def work(job):
    line, seed = job
    if str(LIB) not in sys.path:
        sys.path.insert(0, str(LIB))
    import r4_rule as R
    rec = json.loads(line)
    assert "#" in rec["id"] and not rec["id"].startswith("r4")       # development orbits only
    o = R.predict(rec["orb"], rec["twist"], rec["K"], rec["m"], seed=seed, second_seed=None)
    return {"id": rec["id"], "text_seed": seed, "status": o["status"], **{q: o[q] for q in QS}}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=3)
    a = ap.parse_args()
    if a.workers > 3:
        raise SystemExit("at most 3 workers beside the parent")
    lines = {json.loads(l)["id"]: l for l in INP.read_text().splitlines() if l.strip()}
    with (OUT / "lib_dev.csv").open(newline="") as fh:
        lib = {r["id"]: r for r in csv.DictReader(fh)}
    ill = [i for i in lines if "1" in (lib[i]["ill_conditioned_R"], lib[i]["ill_conditioned_V"])]
    jobs = [(lines[i], s) for i in ill for s in SEEDS]
    t0 = time.time()
    with mp.get_context("spawn").Pool(a.workers) as pool:
        rows = list(pool.imap(work, jobs, chunksize=1))
    for r in rows:
        l = lib[r["id"]]
        for q in ("P_R", "P_V", "rho_geo", "rho_res", "E_perp"):
            r["lib_s1_" + q] = float(l[q])
            r["signed_rel_" + q] = float(r[q]) / float(l[q]) - 1.0
        r["seed_1_reproduced"] = "" if r["text_seed"] != 1 else int(all(float(l[q]) == float(r[q]) for q in ("P_R", "P_V", "rho_geo", "rho_res", "E_perp")))
    with (OUT / "text_seeds_per_orbit.csv").open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({k: (repr(v) if isinstance(v, float) else v) for k, v in r.items()})
    print("done: %d orbits, %d rows, %.0f s wall" % (len(ill), len(rows), time.time() - t0), flush=True)


if __name__ == "__main__":
    main()

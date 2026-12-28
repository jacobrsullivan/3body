"""Evidence for the rung-0 design: what happens when the two double-precision runs start from
the SAME rounded state (the original version of the labeller) instead of from states one unit in
the last place apart.

    .env/bin/python experiments/010_label_audit/s00_same_state_pair.py [--subsets stab971] [--workers 6]

For every record it runs rfi.labels.analyse_double at tolerance 1e-18 from the unperturbed state
(the stage file of rung 0 already holds the unperturbed run at 1e-15 and the perturbed run at
1e-18). Output: results/010_label_audit/same_state/<subset>.jsonl (resumable). The rules are
compared against the published values by s02_compare.py.
"""
import argparse

import audit_lib as A
from rfi import dynamics as dyn, jobs, labels


def work(rec):
    s0 = dyn.flatten(rec["q0"], rec["v0"])
    run = labels.analyse_double(s0, rec["masses"], rec["period"], rec["dim"], rec["relative_rotation"],
                                tol=1e-18)
    return {"id": rec["id"], "run": run}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--subsets", default="stab971")
    ap.add_argument("--workers", type=int, default=6)
    args = ap.parse_args()
    assert 1 <= args.workers <= 6
    for subset in args.subsets.split(","):
        recs = [A.slim(r) for r in A.audit_records(subset)]
        info = jobs.run(work, recs, A.OUT / "same_state" / f"{subset}.jsonl", workers=args.workers,
                        chunksize=8, log_every=200)
        print(subset, info, flush=True)

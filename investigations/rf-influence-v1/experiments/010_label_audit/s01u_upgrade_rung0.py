"""One-off time saver used on 24 December 2026; NOT needed for a clean reproduction.

The rung-0 stage files of stab971, fig8sat821 and chor462 were first written when rung 0 had two
runs ("lo" from the record's state at tolerance 1e-15, "hi_p1" from the state moved by one unit
in the last place, generator seed 0, at 1e-18). Rung 0 then got its third run ("lo_p2"). Instead
of repeating the two existing runs, this script labels the old runs with their roles and lets
rfi.labels.label_record(prior=...) add the missing one and decide again. The two existing runs
are deterministic functions of the record, so the result equals a fresh
`s01_run_ladder.py 0` up to the timing fields (checked on a fresh rerun of 60 records, see
README).

    .env/bin/python experiments/010_label_audit/s01u_upgrade_rung0.py stab971,fig8sat821,chor462
"""
import json
import sys

import audit_lib as A
from rfi import jobs, labels


def work(item):
    out = labels.label_record(item["rec"], max_rung=0, prior=item["prior"])
    out["tstar"] = item["tstar"]
    out["subset"] = item["rec"]["subset"]
    return out


if __name__ == "__main__":
    for subset in sys.argv[1].split(","):
        new = A.stage_file(subset, 0)
        old = A.RUNS / "_two_run" / new.name
        if not old.exists():
            old.parent.mkdir(parents=True, exist_ok=True)
            first = json.loads(new.read_text().splitlines()[0])
            assert len(first["runs"]) == 2 and "role" not in first["runs"][0], "already upgraded"
            new.rename(old)
        prior = {}
        for line in old.read_text().splitlines():
            r = json.loads(line)
            if r.get("verdict") == "error" or len(r.get("runs", [])) != 2:
                continue
            r["runs"][0].update(role="lo", ulp_seed=None)
            r["runs"][1].update(role="hi_p1", ulp_seed=0)
            r["runs"][1].pop("ulp_perturbed", None)
            prior[r["id"]] = r
        items = [{"id": r["id"], "rec": A.slim(r), "prior": prior.get(r["id"]),
                  "tstar": float(r["given"]["T_star"])} for r in A.audit_records(subset)]
        items.sort(key=lambda it: it["tstar"])
        print(subset, jobs.run(work, items, new, workers=6, chunksize=8, log_every=200), flush=True)

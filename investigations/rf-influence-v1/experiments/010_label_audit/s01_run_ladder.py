"""Stage runner of the label audit.

    .env/bin/python experiments/010_label_audit/s01_run_ladder.py RUNG [--subsets a,b] [--workers 6]
                                                                   [--max-tstar X] [--all]

RUNG = 0: label every audited record in double precision (two tolerances).
RUNG = k > 0: for every record that is still "undecided" after rung k - 1, continue its ladder
with one multiprecision run at rfi.labels.LADDER[k] bits (the earlier runs are reused through
label_record(prior=...)). With --all the rung is run for every record whose last rung is k - 1,
decided or not (used to check decisions made at a lower rung).
--max-tstar limits a stage to orbits with scale-free period T* below X (cost control; what was
skipped is reported by s02_compare.py as "undecided at the rung reached").
--ids-file F restricts a stage to the record ids listed in F (one per line).
--tag X writes to <subset>.rung<k>.X.jsonl, so that a second job can run beside the first.

Output: results/010_label_audit/runs/<subset>.rung<k>.jsonl, one JSON line per record; resumable
(records already in the file are skipped). At most 6 worker processes.
"""
import argparse
import time

import audit_lib as A
from rfi import jobs, labels


def work(item):
    out = labels.label_record(item["rec"], max_rung=item["rung"], min_rung=item["min_rung"],
                              prior=item["prior"])
    out["tstar"] = item["tstar"]
    out["subset"] = item["rec"]["subset"]
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("rung", type=int)
    ap.add_argument("--subsets", default=",".join(A.SUBSETS))
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--max-tstar", type=float, default=float("inf"))
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--ids-file", default=None)
    ap.add_argument("--tag", default="", help="write to <subset>.rung<k>.<tag>.jsonl (separate job)")
    args = ap.parse_args()
    assert 1 <= args.workers <= 6, "at most 6 workers"
    assert 0 <= args.rung < len(labels.LADDER)
    only = None
    if args.ids_file:
        only = set(open(args.ids_file).read().split())
    for subset in args.subsets.split(","):
        recs = A.audit_records(subset)
        # the most advanced stored result of each record, over all stage files and tags: a record
        # is taken only if its ladder currently ends exactly one rung below
        state = A.latest_state(subset) if args.rung else {}
        items = []
        for r in recs:
            ts = float(r["given"]["T_star"])
            if only is not None and r["id"] not in only:
                continue
            if args.rung == 0:
                items.append({"id": r["id"], "rec": A.slim(r), "rung": 0, "min_rung": 0, "prior": None, "tstar": ts})
                continue
            st = state.get(r["id"])
            if st is None or st.get("verdict") == "error" or st.get("rung") != args.rung - 1:
                continue
            if st["verdict"] != "undecided" and not args.all:
                continue
            if ts > args.max_tstar:
                continue
            items.append({"id": r["id"], "rec": A.slim(r), "rung": args.rung,
                          "min_rung": args.rung if args.all else 0, "prior": st, "tstar": ts})
        items.sort(key=lambda it: it["tstar"])
        t0 = time.time()
        if not items:
            continue
        info = jobs.run(work, items, A.stage_file(subset, args.rung, args.tag), workers=args.workers,
                        chunksize=8 if args.rung == 0 else 1, log_every=100)
        print(f"{subset} rung {args.rung} ({labels.LADDER[args.rung]} bits): {len(items)} selected, {info}, "
              f"wall {time.time() - t0:.0f} s", flush=True)

"""Experiment 061 (descriptive, validation tier): twist matrix of the Sofia group's 971 published
linearly stable planar orbits, as far as double precision reaches.

The source paper (Hristov, Hristova and Tanikawa, New Astronomy 125 (2026) 102528) checks the
order-4 non-resonance condition for these orbits and leaves the twist condition for future work.
This job reuses the worker of experiment 060 unchanged. Nothing is scored; the use of
validation-tier data is logged in results/registry.csv.

Run from the investigation root:  .env/bin/python experiments/061_twist_stab971/run.py
Output: results/061_twist_stab971/stab971.jsonl (resumable), summary.json
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(ROOT / "experiments" / "060_twist_dev"))
from rfi import catalog, jobs, normal_form as nf  # noqa: E402
import twist_job  # noqa: E402  (worker of experiment 060)

OUT = ROOT / "results" / "061_twist_stab971"

if __name__ == "__main__":
    recs = catalog.load("hristov", "stab971")
    items = [{"id": r["id"], "subset": "stab971", "dim": r["dim"], "masses": r["masses"], "q0": r["q0"], "v0": r["v0"],
              "period": r["period"], "relative_rotation": r.get("relative_rotation", 0.0),
              "ic_strings": r.get("ic_strings")} for r in recs]
    items.sort(key=lambda it: it["period"])
    print(jobs.run(twist_job.work, items, OUT / "stab971.jsonl", workers=4, log_every=50))
    rows = jobs.read(OUT / "stab971.jsonl")
    n_stable = sum(1 for r in rows if (r.get("label") or {}).get("verdict") == "stable")
    ok = []
    for r in rows:
        tw = r.get("twist")
        if not tw:
            continue
        fin = nf.apply_thresholds(tw) if hasattr(nf, "apply_thresholds") else tw
        if fin.get("status") == "ok":
            ok.append((r["id"], fin.get("det_tau_hat", fin.get("det_tau")), fin.get("omega")))
    summ = {"records": len(rows), "verdict_stable_rung0": n_stable, "twist_status_ok": len(ok),
            "min_abs_det": min((abs(d) for _, d, _ in ok if d is not None), default=None)}
    (OUT / "summary.json").write_text(json.dumps(summ, indent=1))
    print(summ)

"""Experiment 060, part 3 (follow-up): does the twist determinant pass through zero?

The sample of 300 orbits of liliao_large / roadmap_case2 has both signs of det tau. This script
follows det tau along two lines of the catalogue's mass grid that join orbits of opposite sign,
to see whether the sign changes through zero (degenerate twist) or through infinity (a resonance
of order <= 3, where tau diverges).

Run from the investigation root (single process, about 2 minutes):
    .env/bin/python experiments/060_twist_dev/degenerate_scan.py
Output: results/060_twist_dev/degenerate_scan.json. Development tier only.
"""
import json
import math
import pathlib
import sys

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from rfi import catalog, dynamics as dyn, labels, normal_form as nf  # noqa: E402

OUT = ROOT / "results" / "060_twist_dev"
LINES = [("m1 = 11.4, m2 = 2.4 ... 4.0", lambda m: abs(m[0] - 11.4) < 1e-9 and 2.35 < m[1] < 4.05, 1),
         ("m2 = 1.5, m1 = 10.0 ... 11.2", lambda m: abs(m[1] - 1.5) < 1e-9 and 9.95 < m[0] < 11.25, 0)]


def main():
    recs = catalog.load("liliao_large", "roadmap_case2")
    out = []
    for name, sel, axis in LINES:
        rows = []
        for r in sorted((r for r in recs if sel(r["masses"])), key=lambda r: r["masses"][axis]):
            item = {k: r[k] for k in ("id", "dim", "masses", "q0", "v0", "period")}
            item["relative_rotation"] = float(r.get("relative_rotation") or 0.0)
            lab = labels.label_record(item, max_rung=0)
            row = {"id": r["id"], "masses": r["masses"], "verdict": lab.get("verdict"), "margin": lab.get("margin")}
            if lab.get("verdict") == "stable":
                t = nf.analyse(dyn.flatten(r["q0"], r["v0"]), r["masses"], r["period"], item["relative_rotation"])
                row["status"] = t["status"]
                if t["status"] == "ok":
                    row.update({"omega": t["omega"], "tau": t["tau"], "det_tau": t["det_tau"], "det_err_est": t["det_err_est"],
                                "det_tau_hat": t["det_tau_hat"], "tau_cond_inv": t["tau_cond_inv"], "tau_eig_hat": [e * t["action_unit"] for e in t["tau_eig"]],
                                "delta_order_le3": min(t["delta_by_order"][:3]), "delta4": t["delta4"],
                                "tau_err_rel": t["tau_err_rel"]})
            rows.append(row)
        ok = [r for r in rows if r.get("status") == "ok"]
        crossings = []
        for a, b in zip(ok, ok[1:]):
            if a["det_tau_hat"] * b["det_tau_hat"] < 0:
                xa, xb = a["masses"][axis], b["masses"][axis]
                x0 = xa + (xb - xa) * a["det_tau_hat"] / (a["det_tau_hat"] - b["det_tau_hat"])
                # through zero if |det| at both ends is no larger than at the next neighbours
                crossings.append({"between": [a["id"], b["id"]], "interpolated_zero_at": x0,
                                  "det_hat_ends": [a["det_tau_hat"], b["det_tau_hat"]],
                                  "smaller_eig_hat_ends": [min(a["tau_eig_hat"], key=abs), min(b["tau_eig_hat"], key=abs)],
                                  "larger_eig_hat_ends": [max(a["tau_eig_hat"], key=abs), max(b["tau_eig_hat"], key=abs)],
                                  "delta_order_le3_ends": [a["delta_order_le3"], b["delta_order_le3"]]})
        out.append({"line": name, "rows": rows, "sign_changes": crossings})
        print("==", name)
        print("  m1    m2   verdict  status  omega1   omega2   det_tau_hat   small eig_hat  large eig_hat  cond_inv  delta(order<=3)  err")
        for r in rows:
            if r.get("status") == "ok":
                print("  %5.1f %4.1f  %s  ok  %.5f  %.5f  %+.4e  %+.4e  %+.4e  %.1e  %.4f  %.0e" % (
                    r["masses"][0], r["masses"][1], r["verdict"], r["omega"][0], r["omega"][1], r["det_tau_hat"],
                    min(r["tau_eig_hat"], key=abs), max(r["tau_eig_hat"], key=abs), r["tau_cond_inv"],
                    r["delta_order_le3"], r["tau_err_rel"]))
            else:
                print("  %5.1f %4.1f  %s  %s" % (r["masses"][0], r["masses"][1], r["verdict"], r.get("status", "-")))
        for c in crossings:
            print("  sign change:", json.dumps(nf.jsonable(c)))
    (OUT / "degenerate_scan.json").write_text(json.dumps(nf.jsonable(out), indent=1))
    print("written", OUT / "degenerate_scan.json")


if __name__ == "__main__":
    main()

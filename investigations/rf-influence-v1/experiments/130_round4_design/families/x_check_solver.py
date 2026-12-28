# check of f_lib.solve_sym and f_lib.blind_row on three GRID POINTS of the development family hier114
# (results/114_unseen_family/grid.jsonl: development data; grid points are not list members)
import json, sys
import numpy as np
import f_lib as F
sys.path.insert(0, str(F.ROOT / "experiments" / "114_unseen_family"))
import unseen_family as uf
rows = [r for r in F.read_jsonl(F.ROOT / "results" / "114_unseen_family" / "grid.jsonl") if r.get("status") == "ok" and r.get("grid") == "region"]
out = []
for r in (rows[5], rows[300], rows[620]):
    a, b, x = r["q_in"], r["q_out"], r["X"]
    masses = uf.masses_from(a, b)
    y0, _ = uf.two_circle_guess(a, b, x)
    th = uf.theta_of(x)
    s = F.solve_sym(np.array([y0[0], y0[1], y0[2], y0[3], th]), masses, [F.pin(4, th)])
    sol = r["solution"]
    dy = max(abs(s["y"][0] - sol["x1"]), abs(s["y"][1] - sol["v1"]), abs(s["y"][2] - sol["v2"]), abs(s["y"][3] - sol["T"]))
    rec = F.make_record("check-hier114-grid-%d" % len(out), "check", masses, s["y"], {"check": True})
    bl = F.blind_row(rec)
    out.append({"q_in": a, "q_out": b, "X": x, "converged": s["converged"], "residual": s["residual"],
                "largest_difference_of_solution_from_stored": dy,
                "verdict_here": bl["verdict"], "verdict_stored": r["verdict"],
                "largest_difference_of_angles": float(np.max(np.abs(np.array(bl["omega"]) - np.array(r["omega"])))) if bl.get("omega") and r.get("omega") else None,
                "in_scope_here": bl["scope"]["in_scope"], "in_scope_stored": r["scope"]["in_scope"]})
    print(out[-1])
F.write_json(F.OUT / "solver_check.json", out)

"""Experiment 071, check (5) PORTABILITY: run the pilot's scripts UNCHANGED on other
development-tier families and record where they stop or degrade.

    .env/bin/python experiments/071_regular_pilot_verify/05_portability.py [benchmarks] [equal695] [units]

The pilot's run_regular_test.py and analyse_regular_test.py are started as subprocesses, exactly
as their README says, with a config that differs from config_pilot.json ONLY in size (workers,
orbits per stratum, neighbours, horizon), written by this script to
results/071_regular_pilot_verify/portability/config_<name>.json. Output folders are under
results/071_regular_pilot_verify/portability/ (never the pilot's folders).

  benchmarks  source "benchmarks" (21 orbits: Lagrange and Euler relative equilibria, the
              figure-eight, four hierarchical orbits periodic up to a rotation). Tests: records
              not in the collinear convention, equal masses, relative equilibria, m3 != 1.
  equal695    liliao_planar/equal695 (695 orbits periodic in the inertial frame, masses 1, 1, 1,
              catalogue states converged to about 1e-8). Tests: theta = 0, one point of the mass
              plane, long orbits.
  units       no integration: what pilot_lib.summarise_orbit and the config reader do with the
              settings PROTOCOL.md (version 1.0) asks for: a nine-rung ladder starting at 1e-5,
              64 neighbours at one rung, a primary label without the drift test.
Everything is development tier. Nothing here is a result about the hypotheses: horizons are far
too short. Output: portability/<name>/..., portability/summary_<name>.json.
"""
from __future__ import annotations

import copy
import json
import os
import subprocess
import sys
import time

sys.dont_write_bytecode = True          # do not leave __pycache__ in the pilot's folder (not ours)

import v_common as V
from v_common import OUT, PILOT_EXP, ROOT

PORT = OUT / "portability"
PORT.mkdir(parents=True, exist_ok=True)
PY = str(ROOT / ".env" / "bin" / "python")

SIZES = {
    # name: (source, subset, overrides of size only)
    "benchmarks": ("benchmarks", "all", {"n_per_stratum": 3, "n_neighbours": 8, "n_periods": 200, "horizons": [100, 200]}),
    "equal695": ("liliao_planar", "equal695", {"n_per_stratum": 2, "n_neighbours": 4, "n_periods": 40, "horizons": [20, 40]}),
}


def make_config(name):
    cfg = json.loads((PILOT_EXP / "config_pilot.json").read_text())
    _, _, sz = SIZES[name]
    cfg = copy.deepcopy(cfg)
    cfg["config_name"] = f"portability_{name}"
    cfg["comment"] = "experiment 071 portability smoke test: config_pilot.json with sizes reduced; not a test of any hypothesis"
    cfg["workers"] = {"neighbours": V.WORKERS, "other": 4}
    cfg["labels"]["compare_file"] = {}
    cfg["sample"]["n_per_stratum"] = sz["n_per_stratum"]
    cfg["o3"]["n_neighbours"] = sz["n_neighbours"]
    cfg["o3"]["run"]["n_periods"] = sz["n_periods"]
    cfg["o3"]["run"]["horizons"] = sz["horizons"]
    cfg["o3"]["primary_horizon"], cfg["o3"]["check_horizon"] = sz["horizons"][1], sz["horizons"][0]
    cfg["recheck_tol"]["k_below"] = 2
    cfg["recheck_mp"]["enabled"] = False
    cfg["modewise"]["n_per_stratum"], cfg["modewise"]["n_per_rung"] = 1, 4
    cfg["analysis"]["bootstrap_n"] = 200
    path = PORT / f"config_{name}.json"
    path.write_text(json.dumps(cfg, indent=1) + "\n")
    return path


def run(cmd, log):
    t0 = time.time()
    p = subprocess.run(cmd, cwd=str(ROOT), capture_output=True, text=True,
                       env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
    log.write_text(f"$ {' '.join(cmd)}\n[exit {p.returncode}, {time.time() - t0:.0f} s]\n--- stdout ---\n{p.stdout}\n--- stderr ---\n{p.stderr}\n")
    return {"exit": p.returncode, "seconds": round(time.time() - t0, 1), "stderr_tail": p.stderr.strip().splitlines()[-3:],
            "stdout_tail": p.stdout.strip().splitlines()[-2:]}


def family(name):
    source, subset, _ = SIZES[name]
    cfgp = make_config(name)
    out = PORT / name
    summ = {"source": source, "subset": subset, "config": str(cfgp), "stages": {}}
    base = [PY, str(PILOT_EXP / "run_regular_test.py"), "--source", source, "--subset", subset,
            "--sample-rule", "stratified_margin", "--config", str(cfgp), "--out", str(out)]
    for st in ("labels", "sample", "prep", "neighbours", "recheck", "conversion", "modewise", "assemble"):
        summ["stages"][st] = run(base + ["--stages", st], PORT / f"log_{name}_{st}.txt")
        print(name, st, summ["stages"][st], flush=True)
        if summ["stages"][st]["exit"] != 0:
            break
    # resume check: the same command again must skip everything and reproduce the sample and orbits.jsonl
    if all(s["exit"] == 0 for s in summ["stages"].values()) and len(summ["stages"]) == 8:
        before = {f: (out / f).read_text() for f in ("sample.json", "orbits.jsonl")}
        summ["resume"] = run(base, PORT / f"log_{name}_resume.txt")
        summ["resume"]["sample_identical"] = before["sample.json"] == (out / "sample.json").read_text()
        summ["resume"]["orbits_identical"] = before["orbits.jsonl"] == (out / "orbits.jsonl").read_text()
        ran = [s["info"].get("ran") for s in V.read_jsonl(out / "stages.jsonl")[-8:] if isinstance(s.get("info"), dict)]
        summ["resume"]["jobs_ran_on_second_start"] = ran
        summ["analysis"] = run([PY, str(PILOT_EXP / "analyse_regular_test.py"), "--config", str(cfgp), "--out",
                                str(PORT / f"{name}_analysis"), str(out)], PORT / f"log_{name}_analysis.txt")
    # what came out
    if (out / "sample.json").exists():
        s = json.loads((out / "sample.json").read_text())
        summ["sample"] = {"population": s["population"], "not_in_any_stratum": s["not_in_any_stratum"]["n"],
                          "not_in_any_stratum_verdicts": s["not_in_any_stratum"]["verdicts"],
                          "verdicts_family": s["verdicts_family"], "block_edges": s["block_edges"],
                          "block_population": s["block_population"], "n_sample": len(s["sample"])}
    if (out / "prep.jsonl").exists():
        prep = V.read_jsonl(out / "prep.jsonl")
        import collections
        summ["prep"] = {
            "n": len(prep), "status": dict(collections.Counter(r.get("status") for r in prep)),
            "errors": sorted({(r.get("error") or "")[:160] for r in prep if r.get("status") != "ok"}),
            "refine_method": dict(collections.Counter((r.get("refine") or {}).get("method") for r in prep)),
            "refine_attempted": int(sum(bool((r.get("refine") or {}).get("attempted")) for r in prep)),
            "refine_accepted": int(sum(bool((r.get("refine") or {}).get("accepted")) for r in prep)),
            "refine_errors": sorted({str((r.get("refine") or {}).get("error"))[:160] for r in prep if (r.get("refine") or {}).get("error")}),
            "meets_closure_bound": int(sum(bool((r.get("refine") or {}).get("meets_bound")) for r in prep)),
            "verdict": dict(collections.Counter((r.get("label") or {}).get("verdict") for r in prep)),
            "twist_status": dict(collections.Counter((r.get("twist") or {}).get("status") for r in prep)),
            "rigid": int(sum(bool((r.get("orb") or {}).get("rigid")) for r in prep))}
    if (out / "neighbours.jsonl").exists():
        import collections
        nbr = V.read_jsonl(out / "neighbours.jsonl")
        summ["neighbours"] = {"n": len(nbr), "status": dict(collections.Counter(r.get("status") for r in nbr)),
                              "errors": sorted({(r.get("error") or "")[:160] for r in nbr if r.get("status") == "error"})[:5]}
    V.write_json(PORT / f"summary_{name}.json", summ)
    return summ


def units():
    """What the pilot's helper does with the settings of PROTOCOL.md version 1.0 (no integration)."""
    sys.path.insert(0, str(PILOT_EXP))
    import pilot_lib as pl
    cfg = json.loads((PILOT_EXP / "config_pilot.json").read_text())
    out = {}
    # (a) nine-rung ladder from 1e-5: which rho does Y read?
    ladder = [1e-5, 3e-5, 1e-4, 3e-4, 1e-3, 3e-3, 1e-2, 3e-2, 1e-1]

    def fake(j, k, regular):
        h = {"alive": True, "megno": 1.0 if regular else 9.0, "drift": 0.0, "energy_err": 0.0, "excursion": 1.0}
        return {"status": "completed", "orbit": "x", "rho": ladder[j], "rho_index": j, "k": k, "energy_err": 0.0,
                "excursion_first_period": 1.0, "horizons": {"2000": h}}
    # regular at the two smallest rungs only: at rho = 1e-4 (index 2) NO neighbour is regular
    res = [fake(j, k, j < 2) for j in range(9) for k in range(32)]
    s = pl.summarise_orbit(res, 2000, pl.thresholds(cfg, True), cfg)
    out["nine_rung_ladder"] = {"share_by_rho": dict(zip(map(str, s["rho"]), s["share"])), "Y": s["Y"], "Y_next": s["Y_next"],
                               "reading": "Y is the share at the FIRST rung of the ladder (here 1e-5), not at rho = 1e-4: "
                                          "Y = 1 although no neighbour is regular at 1e-4"}
    # (b) drift test off through the config
    c2 = json.loads(json.dumps(cfg))
    c2["o3"]["thresholds"]["drift"] = float("inf")
    t = pl.thresholds(c2, True)
    out["drift_off_by_config"] = {"thresholds": {k: str(v) for k, v in t.items()},
                                  "json_text_needed": json.dumps({"drift": float("inf")}),
                                  "sensitivity_rows_degenerate": [str(pl.thresholds(c2, True, f)["drift"]) for f in (0.1, 10.0)],
                                  "reading": "possible only with the non-standard JSON token Infinity; the analysis then has no "
                                             "'with the drift test added' variant and its drift-sensitivity rows all equal the primary"}
    # (c) 64 neighbours at one rung
    try:
        int([32, 32, 64])
        out["n_neighbours_per_rung"] = "accepted"
    except TypeError as exc:
        out["n_neighbours_per_rung"] = f"run_regular_test.py reads int(o3['n_neighbours']) for every rung: a per-rung list fails ({exc})"
    V.write_json(PORT / "summary_units.json", out)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    todo = sys.argv[1:] or ["units", "benchmarks", "equal695"]
    for name in todo:
        if name == "units":
            units()
        else:
            print(json.dumps(family(name), indent=1, default=str))

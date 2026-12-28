"""Experiment 117, step 1: the normalising change of variables of every development orbit at 16
sections along the orbit, in two charts.

DEVELOPMENT PHASE, exploratory. Orbits: the 55 linearly stable Lagrange development orbits and
the 307 orbits of the five catalogue development sets (c_lib.items). For each orbit and each of
P_SECTIONS = 16 phases equally spaced in the stretched time: the order-3 jet of the reduced return
map (rfi.normal_form.reduced_map_jet, tolerance 1e-18) in the default chart of rfi.normal_form and
in the chart of the neighbour draw (c_lib.make_norm_frame), and from each the coefficients of the
normalising change of variables (validity_cap.normalising_map). At the record's starting state
also with tolerance 1e-15, and the complex coefficient tensors are kept. No neighbour is run.
Reserved test orbits are refused (guards of experiment 115). Nothing of hier114 / hpro114 is read.

Run from the campaign folder (resumable: an orbit whose file exists is skipped):
    nice -n 5 .env/bin/python -B experiments/117_validity_cap/c01_sections.py --workers 3
    nice -n 5 .env/bin/python -B experiments/117_validity_cap/c01_sections.py --workers 3 --conv
Writes results/117_validity_cap/sections/<set>__<id>.npz and sections_run.json; with --conv (64
sections for 79 orbits, a check of the number of sections) sections64/<set>__<id>.npz.
"""
from __future__ import annotations

import argparse
import multiprocessing as mp
import time

import c_lib as CL
from c_lib import np

CHARTS = ("default", "norm")


def work(item):
    from rfi import dynamics as dyn
    t0 = time.process_time()
    n = int(item.get("n_sections", CL.P_SECTIONS))
    orb, wk = item["orb"], item["work"]
    tf, wsec = CL.stretched_phases(orb, n)
    out = {"tfrac": tf, "wsec": wsec, "omega_stored": np.array(item["twist"]["omega"], float),
           "h2_stored": float(item["twist"]["h2_max"]), "h3_stored": float(item["twist"]["h3_max"]),
           "state_diff": float(np.abs(np.asarray(orb["state0"], float) - dyn.flatten(wk["q0"], wk["v0"])).max())}
    acc = {ch: {k: [] for k in ("h2", "h3", "quad_h", "quad_div", "cub_h", "cub_div", "cub_pow", "omega", "tau", "tau_asym", "sympl")} for ch in CHARTS}
    import validity_cap as VC
    for g in range(n):
        jets = CL.jets_at(wk, orb, shift=float(tf[g]), tol=1e-18, charts=CHARTS)
        for ch in CHARTS:
            co = CL.coefficients(jets[ch])
            a = acc[ch]
            a["h2"].append(co["h2_max"]); a["h3"].append(co["h3_max"])
            for k in ("quad_h", "quad_div", "cub_h", "cub_div"):
                a[k].append(co[k])
            a["cub_pow"].append(VC.cubic_power_table(co["terms"]))
            a["omega"].append(co["omega"]); a["tau"].append(co["tau"]); a["tau_asym"].append(co["tau_asym"])
            a["sympl"].append(max(jets[ch]["sympl_defect_rel"]))
            if g == 0:
                out[f"{ch}_H2"], out[f"{ch}_H3"], out[f"{ch}_lam"] = co["H2"], co["H3"], co["lam"]
                out[f"{ch}_sigma"] = np.array(co["sigma"])
                out[f"{ch}_form_is_constant"] = bool(jets[ch]["form_is_constant"])
        if g == 0 and not item.get("skip_loose"):
            loose = CL.jets_at(wk, orb, shift=0.0, tol=1e-15, charts=CHARTS)
            for ch in CHARTS:
                co = CL.coefficients(loose[ch])
                out[f"{ch}_h2_tol15"], out[f"{ch}_h3_tol15"] = co["h2_max"], co["h3_max"]
    for ch in CHARTS:
        for k, v in acc[ch].items():
            out[f"{ch}_{k}"] = np.array(v)
    out["cpu"] = time.process_time() - t0
    np.savez_compressed(item["path"], **out)
    return item["set"], item["id"], out["cpu"]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--limit", type=int, default=0, help="only LIMIT orbits of each set (trial runs)")
    ap.add_argument("--sets", default="")
    ap.add_argument("--conv", action="store_true",
                    help="convergence run: 64 sections for the 55 Lagrange orbits and the 6 orbits with the lowest ids of opened, R4, pilot2, R3; written to sections64/")
    a = ap.parse_args()
    nw = CL.workers(a.workers)
    print(CL.BANNER, flush=True)
    CL.SECT.mkdir(parents=True, exist_ok=True)
    its = CL.items()
    if a.sets:
        its = [it for it in its if it["set"] in a.sets.split(",")]
    if a.limit:
        seen, keep = {}, []
        for it in its:
            seen[it["set"]] = seen.get(it["set"], 0) + 1
            if seen[it["set"]] <= a.limit:
                keep.append(it)
        its = keep
    folder = CL.SECT
    if a.conv:
        folder = CL.OUT / "sections64"
        folder.mkdir(parents=True, exist_ok=True)
        keep = [it for it in its if it["set"] == "lagrange"]
        for s_ in ("opened", "R4", "pilot2", "R3"):
            keep += sorted((it for it in its if it["set"] == s_), key=lambda it: it["id"])[:6]
        its = keep
        for it in its:
            it["n_sections"], it["skip_loose"] = 64, True
    for it in its:
        it["path"] = str(folder / f"{it['set']}__{CL.safe_name(it['id'])}.npz")
    todo = [it for it in its if not CL.pathlib.Path(it["path"]).exists()]
    todo.sort(key=lambda it: -it["orb"]["steps_per_period"])
    print(len(its), "orbits,", len(todo), "to do", flush=True)
    t0, cpu = time.time(), 0.0
    with mp.get_context("spawn").Pool(nw) as pool:
        for i, (s, _oid, c) in enumerate(pool.imap_unordered(work, todo, chunksize=1)):
            cpu += c
            if (i + 1) % 20 == 0 or i + 1 == len(todo):
                print(i + 1, "of", len(todo), s, round(time.time() - t0), "s wall,", round(cpu), "s cpu", flush=True)
    if not a.limit:
        log = CL.OUT / "sections_run.json"
        calls = CL.json.loads(log.read_text())["calls"] if log.exists() else []
        calls.append({"sets": a.sets or "all", "conv_64_sections": bool(a.conv), "workers": nw, "orbits": len(its), "computed_in_this_call": len(todo),
                      "wall_s": time.time() - t0, "cpu_s": cpu})
        CL.write_json(log, {"banner": CL.BANNER, "sections": CL.P_SECTIONS, "calls": calls})
    print("wall", round(time.time() - t0), "s; cpu", round(cpu), "s")


if __name__ == "__main__":
    main()

"""Candidate (A): a fresh stratified sample of the opened family liliao_large/nonhier135445.

DEVELOPMENT-PHASE design work for round 3. This script integrates nothing. For the orbits of
the family that opening 1 did not sample it reads only what
results/080_lockbox/liliao_large__nonhier135445/labels.jsonl already holds (id, verdict, margin,
number of integrator steps of the label) and the masses written in the id. No neighbour run and
no twist calculation is made.

Steps
  1. exclusion list: every orbit id of the family named in a result file of opening 1 and of the
     work that followed it (list of scanned files in the output), except the three kinds of file
     that hold a row for every orbit of the family;
  2. check of the copied sampling functions: the frozen draw of the 417 orbits is reproduced;
  3. strata of PROTOCOL.md section 7 on the remaining orbits; a seeded random order per stratum;
  4. measured neighbour cost per orbit and per rung of the 417 sampled orbits, by stratum
     (development data), and from it the cost of a design;
  5. outcome shares of the 141 sampled linearly stable orbits by stratum (development data),
     as the basis of the expected class counts of a fresh sample.

Run from the investigation root:
    nice -n 5 .env/bin/python experiments/102_round3_sets/s01_A_sampling.py
Writes results/102_round3_sets/A_exclusions.json, A_candidates.json, A_cost_basis.json.
"""
from __future__ import annotations

import collections
import csv
import json
import re
import time

import numpy as np

import r3lib as L

SEED = 20261227                 # not used before in the campaign (grep of experiments/ and results/)
STREAM = f"{L.FAMILY}:round3"   # text of the random stream; the stratum index is the third key
LIST_MAX = 512                  # ids written per stratum (all of them when the stratum is smaller)
ID_RE = re.compile(rb"liliao_large:nonhier135445:\d\.\d{3}_\d\.\d{3}")

# Files that hold one row per orbit of the family (labels or flags of all 135,445 orbits, or
# predictions for all of them). Naming an orbit there is not a use of that orbit. Besides these
# names, any file that names more than half of the family is treated the same way and listed.
WHOLE_FAMILY = ("labels.jsonl", "flags.json", "hboundary_predictions.npz", "hboundary.json",
                "family_labels.npz", "flag_undecided.csv")
OWN = "102_round3_sets"         # this experiment's own output folder is not scanned


def scan_ids(path):
    ids = set()
    with open(path, "rb") as f:
        tail = b""
        while True:
            buf = f.read(1 << 24)
            if not buf:
                break
            buf = tail + buf
            ids.update(m.group(0).decode() for m in ID_RE.finditer(buf))
            tail = buf[-64:]
    return ids


def grid(oid):
    a, b = oid.rsplit(":", 1)[1].split("_")
    return int(round(float(a) * 1000)), int(round(float(b) * 1000))


def block(oid, m1_edges=(0.9, 1.0), m2_edges=(0.95,)):
    """Mass-plane block of the frozen analysis (config key analysis.blocks, rule 'explicit')."""
    a, b = grid(oid)
    return f"b{int(np.searchsorted(m1_edges, a / 1000, side='right'))}{int(np.searchsorted(m2_edges, b / 1000, side='right'))}"


def pair_close(ids, k=2):
    if len(ids) < 2:
        return 0
    g = np.array([grid(o) for o in ids])
    d = np.abs(g[:, None, :] - g[None, :, :]).max(axis=2)
    np.fill_diagonal(d, 10 ** 6)
    return int((d.min(axis=1) <= k).sum())


def main():
    L.require_sealed()
    t0 = time.time()
    cfg = json.loads((L.RUN080 / "config_used.json").read_text())["config"]
    strata = cfg["sample"]["strata"]
    names = [s["name"] for s in strata] + ["undecided"]
    sample_file = json.loads((L.RUN080 / "sample.json").read_text())
    sample = sample_file["sample"]
    sampled = {s["id"] for s in sample}

    # ---- labels of the whole family (allowed: verdict, margin; nsteps and cpu for the cost)
    lab = {}
    with open(L.RUN080 / "labels.jsonl") as f:
        for line in f:
            r = json.loads(line)
            lab[r["id"]] = {"verdict": r["verdict"], "margin": r["margin"], "nsteps": r.get("nsteps"),
                            "cpu_seconds": r.get("cpu_seconds")}

    def sampling_stratum(row):
        v = row["verdict"]
        if v == "undecided":
            return "undecided"
        if v not in ("stable", "unstable"):
            return None
        return L.stratum_of(row["margin"], strata)

    by = collections.defaultdict(list)
    for oid, row in lab.items():
        s = sampling_stratum(row)
        if s:
            by[s].append(oid)
    pop = {n: len(by[n]) for n in names}

    # ---- 2. check: reproduce the frozen draw
    def n_for(name):
        over = cfg["sample"].get("n_per_stratum_override") or {}
        if name in over:
            return int(over[name])
        kind = "undecided" if name == "undecided" else ("stable" if name.startswith("st") else "unstable")
        return int(cfg["sample"]["n_per_stratum"][kind])
    redraw = {}
    for i, name in enumerate(names):
        ids = sorted(by[name])
        take = min(n_for(name), len(ids))
        rng = L.stable_rng(cfg["seed"], L.FAMILY, i)
        redraw[name] = [ids[j] for j in rng.choice(len(ids), take, replace=False)] if take else []
    stored = collections.defaultdict(list)
    for s in sorted(sample, key=lambda s: s["draw"]):
        stored[s["stratum_sampling"]].append(s["id"])
    check = {"population_equals_sample_json": pop == sample_file["population"],
             "frozen_draw_reproduced": all(redraw[n] == stored[n] for n in names),
             "n_redrawn": int(sum(len(v) for v in redraw.values()))}
    if not (check["population_equals_sample_json"] and check["frozen_draw_reproduced"]):
        raise SystemExit(f"check failed: {check}")

    # ---- 1. exclusion list
    per_file, excl = [], set()
    skipped = []
    scan_dirs = sorted("results/" + d.name for d in (L.ROOT / "results").iterdir() if d.is_dir() and d.name != OWN)
    for d in scan_dirs:
        base = L.ROOT / d
        for p in sorted(base.rglob("*")):
            if not p.is_file():
                continue
            rel = str(p.relative_to(L.ROOT))
            if p.name in WHOLE_FAMILY:
                skipped.append(rel)
                continue
            ids = scan_ids(p)
            if len(ids) > len(lab) // 2:          # a row for (nearly) every orbit of the family: not a use of an orbit
                skipped.append(rel + f" (names {len(ids)} ids)")
                continue
            if ids:
                per_file.append({"file": rel, "ids_named": len(ids), "not_among_the_417": len(ids - sampled)})
                excl |= ids
    excl |= sampled
    unknown = sorted(i for i in excl if i not in lab)
    excl_in_family = sorted(i for i in excl if i in lab)
    not_sampled = sorted(set(excl_in_family) - sampled)
    # where the ids that are not among the 417 come from
    origin = collections.Counter()
    for row in per_file:
        if row["not_among_the_417"]:
            origin[row["file"].split("/")[1] + "/" + ("postfreeze" if "/postfreeze/" in row["file"] else "other")] += 0
    excl_by_stratum = collections.Counter(sampling_stratum(lab[i]) for i in excl_in_family)
    extra_by_stratum = collections.Counter(sampling_stratum(lab[i]) for i in not_sampled)
    L.write_json(L.OUT / "A_exclusions.json", {
        "status": "development-phase design work; no outcome of an unsampled orbit was computed",
        "rule": "every id of the family (pattern liliao_large:nonhier135445:d.ddd_d.ddd) found in a file under "
                + "results/ (every experiment folder except results/" + OWN + "), except files named " + ", ".join(WHOLE_FAMILY)
                + " (one row per orbit of the family: labels, flags, predictions), plus the 417 ids of sample.json",
        "folders_scanned": scan_dirs, "files_with_ids": per_file, "files_not_scanned_whole_family": skipped,
        "n_excluded": len(excl_in_family), "n_sampled_in_opening_1": len(sampled),
        "n_excluded_not_among_the_417": len(not_sampled),
        "ids_found_that_are_not_family_records": unknown,
        "excluded_by_stratum": dict(excl_by_stratum), "excluded_not_among_the_417_by_stratum": dict(extra_by_stratum),
        "excluded_ids": excl_in_family})

    # ---- 3. strata of the remaining orbits and the seeded order
    dev_grid = np.array([grid(i) for i in sorted(sampled)])
    excl_set = set(excl_in_family)
    out_strata = {}
    taken = []                            # grid points of the orbits already in the proposed sample
    for i, name in enumerate(names):
        ids = sorted(o for o in by[name] if o not in excl_set)
        rng = L.stable_rng(SEED, STREAM, i)
        order = [ids[j] for j in rng.permutation(len(ids))] if ids else []
        g = np.array([grid(o) for o in order]).reshape(-1, 2)
        dist = (np.abs(g[:, None, :] - dev_grid[None, :, :]).max(axis=2).min(axis=1) if len(order) else np.array([]))
        guard = {f"at_least_{k}_grid_steps_from_every_sampled_orbit": int((dist >= k).sum()) for k in (1, 2, 3, 5)}
        rows = [{"draw": k, "id": o, "margin": lab[o]["margin"], "verdict_rung0": lab[o]["verdict"],
                 "label_nsteps": lab[o]["nsteps"], "grid_steps_to_nearest_orbit_of_the_417": int(dist[k])}
                for k, o in enumerate(order[:LIST_MAX])]
        n_take = L.PROPOSED_A.get(name, 0)
        ok = [k for k in range(len(order)) if name in L.GUARD_EXEMPT_A or dist[k] >= L.GUARD_A]
        chosen = []
        for k in ok:                      # walk the draw order; spacing to every orbit already taken (all strata)
            if len(chosen) == n_take:
                break
            gk = grid(order[k])
            if name not in L.GUARD_EXEMPT_A and any(max(abs(gk[0] - c[0]), abs(gk[1] - c[1])) < L.SPACING_A for c in taken):
                continue
            chosen.append(order[k]); taken.append(gk)
        if len(chosen) < n_take:
            raise SystemExit(f"{name}: only {len(chosen)} orbits pass the guard and the spacing, {n_take} wanted")
        m = np.array([lab[o]["margin"] for o in order], dtype=float)
        ns = np.array([lab[o]["nsteps"] or np.nan for o in order], dtype=float)
        out_strata[name] = {
            "text": next((s["text"] for s in strata if s["name"] == name), "undecided at rung 0 (double precision)"),
            "population_family": pop[name], "excluded": int(excl_by_stratum.get(name, 0)),
            "eligible": len(order), "eligible_by_guard_distance": guard,
            "margin_quantiles_eligible": L.quantiles(m), "label_nsteps_quantiles_eligible": L.quantiles(ns),
            "proposed_n": n_take, "guard_applied": name not in L.GUARD_EXEMPT_A,
            "eligible_passing_the_guard": len(ok),
            "proposed_sample": chosen,
            "proposed_sample_draw_positions": [order.index(o) for o in chosen],
            "proposed_sample_margin_quantiles": L.quantiles([lab[o]["margin"] for o in chosen]) if chosen else None,
            "proposed_sample_blocks": dict(collections.Counter(block(o) for o in chosen)),
            "proposed_sample_orbits_within_2_grid_steps_of_another_proposed_orbit": pair_close(chosen),
            "n_listed": len(rows), "candidates_in_draw_order": rows}
    # ---- 4. measured neighbour cost of the 417 (development data)
    st_of = {s["id"]: s["stratum"] for s in sample}
    ladder = [float(r) for r in cfg["o3"]["rho_ladder"]]
    cpu = collections.defaultdict(lambda: np.zeros(len(ladder)))
    cnt = collections.defaultdict(lambda: np.zeros(len(ladder)))
    alive = collections.defaultdict(lambda: np.zeros(len(ladder)))
    with open(L.RUN080 / "neighbours.jsonl") as f:
        for line in f:
            r = json.loads(line)
            j = int(r["rho_index"])
            cpu[r["orbit"]][j] += r["cpu_integrate"] + r["cpu_indicators"]
            cnt[r["orbit"]][j] += 1
            alive[r["orbit"]][j] += r["t_end"] / float(cfg["o3"]["run"]["n_periods"])
    prep = {r["id"]: r for r in L.read_jsonl(L.RUN080 / "prep.jsonl")}
    cost = {}
    for name in names[:-1]:
        ids = [o for o in cpu if st_of[o] == name]
        if not ids:
            continue
        per_nb = np.array([cpu[o] / cnt[o] for o in ids])            # CPU s per neighbour, orbit x rung
        tot = np.array([cpu[o].sum() for o in ids])
        spp = np.array([prep[o]["orb"]["steps_per_period"] for o in ids if o in prep and prep[o].get("orb")], dtype=float)
        lns = np.array([lab[o]["nsteps"] for o in ids], dtype=float)
        tw = np.array([prep[o].get("cpu_twist") or np.nan for o in ids if o in prep], dtype=float)
        pr = np.array([prep[o].get("cpu_prep") or np.nan for o in ids if o in prep], dtype=float)
        cost[name] = {"n_orbits": len(ids), "neighbours_per_orbit": int(cnt[ids[0]].sum()),
                      "cpu_seconds_per_orbit": {"mean": float(tot.mean()), "median": float(np.median(tot)),
                                                "q90": float(np.quantile(tot, 0.9)), "max": float(tot.max())},
                      "cpu_hours_all_orbits_of_the_stratum": float(tot.sum() / 3600),
                      "mean_cpu_seconds_per_neighbour_by_rung": per_nb.mean(axis=0).tolist(),
                      "mean_fraction_of_2000_periods_integrated_by_rung":
                          np.array([alive[o] / cnt[o] for o in ids]).mean(axis=0).tolist(),
                      "steps_per_period_prep_median": float(np.median(spp)) if spp.size else None,
                      "label_nsteps_median": float(np.median(lns)),
                      "cpu_twist_seconds_mean": float(np.nanmean(tw)) if tw.size else None,
                      "cpu_prep_seconds_mean": float(np.nanmean(pr)) if pr.size else None}
    total_cpu_h = float(sum(c.sum() for c in cpu.values()) / 3600)
    # ---- 5. outcome shares of the sampled linearly stable orbits (development data)
    q1 = list(csv.DictReader(open(L.ROOT / "results/084_opening1_diagnosis/q1_linearly_stable_orbits.csv")))
    shares = {}
    for name in ("st1", "st2", "st3", "st4"):
        rr = [r for r in q1 if r["stratum"] == name]
        r50 = np.array([float(r["rho50_departure_off"]) for r in rr])
        code = collections.Counter(int(r["rho50_code_departure_off"]) for r in rr)
        shares[name] = {"n": len(rr), "Y1_primary": int(sum(int(r["Y_primary"]) for r in rr)),
                        "Y1_departure_off": int(sum(int(r["Y_departure_off"]) for r in rr)),
                        "rho50_departure_off_inside_below_above_ladder": [code.get(0, 0), code.get(-1, 0), code.get(1, 0)],
                        "rho50_departure_off_at_or_below_1e-4": int((r50 <= 1e-4).sum()),
                        "rho50_departure_off_quantiles": L.quantiles(r50, (0, .25, .5, .75, 1)),
                        "rho_S2_quantiles": L.quantiles([float(r["rho_S2"]) for r in rr], (0, .25, .5, .75, 1)),
                        "twist_ok": int(sum(prep[L.FAMILY + ":" + r["orbit"]]["twist"]["status"] == "ok" for r in rr))}
    L.write_json(L.OUT / "A_cost_basis.json", {
        "status": "development data: the 417 orbits sampled in opening 1",
        "source_files": ["results/080_lockbox/liliao_large__nonhier135445/neighbours.jsonl", "prep.jsonl", "labels.jsonl",
                         "results/084_opening1_diagnosis/q1_linearly_stable_orbits.csv"],
        "rho_ladder": ladder, "neighbours_per_rung": "32, and 64 at rho = 1e-4 (320 per orbit)",
        "cpu_hours_all_417_orbits": total_cpu_h, "by_stratum": cost,
        "outcomes_of_sampled_linearly_stable_orbits_by_stratum": shares})
    L.write_json(L.OUT / "A_candidates.json", {
        "status": "development-phase proposal for round 3; not frozen; no outcome of a listed orbit was computed",
        "family": "liliao_large/nonhier135445 (opened in opening 1)", "n_family": len(lab),
        "labels_file": "results/080_lockbox/liliao_large__nonhier135445/labels.jsonl (rung 0, double precision)",
        "strata_definition": "PROTOCOL.md section 7 / experiments/080_lockbox/config_lockbox.json key sample.strata; "
                             "the stratum of an orbit is that of its rung-0 margin when its rung-0 verdict is decided, "
                             "'undecided' otherwise",
        "seed": SEED, "stream_text": STREAM,
        "order_rule": "per stratum i (position in the list st1, st2, st3, st4, un1, un2, un3, un4, un5, undecided): "
                      "sort the eligible ids as strings; rng = numpy.random.default_rng(numpy.random.SeedSequence("
                      "[seed, zlib.crc32(stream_text), i])); order = ids[rng.permutation(len(ids))]. A sample of n "
                      "orbits of a stratum is the first n of its order.",
        "exclusion_file": "results/102_round3_sets/A_exclusions.json", "n_excluded": len(excl_in_family),
        "proposal": {"orbits_per_stratum": L.PROPOSED_A, "guard_grid_steps": L.GUARD_A, "spacing_grid_steps": L.SPACING_A,
                     "guard_not_applied_to": list(L.GUARD_EXEMPT_A),
                     "rule": "strata in the order st1, st2, st3, st4, un1, ..., un5; per stratum walk the draw order and take an orbit "
                             "when (i) its distance to the nearest of the 417 orbits sampled in opening 1 is at least guard_grid_steps "
                             "and (ii) its distance to every orbit already taken, of any stratum, is at least spacing_grid_steps, until n "
                             "orbits are taken. Distance: the larger of |m1 - m1'| and |m2 - m2'|, in units of 0.001. Neither condition "
                             "in the strata named in guard_not_applied_to (all eligible orbits of st2 are taken).",
                     "n_orbits": int(sum(L.PROPOSED_A.values()))},
        "checks": check, "list_max_per_stratum": LIST_MAX, "strata": out_strata})
    print("check", check)
    print("excluded", len(excl_in_family), "of which not among the 417:", len(not_sampled), dict(extra_by_stratum))
    print("ids found that are not family records:", unknown)
    for row in per_file:
        if row["not_among_the_417"]:
            print("  ", row)
    for n in names:
        s = out_strata[n]
        print(n, "family", s["population_family"], "excluded", s["excluded"], "eligible", s["eligible"], "pass guard", s["eligible_passing_the_guard"],
              "proposed", s["proposed_n"], "last draw position", (s["proposed_sample_draw_positions"] or [None])[-1],
              "blocks", s["proposed_sample_blocks"], "close pairs", s["proposed_sample_orbits_within_2_grid_steps_of_another_proposed_orbit"])
    for n, c in cost.items():
        print(n, c["n_orbits"], "cpu/orbit mean %.0f s" % c["cpu_seconds_per_orbit"]["mean"],
              "per neighbour by rung", [round(x, 2) for x in c["mean_cpu_seconds_per_neighbour_by_rung"]])
    for n, s in shares.items():
        print(n, s)
    print("seconds", round(time.time() - t0, 1))


if __name__ == "__main__":
    main()

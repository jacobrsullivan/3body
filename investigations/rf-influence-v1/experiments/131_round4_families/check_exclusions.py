"""Round 4, experiment 131 (families), step 4: exclusions and shared masses.

DEVELOPMENT PHASE, before the round-4 freeze. Parameters only: nothing is computed on an orbit.
Every comparison is "equal to a relative 1e-9 in every compared number" (r4f_lib.REL_TOL).

Checked, for every list of this experiment (test and pilot):
 1. no candidate has the mass triple of one of the 259 orbits on which the scout "families"
    computed a stability quantity (all_orbits_with_stability_computed.csv). The comparison is by
    the three masses alone, which excludes MORE than a comparison of all parameters would;
 2. no two lists share a mass triple (as drawn, and sorted by size), and no two lists share a
    pair of light masses (sets N1, N2, N3) to the tolerance; no candidate id occurs twice;
 3. set K: no candidate has the (beta, q, e) of an elliptic Lagrange orbit that rounds 1 to 3
    examined, as far as this task could list them without opening a file under data/: the 480
    candidates of the round-3 list of set L, the 227 entries of
    results/113_lagrange_dev/dev_exclusion_list.json (development draws and the 8 pilot orbits),
    the 912 grid points of results/111_lagrange_rehearsal/grid.jsonl;
 4. set U4: no candidate has the (q_in, q_out, X) of a prograde hierarchical orbit that round 3
    examined: the 600 candidates of the round-3 list of set U, its 6 pilot orbits, the 684 grid
    and edge points of results/114_unseen_family/prograde/grid.jsonl.
 5. the stand-in draws of experiment 132 (LOGBOOK.md entry 26, decision 11): the 136 elliptic
    Lagrange draws of results/132_round4_rule/standin_parameters.json (`every_draw_examined`; the
    24 kept orbits are among them), on which experiment 132 computed a linear stability label,
    and for the kept ones both forms of the rule. They are development orbits of a seen family.
    (a) Set K, the only list of elliptic Lagrange solutions: no candidate has the (beta, q, e) of
    a stand-in draw; the nearest draw is also given as a distance in the unit box of the region
    of set K (beta, log10 q, e). (b) Every list: no candidate has the mass triple of a stand-in
    draw, compared as shares of the total mass, sorted by size (a stand-in has total mass 1; the
    lists N1, N2, N3 and U4 do not). This excludes MORE than membership of a family would: a
    stand-in is an elliptic Lagrange solution and cannot be a member of N1, N2, N3 or U4.
    A candidate that coincided with a draw would be REPORTED here and the check would fail;
    nothing is removed from a list by this script.
The lists of round 3 are compared by their parameters; no id of a round-3 test orbit is read
into a result or written anywhere.

Run from the campaign folder, with PYTHONDONTWRITEBYTECODE=1 exported:
    .env/bin/python -B experiments/131_round4_families/check_exclusions.py
Writes results/131_round4_families/exclusions.json. Exit status 1 when a check fails.
"""
from __future__ import annotations

import itertools
import json
import sys

import numpy as np

import r4f_lib as F
import r4f_lists as L


def lagrange_examined():
    import fam_k_lagrange as K
    out = {"round-3 list of set L (480 candidates)": [list(map(float, p)) for p in K.LF.test_params()],
           "pilot orbits of experiment 111": [list(p[1:]) for p in K.LF.pilot_params()]}
    d = json.loads((F.ROOT / "results" / "113_lagrange_dev" / "dev_exclusion_list.json").read_text())
    cols = d["columns"]
    names = cols if isinstance(cols, list) else None
    rows = d["orbits"]
    if names and all(k in names for k in ("beta", "q", "e")):
        ib, iq, ie = names.index("beta"), names.index("q"), names.index("e")
    else:
        ib, iq, ie = 1, 2, 3
    out["dev_exclusion_list.json of experiment 113 (%d entries)" % len(rows)] = [[float(r[ib]), float(r[iq]), float(r[ie])] for r in rows]
    g = F.read_jsonl(F.ROOT / "results" / "111_lagrange_rehearsal" / "grid.jsonl")
    out["grid of experiment 111 (%d points)" % len(g)] = [[float(r["beta"]), float(r["q"]), float(r["e"])] for r in g]
    return out


def prograde_examined():
    import fam_u4_prograde as U
    out = {"round-3 list of set U (600 candidates)": [list(map(float, p)) for p in U.UP.test_params()],
           "pilot orbits of experiment 114, prograde": [list(p[1:]) for p in U.UP.pilot_params()]}
    g = F.read_jsonl(F.ROOT / "results" / "114_unseen_family" / "prograde" / "grid.jsonl")
    out["grid and edge points of experiment 114, prograde (%d points)" % len(g)] = [[float(r["q_in"]), float(r["q_out"]), float(r["X"])] for r in g]
    return out


STANDIN_FILE = F.ROOT / "results" / "132_round4_rule" / "standin_parameters.json"


def standin_draws():
    """The stand-in draws of experiment 132: rows (beta, q, e), their mass triples from the closed
    form of the Lagrange family, and their ids. Read, never edited."""
    import fam_k_lagrange as K
    d = json.loads(STANDIN_FILE.read_text())
    rows = d["every_draw_examined"]
    ids = {r["id"] for r in rows}
    if not all(r["id"] in ids for r in d["kept"]):
        raise RuntimeError("a kept stand-in orbit is not among the draws examined")
    par = [[float(r["beta"]), float(r["q"]), float(r["e"])] for r in rows]
    mas = [list(map(float, K.LF.masses_from(r["beta"], r["q"]))) for r in rows]
    for r, m in zip(rows, mas):
        if not F.same_params([r["m2"], r["m3"]], m[1:], 1e-9):
            raise RuntimeError("masses of stand-in %s do not follow from its (beta, q)" % r["id"])
    return {"rows": rows, "params": par, "masses": mas, "n_kept": len(d["kept"]),
            "by_class": dict(__import__("collections").Counter(r["class"] for r in rows))}


def unit_box_K(p):
    """(beta, q, e) as a point of the unit box of the region of set K (beta, log10 q, e)."""
    import math
    import fam_k_lagrange as K
    R = K.REGION
    return [(p[0] - R["beta"][0]) / (R["beta"][1] - R["beta"][0]),
            (math.log10(p[1]) - R["log10_q"][0]) / (R["log10_q"][1] - R["log10_q"][0]),
            (p[2] - R["e"][0]) / (R["e"][1] - R["e"][0])]


def shares(m):
    """A mass triple as shares of the total mass, sorted by size."""
    m = np.sort(np.asarray(m, dtype=float))
    return (m / m.sum()).tolist()


def run(verbose=True):
    """(all checks hold, the result table)."""
    def say(*a):
        if verbose:
            print(*a)

    ok = True
    res = {"status": F.BANNER, "relative_tolerance": F.REL_TOL, "lists": {}, "pairs_of_lists": [], "set_K": {}, "set_U4": {}}
    ex_m, _ = F.scout_exclusion_masses()
    res["scout_orbits_excluded"] = len(ex_m)
    masses, cands, ids = {}, {}, []
    for key, kind in L.all_lists():
        if not L.list_path(key, kind).exists():
            say("missing list: %s %s" % (key, kind))
            ok = False
            continue
        mod = L.module(key)
        snap = L.load(key, kind)
        cs = snap["candidates"]
        ms = [list(map(float, mod.masses_of(c))) for c in cs]
        recs = {r["id"]: r for r in snap["records"] + snap["not_closed"]}
        bad_rec = [c["id"] for c, m in zip(cs, ms) if c["id"] in recs and not F.same_params(recs[c["id"]]["masses"], m, 1e-15)]
        name = "%s_%s" % (key, kind)
        masses[name], cands[name] = ms, cs
        ids += [c["id"] for c in cs]
        hit = [c["id"] for c, m in zip(cs, ms) if any(F.same_params(m, e) for e in ex_m)]
        near = min(F.nearest_rel(m, ex_m) for m in ms)
        res["lists"][name] = {"n_candidates": len(cs), "candidates_with_the_masses_of_a_scout_orbit": hit,
                              "nearest_scout_orbit_relative_distance_of_masses": near,
                              "records_whose_masses_differ_from_the_draw": bad_rec}
        ok = ok and not hit and not bad_rec
        say("%-9s %4d candidates; with the masses of a scout orbit: %d; nearest scout orbit at relative %.3g" % (name, len(cs), len(hit), near))
    dup = [i for i, n in __import__("collections").Counter(ids).items() if n > 1]
    res["duplicate_ids"] = dup
    ok = ok and not dup
    for a, b in itertools.combinations(sorted(masses), 2):
        A, B = np.asarray(masses[a]), np.asarray(masses[b])
        As, Bs = np.sort(A, axis=1), np.sort(B, axis=1)
        near = min(F.nearest_rel(m, Bs) for m in As)
        shared = int(sum(1 for m in As if F.nearest_rel(m, Bs) <= F.REL_TOL))
        row = {"lists": [a, b], "shared_mass_triples": shared, "nearest_relative_distance_of_mass_triples": near}
        if a[:2] in ("N1", "N2", "N3") and b[:2] in ("N1", "N2", "N3"):
            la, lb = np.sort(A[:, :2], axis=1), np.sort(B[:, :2], axis=1)
            row["shared_light_mass_pairs"] = int(sum(1 for m in la if F.nearest_rel(m, lb) <= F.REL_TOL))
            row["shared_single_light_masses"] = int(sum(1 for x in la.ravel() if np.min(np.abs(lb.ravel() - x) / np.maximum(lb.ravel(), x)) <= F.REL_TOL))
            ok = ok and row["shared_light_mass_pairs"] == 0 and row["shared_single_light_masses"] == 0
        ok = ok and shared == 0
        res["pairs_of_lists"].append(row)
    say("pairs of lists compared: %d; with a shared mass triple: %d" % (
        len(res["pairs_of_lists"]), sum(1 for r in res["pairs_of_lists"] if r["shared_mass_triples"])))
    for key, examined, pk, store in (("K", lagrange_examined, ("beta", "q", "e"), "set_K"), ("U4", prograde_examined, ("q_in", "q_out", "X"), "set_U4")):
        name = key + "_test"
        if name not in cands:
            continue
        P = [[float(c[k]) for k in pk] for c in cands[name]]
        for label, table in examined().items():
            hit = int(sum(1 for p in P if any(F.same_params(p, t) for t in table)))
            near = min(F.nearest_rel(p, table) for p in P)
            res[store][label] = {"n_entries": len(table), "candidates_with_the_parameters_of_an_entry": hit,
                                 "nearest_relative_distance": near}
            ok = ok and hit == 0
            say("%s against %s: %d equal; nearest at relative %.3g" % (key, label, hit, near))
    # 5. the stand-in draws of experiment 132
    st = standin_draws()
    blk = {"file": str(STANDIN_FILE.relative_to(F.ROOT)), "file_sha256": F.sha256_file(STANDIN_FILE),
           "n_draws": len(st["rows"]), "n_kept": st["n_kept"], "draws_by_class": st["by_class"], "lists": {}}
    sh_st = [shares(m) for m in st["masses"]]
    for name in sorted(masses):
        sh = [shares(m) for m in masses[name]]
        hit = [c["id"] for c, m in zip(cands[name], sh) if any(F.same_params(m, t) for t in sh_st)]
        near = min(F.nearest_rel(m, sh_st) for m in sh)
        blk["lists"][name] = {"candidates_with_the_mass_shares_of_a_standin_draw": hit,
                              "nearest_relative_distance_of_mass_shares": near}
        ok = ok and not hit
        say("%-9s against the %d stand-in draws of experiment 132 by mass shares: %d equal; nearest at relative %.3g" % (
            name, len(sh_st), len(hit), near))
    if "K_test" in cands:
        P = [[float(c[k]) for k in ("beta", "q", "e")] for c in cands["K_test"]]
        hit = [c["id"] for c, p in zip(cands["K_test"], P) if any(F.same_params(p, t) for t in st["params"])]
        ub_k = np.asarray([unit_box_K(p) for p in P])
        ub_s = np.asarray([unit_box_K(p) for p in st["params"]])
        inside = np.all((ub_s >= 0.0) & (ub_s <= 1.0), axis=1)
        dist = np.sqrt(((ub_s[:, None, :] - ub_k[None, :, :]) ** 2).sum(axis=2))
        i, j = np.unravel_index(int(np.argmin(dist)), dist.shape)
        blk["set_K_by_beta_q_e"] = {
            "candidates_with_the_parameters_of_a_standin_draw": hit,
            "nearest_relative_distance": min(F.nearest_rel(p, st["params"]) for p in P),
            "standin_draws_inside_the_region_of_set_K": int(inside.sum()),
            "smallest_distance_in_the_unit_box": float(dist.min()),
            "nearest_pair": {"standin": st["rows"][int(i)]["id"], "candidate": cands["K_test"][int(j)]["id"]},
            "standin_draws_closer_than_0.01_in_the_unit_box": int((dist.min(axis=1) < 0.01).sum())}
        ok = ok and not hit
        say("K against the stand-in draws by (beta, q, e): %d equal; nearest at relative %.3g; %d draws inside the region of K; "
            "smallest distance in the unit box %.4f" % (len(hit), blk["set_K_by_beta_q_e"]["nearest_relative_distance"],
                                                       int(inside.sum()), float(dist.min())))
    blk["consequence"] = ("no candidate coincides with a stand-in draw; nothing was removed" if not any(
        v["candidates_with_the_mass_shares_of_a_standin_draw"] for v in blk["lists"].values()) and not blk.get(
        "set_K_by_beta_q_e", {}).get("candidates_with_the_parameters_of_a_standin_draw") else
        "A CANDIDATE COINCIDES WITH A STAND-IN DRAW: reported, not removed; the coordinator decides")
    res["standin_draws_of_experiment_132"] = blk
    res["all_checks_hold"] = bool(ok)
    res["not_checked"] = ("The benchmark Lagrange records of rounds 1 and 2 under data/benchmarks and the circular Lagrange orbit of "
                          "experiment 050 were not compared with set K: this task opens no file under data/. Set K has e of at least "
                          "0.10, so a circular orbit cannot be a member.")
    return bool(ok), res


def main():
    print(F.BANNER)
    ok, res = run()
    F.write_json(F.OUT / "exclusions.json", res)
    print("all checks hold:", ok)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()

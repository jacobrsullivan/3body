"""Profiles of the candidate sets of round 3: counts, masses, scaled period, what was measured.

DEVELOPMENT-PHASE design work. Every catalogue is read through rfi.catalog.load, which strips
the stability fields of lock-box subsets (the script stops if a lock-box record arrives without
the mark `sealed`). For the still-sealed subsets (B) liliao_planar/unequal1349 and
(C) hristov/free24582 only these fields are used: id, masses, period, the catalogue's scaled
period, starting positions and velocities, class or symmetry names. Nothing is integrated here
and no stability quantity is computed.

Scaled period used throughout:  T* = T |E|^(3/2) / mbar^(5/2),  mbar = (m1 + m2 + m3) / 3,
E the energy in the centre-of-mass frame, computed from the starting state and the masses.
It equals the Sofia catalogue's T* for unit masses and is the column `tstar` of
data/derived/orbit_index (schema file). The code's `scale_free_period` is T* / 3^(5/2) = T* / 15.59.

For the open subsets (development and validation tiers) the script also counts the source's
open flags and the orbits for which neighbour runs or a twist calculation are stored.

Run from the investigation root (about 1 minute, one process):
    nice -n 5 .env/bin/python experiments/102_round3_sets/s02_profiles.py
Writes results/102_round3_sets/profiles.json and profiles.md.
"""
from __future__ import annotations

import collections
import json
import re
import time

import numpy as np

import r3lib as L

from rfi import catalog  # noqa: E402

ORBIT_RE = re.compile(r'"orbit": "([^"]+)"')
NEIGHBOUR_GLOBS = ["results/050_o3_dev/runs*.jsonl", "results/070_regular_pilot/*/neighbours.jsonl",
                   "results/071_regular_pilot_verify/*neighbours.jsonl",
                   "results/071_regular_pilot_verify/portability/*/neighbours.jsonl",
                   "results/080_lockbox/*/neighbours.jsonl", "results/083_opening1_remeasure/*neighbours.jsonl",
                   "results/090_replication/R*/neighbours.jsonl", "results/102_round3_sets/D_pilot_neighbours.jsonl"]
TWIST_GLOBS = ["results/060_twist_dev/*.jsonl", "results/061_twist_stab971/stab971.jsonl",
               "results/070_regular_pilot/*/prep.jsonl", "results/071_regular_pilot_verify/portability/*/prep.jsonl",
               "results/080_lockbox/*/prep.jsonl", "results/090_replication/R*/prep.jsonl"]


def tstar_of(rec):
    m = np.asarray(rec["masses"], dtype=float)
    q = np.asarray(rec["q0"], dtype=float)
    v = np.asarray(rec["v0"], dtype=float)
    v = v - (m[:, None] * v).sum(0) / m.sum()
    kin = 0.5 * float((m[:, None] * v ** 2).sum())
    pot = 0.0
    for i in range(3):
        for j in range(i + 1, 3):
            pot -= m[i] * m[j] / float(np.linalg.norm(q[i] - q[j]))
    e = kin + pot
    return float(rec["period"]) * abs(e) ** 1.5 / (m.sum() / 3.0) ** 2.5, e


def main():
    L.require_sealed()
    t0 = time.time()
    # ids with stored neighbour runs / twist data
    measured = set()
    scanned_n = []
    for g in NEIGHBOUR_GLOBS:
        for p in sorted(L.ROOT.glob(g)):
            scanned_n.append(str(p.relative_to(L.ROOT)))
            with open(p) as f:
                for line in f:
                    m = ORBIT_RE.search(line)
                    if m:
                        measured.add(m.group(1))
                    else:
                        try:
                            r = json.loads(line)
                        except json.JSONDecodeError:
                            continue
                        i = r.get("orbit") or str(r.get("id", "")).split("|")[0]
                        if i:
                            measured.add(i)
    twist_any, twist_ok = set(), set()
    scanned_t = []
    for g in TWIST_GLOBS:
        for p in sorted(L.ROOT.glob(g)):
            scanned_t.append(str(p.relative_to(L.ROOT)))
            for r in L.read_jsonl(p):
                tw = r.get("twist")
                if isinstance(tw, dict):
                    twist_any.add(r["id"])
                    if tw.get("status") == "ok":
                        twist_ok.add(r["id"])
    out = {"status": "development-phase design work; no stability field of a still-sealed subset was read",
           "tstar_definition": "T |E|^(3/2) / mbar^(5/2), mbar = (m1+m2+m3)/3, from the starting state",
           "neighbour_files_scanned": scanned_n, "twist_files_scanned": scanned_t, "subsets": {}}
    lines = ["| candidate | subset | tier | records | dim | masses | T* q05 / q50 / q95 (min to max) | open flags of the source: linearly stable / linearly unstable / none given | orbits with stored neighbour runs | records with a stored twist (status ok) |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    role = {("liliao_large", "nonhier135445"): "A", ("liliao_planar", "unequal1349"): "B", ("hristov", "free24582"): "C",
            ("liliao_large", "roadmap_case1"): "D"}
    for (src, sub), tier in catalog.TIERS.items():
        if sub == "*":
            recs = catalog.load(src)
            sub_name = "all"
        else:
            recs = catalog.load(src, sub)
            sub_name = sub
        if tier == "lockbox" and not all(r.get("sealed") for r in recs):
            raise SystemExit(f"{src}/{sub}: lock-box records arrived unsealed")
        dims = collections.Counter(int(r["dim"]) for r in recs)
        ts, es = [], []
        for r in recs:
            try:
                t, e = tstar_of(r)
            except Exception:  # noqa: BLE001
                t, e = float("nan"), float("nan")
            ts.append(t); es.append(e)
        ts = np.array(ts)
        m = np.array([r["masses"] for r in recs], dtype=float)
        mass_sets = collections.Counter(tuple(float(x) for x in row) for row in m)
        row = {"candidate": role.get((src, sub), "E" if (tier != "lockbox" and dims.get(2)) else "-"),
               "tier": tier, "n_records": len(recs), "dim": dict(dims),
               "tstar_quantiles": L.quantiles(ts), "period_quantiles": L.quantiles([r["period"] for r in recs]),
               "n_distinct_mass_triples": len(mass_sets),
               "mass_quantiles": {f"m{i + 1}": L.quantiles(m[:, i], (0, .25, .5, .75, 1)) for i in range(3)},
               "mass_ratio_min_over_max_quantiles": L.quantiles(m.min(1) / m.max(1), (0, .25, .5, .75, 1)),
               "relative_rotation_nonzero": int(sum(bool(r.get("relative_rotation")) for r in recs)),
               "zero_starting_velocity": int(sum(float(np.abs(np.asarray(r["v0"], dtype=float)).max()) == 0.0 for r in recs))}
        if len(mass_sets) <= 12:
            row["records_by_mass_triple"] = {str(k): v for k, v in sorted(mass_sets.items())}
            row["tstar_quantiles_by_mass_triple"] = {
                str(k): L.quantiles(ts[[tuple(float(x) for x in rr) == k for rr in m]]) for k in sorted(mass_sets)}
        ids = [r["id"] for r in recs]
        if tier == "lockbox":
            row["open_flags"] = "sealed: not read"
            flags_txt = "sealed"
            given = collections.Counter()
            for r in recs:
                g = r.get("given") or {}
                for key in ("class", "self_dual"):
                    if key in g:
                        given[f"{key}={g[key]}"] += 1
            row["names_and_symmetry_counts"] = dict(given)
            if any("tstar_key" in (r.get("derived") or {}) for r in recs):
                row["distinct_tstar_keys"] = len({(r.get("derived") or {}).get("tstar_key") for r in recs})
        else:
            fl = collections.Counter()
            for r in recs:
                g = r.get("given") or {}
                v = g.get("linearly_stable", g.get("linearly_stable_expected"))
                fl["none" if v is None else ("stable" if v else "unstable")] += 1
            row["open_flags"] = dict(fl)
            flags_txt = f"{fl.get('stable', 0)} / {fl.get('unstable', 0)} / {fl.get('none', 0)}"
        if sub == "nonhier135445":
            row["open_flags"] = "opened in opening 1: 13,315 linearly stable, 121,213 linearly unstable, 917 undecided at rung 0 (results/080_lockbox/liliao_large__nonhier135445/labels_summary.json)"
            flags_txt = "opened: 13,315 / 121,213 / 917 undecided"
        idset = set(ids)
        row["orbits_with_stored_neighbour_runs"] = len(idset & measured)
        row["records_with_stored_twist"] = len(idset & twist_any)
        row["records_with_stored_twist_status_ok"] = len(idset & twist_ok)
        out["subsets"][f"{src}/{sub_name}"] = row
        q = row["tstar_quantiles"]
        if len(mass_sets) == 1:
            mtxt = "all " + str(next(iter(mass_sets)))
        elif len(mass_sets) <= 12:
            mtxt = "; ".join(f"{k}: {v}" for k, v in sorted(mass_sets.items()))
        else:
            mq = row["mass_quantiles"]
            mtxt = (f"m1 {mq['m1']['q00']:g} to {mq['m1']['q100']:g} (median {mq['m1']['q50']:g}), "
                    f"m2 {mq['m2']['q00']:g} to {mq['m2']['q100']:g} (median {mq['m2']['q50']:g}), m3 {mq['m3']['q50']:g}")
        lines.append(f"| {row['candidate']} | `{src}/{sub_name}` | {tier} | {len(recs):,} | {'/'.join(str(d) for d in dims)} | {mtxt} | "
                     f"{L.g3(q['q05'])} / {L.g3(q['q50'])} / {L.g3(q['q95'])} ({L.g3(q['q00'])} to {L.g3(q['q100'])}) | {flags_txt} | "
                     f"{row['orbits_with_stored_neighbour_runs']} | {row['records_with_stored_twist']} ({row['records_with_stored_twist_status_ok']}) |")
    out["seconds"] = time.time() - t0
    L.write_json(L.OUT / "profiles.json", out)
    (L.OUT / "profiles.md").write_text(
        "Development-phase design work (experiment 102). Written by experiments/102_round3_sets/s02_profiles.py. "
        "T* = T |E|^(3/2) / mbar^(5/2). Flags of still-sealed subsets were not read.\n\n" + "\n".join(lines) + "\n")
    print("\n".join(lines))
    for k in ("liliao_planar/unequal1349", "hristov/free24582"):
        r = out["subsets"][k]
        print(k, json.dumps({a: r[a] for a in ("tstar_quantiles", "period_quantiles", "names_and_symmetry_counts",
                                               "zero_starting_velocity", "relative_rotation_nonzero") if a in r}))
        if "tstar_quantiles_by_mass_triple" in r:
            for a, b in r["tstar_quantiles_by_mass_triple"].items():
                print("   ", a, r["records_by_mass_triple"][a], {x: round(y, 1) for x, y in b.items()})
        print("   distinct tstar keys", r.get("distinct_tstar_keys"))
    print("seconds", round(time.time() - t0, 1))


if __name__ == "__main__":
    main()

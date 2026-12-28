"""Experiment 130, scout "horizon", step 1: what the stored records of round 3 already say about
the horizon. No integration. Reads results/110_round3_test/test_run/<set>/ READ-ONLY.

DEVELOPMENT PHASE of round 4. Exploratory. All orbits read here are development data since
LOGBOOK.md entry 23.

For every one of the 657 measured orbits of round 3: label v2 at 1,000 and at 2,000 periods on
every stored neighbour record (field "horizons"; the linear excursion is stored per horizon),
the share per rung, rho_50 at both horizons. For the 44 orbits with a second measurement (32
short-horizon orbits of set D on all 8 rungs, 12 in-scope orbits of set U on the rungs around
their fall): rho_50 at 1,000, 2,000, 4,000 and 8,000 periods on the rungs of the second
measurement (1,000 and 2,000 from the main records of the same neighbours).

Also: how many neighbours change label between two horizons and in which direction, by set, by
group and by the place of the rung relative to rho_50 at 2,000 periods; and the time at which
neighbours that end early (escape, close approach, step limit) end, per octave of time.

Run from anywhere (about 1 minute, one process):
    .env/bin/python -B experiments/130_round4_design/horizon/hz01_in_hand.py
Writes results/130_round4_design/horizon/inhand_orbits.csv, inhand_summary.json, inhand_tables.md.
Orbits are named by set and row number of orbit_table.csv; no orbit id is written.
"""
from __future__ import annotations

import collections
import csv
import math

import hz_lib as H
from hz_lib import np

ZONES = (("at most 0.5 x rho_50", 0.0, 0.5), ("0.5 to 1 x rho_50", 0.5, 1.0), ("1 to 2 x rho_50", 1.0, 2.0),
         ("above 2 x rho_50", 2.0, math.inf))
OCTAVES = [(2 ** i, 2 ** (i + 1)) for i in range(0, 13)]       # [1,2) ... [4096,8192) periods


def zone_of(rho, r50):
    q = rho / r50 / (1.0 + 1e-9)           # a rung that sits on rho_50 belongs to the zone below it
    for name, lo, hi in ZONES:
        if lo < q <= hi or (lo == 0.0 and q <= hi):
            return name
    return ZONES[-1][0]


def flips(recs_a, recs_b, ha, hb, mu):
    """Per neighbour (rho_index, k): label at horizon ha in recs_a and at hb in recs_b.
    Returns list of (rho_index, k, label_a, label_b)."""
    kb = {(int(r["rho_index"]), int(r["k"])): r for r in recs_b}
    out = []
    for r in recs_a:
        key = (int(r["rho_index"]), int(r["k"]))
        if key in kb:
            out.append((key[0], key[1], H.label_of(r, ha, mu), H.label_of(kb[key], hb, mu)))
    return out


def main():
    print(H.BANNER, flush=True)
    orbit_rows = []
    flip_counts = collections.defaultdict(collections.Counter)      # (set, group, zone) -> counter
    flip_to = collections.defaultdict(collections.Counter)          # (set, group) -> label at 2000 of lost neighbours
    end_times = collections.defaultdict(collections.Counter)        # (set, zone) -> octave -> n   (in-scope, main)
    n_zone = collections.Counter()                                  # (set, zone) -> sampled neighbours (in-scope, main)
    long_flip = collections.defaultdict(collections.Counter)        # (set, pair of horizons, zone) -> counter
    long_end = collections.defaultdict(collections.Counter)
    long_n = collections.Counter()
    n_records = 0
    n_check = collections.Counter()
    for s in H.SETS:
        rows, lad = H.table_rows(s), H.ladder_of(s)
        main_by, long_by = H.neighbours_by_orbit(s, "main"), H.neighbours_by_orbit(s, "long")
        idx = list(range(len(lad)))
        for r in rows:
            mu, recs = float(r["mu"]), main_by[r["orbit_id"]]
            n_records += len(recs)
            o = {"orbit": r["label"], "set": s, "row": r["row"], "group": r["group"], "in_scope": int(r["in_scope"]),
                 "turns_min_2000": r.get("turns_min"), "n_main_records": len(recs)}
            for hz in (1000, 2000):
                sh = H.shares_at(recs, hz, mu, idx)
                o[f"rho50_{hz}"], o[f"code_{hz}"] = H.rho50(lad, idx, sh)
            for hz, col in ((2000, "final"), (1000, "half")):      # the frozen table of round 3 holds both radii
                n_check["compared"] += 1
                n_check["differ"] += (abs(o[f"rho50_{hz}"] - float(r[f"rho50_v2_{col}"])) > 1e-12 * o[f"rho50_{hz}"]
                                      or o[f"code_{hz}"] != int(r[f"rho50_code_v2_{col}"]))
            ok = o["code_1000"] == 0 and o["code_2000"] == 0
            o["dlog_1000_2000"] = H.dlog(o["rho50_1000"], o["rho50_2000"]) if ok else None
            # neighbour flips 1,000 -> 2,000, by zone relative to rho_50 at 2,000
            r50 = o["rho50_2000"]
            for j, k, la, lb in flips(recs, recs, 1000, 2000, mu):
                z = zone_of(lad[j], r50) if o["code_2000"] == 0 else "radius outside the ladder"
                a, b = la == "regular_near", lb == "regular_near"
                key = (s, r["group"], z)
                flip_counts[key]["n"] += 1
                flip_counts[key]["regular_at_first"] += a
                flip_counts[key]["regular_to_not"] += a and not b
                flip_counts[key]["not_to_regular"] += (not a) and b
                if a and not b:
                    flip_to[(s, r["group"])][lb] += 1
                if (not a) and b:
                    flip_to[(s, r["group"])]["from " + la] += 1
            if r["group"] == "in_scope" and o["code_2000"] == 0:
                for x in recs:
                    z = zone_of(float(x["rho"]), r50)
                    n_zone[(s, z)] += 1
                    if x["status"] in ("escape", "close", "steplimit"):
                        t = float(x["t_end"])
                        for lo, hi in OCTAVES:
                            if lo <= t < hi:
                                end_times[(s, z)][lo] += 1
                        if t < 1:
                            end_times[(s, z)][0] += 1
            # second measurement
            lrecs = long_by.get(r["orbit_id"], [])
            if lrecs:
                lidx = sorted({int(x["rho_index"]) for x in lrecs})
                keep = set(lidx)
                mrecs = [x for x in recs if int(x["rho_index"]) in keep]
                o["n_long_records"], o["long_rungs"] = len(lrecs), " ".join(str(j) for j in lidx)
                series = {}
                for hz, src in ((1000, mrecs), (2000, mrecs), (4000, lrecs), (8000, lrecs)):
                    sh = H.shares_at(src, hz, mu, lidx)
                    series[hz] = H.rho50(lad, lidx, sh)
                    o[f"L_rho50_{hz}"], o[f"L_code_{hz}"] = series[hz]
                for ha, hb in ((1000, 2000), (2000, 4000), (4000, 8000), (2000, 8000)):
                    ok = series[ha][1] == 0 and series[hb][1] == 0
                    o[f"L_dlog_{ha}_{hb}"] = H.dlog(series[ha][0], series[hb][0]) if ok else None
                r50 = series[2000][0]
                src = {1000: mrecs, 2000: mrecs, 4000: lrecs, 8000: lrecs}
                for ha, hb in ((1000, 2000), (2000, 4000), (4000, 8000)):
                    for j, k, la, lb in flips(src[ha], src[hb], ha, hb, mu):
                        z = zone_of(lad[j], r50) if series[2000][1] == 0 else "radius outside the ladder"
                        a, b = la == "regular_near", lb == "regular_near"
                        for key in ((s, f"{ha}->{hb}", z), (s, f"{ha}->{hb}", "all zones")):
                            long_flip[key]["n"] += 1
                            long_flip[key]["regular_at_first"] += a
                            long_flip[key]["regular_to_not"] += a and not b
                            long_flip[key]["not_to_regular"] += (not a) and b
                # the 2,000-period label of the long record against the main record (set U stores it)
                if any("2000" in x["horizons"] for x in lrecs):
                    same = sum(la == lb for _, _, la, lb in flips(mrecs, lrecs, 2000, 2000, mu))
                    o["labels_2000_long_equal_main"] = f"{same} of {len(lrecs)}"
                for x in lrecs:
                    z = zone_of(float(x["rho"]), r50) if series[2000][1] == 0 else "radius outside the ladder"
                    long_n[(s, z)] += 1
                    if x["status"] in ("escape", "close", "steplimit"):
                        t = float(x["t_end"])
                        for lo, hi in OCTAVES:
                            if lo <= t < hi:
                                long_end[(s, z)][lo] += 1
                o["energy_err_max_long"] = max(float(x.get("energy_err", 0.0)) for x in lrecs)
            orbit_rows.append(o)

    # ------------------------------------------------------------------ tables
    cols = []
    for o in orbit_rows:
        for k in o:
            if k not in cols:
                cols.append(k)
    with open(H.OUT / "inhand_orbits.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for o in orbit_rows:
            w.writerow({k: ("" if o.get(k) is None else o.get(k)) for k in cols})

    summ = {"status": H.BANNER, "n_orbits": len(orbit_rows), "n_main_records": n_records,
            "radii_at_1000_and_2000_against_the_frozen_orbit_tables": dict(n_check), "by_set_group_1000_2000": {},
            "flips_1000_2000": {}, "second_measurement": {}, "end_times_main_in_scope": {}, "end_times_long": {}}
    md = ["# What the stored records of round 3 say about the horizon (hz01_in_hand.py)", "",
          H.BANNER, "",
          "Orbits are named by set and row of `orbit_table.csv`. dlog = log10(rho_50 at the later horizon / rho_50 at the earlier one); "
          "negative: the radius is smaller at the later horizon. 0.01 in dlog is a factor 1.023. Only orbits with both radii inside the ladder (code 0) enter a dlog.", "",
          f"Check: the radii at 1,000 and 2,000 periods computed here from the raw records were compared with the columns rho50_v2_half and rho50_v2_final of the frozen orbit tables: "
          f"{n_check['compared']} values, {n_check['differ']} differ (relative tolerance 1e-12, and the censoring code).", "",
          "## 1. Radius at 1,000 against 2,000 periods, all 657 measured orbits", "",
          "| Set | Group | Orbits | Both radii inside the ladder | Smaller at 2,000 | Equal | Larger at 2,000 | Median dlog | Mean dlog | 16 % | 84 % | Most negative | Most positive |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    groups = collections.defaultdict(list)
    for o in orbit_rows:
        groups[(o["set"], o["group"])].append(o)
        groups[("all sets", o["group"])].append(o)
    set_order = {s: i for i, s in enumerate(list(H.SETS) + ["all sets"])}
    group_order = {"in_scope": 0, "short_horizon": 1, "linearly_unstable": 2}
    for (s, g), os_ in sorted(groups.items(), key=lambda kv: (group_order[kv[0][1]], set_order[kv[0][0]])):
        d = H.describe([o["dlog_1000_2000"] for o in os_])
        codes = collections.Counter((o["code_1000"], o["code_2000"]) for o in os_)
        d["n_orbits"], d["codes_1000_2000"] = len(os_), {str(k): v for k, v in codes.items()}
        summ["by_set_group_1000_2000"][f"{s}|{g}"] = d
        if d["n"]:
            md.append(f"| {s} | {g} | {len(os_)} | {d['n']} | {d['n_negative']} | {d['n_zero']} | {d['n_positive']} | {d['median']:+.4f} | "
                      f"{d['mean']:+.4f} | {d['p16']:+.4f} | {d['p84']:+.4f} | {d['min']:+.4f} | {d['max']:+.4f} |")
        else:
            md.append(f"| {s} | {g} | {len(os_)} | 0 | - | - | - | - | - | - | - | - | - |")
    md += ["", "Linearly unstable orbits have a radius below the ladder at both horizons in nearly every case (code -1), so no dlog exists for them.", ""]

    md += ["## 2. Neighbours that change label between 1,000 and 2,000 periods (all 273,600 main records)", "",
           "A rung is placed by its distance divided by the orbit's rho_50 at 2,000 periods. \"Lost\": regular at 1,000 and not regular at 2,000. "
           "\"Gained\": the reverse.", "",
           "| Set | Group | Place of the rung | Neighbours | Regular at 1,000 | Lost by 2,000 | Gained by 2,000 | Lost / regular at 1,000 |",
           "|---|---|---|---|---|---|---|---|"]
    tot = collections.defaultdict(collections.Counter)
    for (s, g, z), c in sorted(flip_counts.items()):
        summ["flips_1000_2000"][f"{s}|{g}|{z}"] = dict(c)
        tot[("all sets", g, z)].update(c)
        tot[(s, g, "all places")].update(c)
        tot[("all sets", g, "all places")].update(c)
    zone_order = {z[0]: i for i, z in enumerate(ZONES)}
    zone_order.update({"radius outside the ladder": 8, "all places": 9})
    both = dict(flip_counts)
    both.update(tot)
    for (s, g, z), c in sorted(both.items(), key=lambda kv: (group_order[kv[0][1]], set_order[kv[0][0]], zone_order[kv[0][2]])):
        if g != "in_scope" and z != "all places":
            continue
        rate = c["regular_to_not"] / c["regular_at_first"] if c["regular_at_first"] else float("nan")
        md.append(f"| {s} | {g} | {z} | {c['n']} | {c['regular_at_first']} | {c['regular_to_not']} | {c['not_to_regular']} | {rate:.4f} |")
        summ["flips_1000_2000"][f"{s}|{g}|{z}"] = dict(c)
    md += ["", "What the lost neighbours are at 2,000 periods, and what the gained ones were at 1,000 (label v2 names: regular_not_near = orderly by MEGNO but farther "
           "than 3 times its linear excursion; chaotic = MEGNO above 3; close = close approach; escape):", ""]
    for (s, g), c in sorted(flip_to.items()):
        md.append(f"- {s}, {g}: " + ", ".join(f"{k} {v}" for k, v in sorted(c.items())))
        summ.setdefault("flip_kinds_1000_2000", {})[f"{s}|{g}"] = dict(c)

    md += ["", "## 3. The 44 orbits with a second measurement: 1,000, 2,000, 4,000 and 8,000 periods on the same neighbours", "",
           "Set D: the 32 short-horizon orbits (linearly stable, out of scope only because the slower rhythm makes fewer than 20 turns in 2,000 periods), all 8 rungs. "
           "Set U: the earliest 12 in-scope orbits, rungs around the fall. rho_50 at 1,000 and 2,000 is read from the main records on the rungs of the second measurement.", "",
           "| Set | Step | Orbits with both radii inside | Smaller | Equal | Larger | Median dlog | Mean dlog | Most negative | Most positive |",
           "|---|---|---|---|---|---|---|---|---|---|"]
    longs = [o for o in orbit_rows if o.get("n_long_records")]
    for s in ("D", "U"):
        for ha, hb in ((1000, 2000), (2000, 4000), (4000, 8000), (2000, 8000)):
            d = H.describe([o[f"L_dlog_{ha}_{hb}"] for o in longs if o["set"] == s])
            summ["second_measurement"][f"{s}|{ha}->{hb}"] = d
            md.append(f"| {s} | {ha:,} to {hb:,} | {d['n']} | {d['n_negative']} | {d['n_zero']} | {d['n_positive']} | {d['median']:+.4f} | {d['mean']:+.4f} | {d['min']:+.4f} | {d['max']:+.4f} |")
    md += ["", "Neighbours of these 44 orbits that change label, per doubling of the horizon (all rungs of the second measurement, and the rungs at most 0.5 x rho_50):", "",
           "| Set | Step | Place of the rung | Neighbours | Regular at the first horizon | Lost | Gained | Lost / regular |",
           "|---|---|---|---|---|---|---|---|"]
    for (s, step, z), c in sorted(long_flip.items()):
        summ["second_measurement"][f"flips|{s}|{step}|{z}"] = dict(c)
        rate = c["regular_to_not"] / c["regular_at_first"] if c["regular_at_first"] else float("nan")
        md.append(f"| {s} | {step} | {z} | {c['n']} | {c['regular_at_first']} | {c['regular_to_not']} | {c['not_to_regular']} | {rate:.4f} |")
    same = [o["labels_2000_long_equal_main"] for o in longs if o.get("labels_2000_long_equal_main")]
    tot_same = sum(int(x.split(" of ")[0]) for x in same)
    tot_all = sum(int(x.split(" of ")[1]) for x in same)
    summ["second_measurement"]["labels_at_2000_of_the_8000_period_runs_equal_to_the_2000_period_runs_set_U"] = [tot_same, tot_all]
    summ["second_measurement"]["largest_energy_error_long_records"] = max(o["energy_err_max_long"] for o in longs)
    md += ["", f"Set U stores the label at 2,000 periods in the 8,000-period record too: it equals the label of the 2,000-period run for {tot_same} of {tot_all} neighbours.",
           f"Largest relative energy error over all {sum(o['n_long_records'] for o in longs):,} records of the two second measurements: {summ['second_measurement']['largest_energy_error_long_records']:.3g} "
           "(a neighbour above 1e-9 is never regular).", ""]

    md += ["## 4. When do neighbours that end early end? (in-scope orbits, main records, 2,000 periods)", "",
           "A neighbour ends early by escape, close approach or step limit; the record stores the time. Counts per octave of time (in periods of the orbit), "
           "by the place of the rung. A flat row means: as many neighbours end between 1,000 and 2,000 periods as between 500 and 1,000, "
           "so the loss per doubling of the horizon is not shrinking over the time measured.", "",
           "| Set | Place of the rung | Neighbours | ended before 64 | 64-128 | 128-256 | 256-512 | 512-1,024 | 1,024-2,000 | reached 2,000 |",
           "|---|---|---|---|---|---|---|---|---|---|"]
    allz = collections.defaultdict(collections.Counter)
    alln = collections.Counter()
    for (s, z), c in end_times.items():
        allz[("all sets", z)].update(c)
    for (s, z), n in n_zone.items():
        alln[("all sets", z)] += n
    for src_c, src_n in ((end_times, n_zone), (allz, alln)):
        for (s, z) in sorted(src_n):
            c, n = src_c.get((s, z), collections.Counter()), src_n[(s, z)]
            early = sum(v for k, v in c.items() if k < 64)
            ended = sum(c.values())
            row = [early] + [c.get(lo, 0) for lo in (64, 128, 256, 512, 1024)]
            summ["end_times_main_in_scope"][f"{s}|{z}"] = {"n": n, "ended_before_64": early, **{f"{lo}-{2 * lo}": c.get(lo, 0) for lo in (64, 128, 256, 512, 1024)},
                                                          "reached_2000": n - ended}
            md.append(f"| {s} | {z} | {n} | " + " | ".join(str(x) for x in row) + f" | {n - ended} |")
    md += ["", "The same for the two second measurements (8,000 periods; all rungs run):", "",
           "| Set | Place of the rung | Neighbours | ended before 512 | 512-1,024 | 1,024-2,048 | 2,048-4,096 | 4,096-8,000 | reached 8,000 |", "|---|---|---|---|---|---|---|---|---|"]
    for (s, z) in sorted(long_n):
        c, n = long_end.get((s, z), collections.Counter()), long_n[(s, z)]
        early = sum(v for k, v in c.items() if k < 512)
        ended = sum(c.values())
        summ["end_times_long"][f"{s}|{z}"] = {"n": n, "ended_before_512": early, **{f"{lo}-{2 * lo}": c.get(lo, 0) for lo in (512, 1024, 2048, 4096)}, "reached_8000": n - ended}
        md.append(f"| {s} | {z} | {n} | {early} | " + " | ".join(str(c.get(lo, 0)) for lo in (512, 1024, 2048, 4096)) + f" | {n - ended} |")
    md.append("")
    H.write_json(H.OUT / "inhand_summary.json", summ)
    (H.OUT / "inhand_tables.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()

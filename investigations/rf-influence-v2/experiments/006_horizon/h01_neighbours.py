"""h01: one row per neighbour followed beyond 2,000 periods, with its label word at every
horizon stored, read from the raw neighbour records of campaign 1 (read-only).

DEVELOPMENT DATA ONLY; no integration. Sources (all under V1, none sealed):
  R4    results/137_round4_test/test_run/<N2|N3>/neighbours_long.jsonl  (2k..32k), and the main
        records neighbours.jsonl of the same neighbours for the label at 1,000 periods
  E130  results/130_round4_design/horizon/long_neighbours.jsonl          (1k..32k)
  REH   results/137_round4_test/rehearsal_dev/<N2dev|N3dev>/neighbours_long.jsonl (2k..32k),
        main records for 1,000
  R3    results/110_round3_test/test_run/<D|U>/neighbours_long.jsonl     (4k, 8k; some store 2k),
        main records for 1,000 and 2,000

The label is campaign 1's label_v2.label (imported, not copied). Checks made here:
  - R4: the regular flag of every neighbour and horizon equals horizon_neighbours.csv;
  - every source: counts of regular neighbours per orbit, distance and horizon equal
    V2/data/dev_table/dev_share_curves.csv (measurement long / long_rehearsal).

Writes results/006_horizon/neighbours_long.csv and h01_checks.json.
"""
from __future__ import annotations

import collections
import csv
import json

import hlib as H

LV2 = H.import_label_v2()
HZ = H.HORIZONS
T137 = H.V1 / "results" / "137_round4_test"
T110 = H.V1 / "results" / "110_round3_test" / "test_run"
E130 = H.V1 / "results" / "130_round4_design" / "horizon"


def key_of(r):
    return (r["orbit"], int(r["rho_index"]), int(r["k"]))


def lab(rec, h):
    if str(h) not in (rec.get("horizons") or {}):
        return ""
    return LV2.label(rec, h)


def row_from(run, set_name, orbit_id, long_rec, main_rec):
    """One output row. long_rec: the record of the long run; main_rec: the main record of the same
    neighbour (or None). A horizon is read from the long record when it stores it, otherwise from
    the main record."""
    out = {"run": run, "set": set_name, "orbit_id": orbit_id, "uid": f"{set_name}|{orbit_id}",
           "rho_index": int(long_rec["rho_index"]), "rho": float(long_rec["rho"]), "k": int(long_rec["k"]),
           "status_long": long_rec["status"], "t_end_long": float(long_rec["t_end"]),
           "energy_err_long": long_rec.get("energy_err"),
           "cpu_integrate": long_rec.get("cpu_integrate"), "cpu_indicators": long_rec.get("cpu_indicators"),
           "cpu_linear": long_rec.get("cpu_linear"), "cpu_total": long_rec.get("cpu_total"),
           "steps": long_rec.get("steps")}
    for h in HZ:
        src, rec = "", None
        if str(h) in (long_rec.get("horizons") or {}):
            src, rec = "long", long_rec
        elif main_rec is not None and str(h) in (main_rec.get("horizons") or {}):
            src, rec = "main", main_rec
        out[f"src_{h}"] = src
        if rec is None:
            for c in ("label", "megno", "lnd", "exc", "lin", "span", "energy"):
                out[f"{c}_{h}"] = ""
            continue
        hh = rec["horizons"][str(h)]
        out[f"label_{h}"] = LV2.label(rec, h)
        out[f"megno_{h}"] = hh.get("megno", "")
        out[f"lnd_{h}"] = hh.get("lnd", "")
        out[f"exc_{h}"] = hh.get("excursion", "")
        out[f"energy_{h}"] = hh.get("energy_err", "")
        lin = (rec.get("linear") or {}).get(str(h)) or {}
        out[f"lin_{h}"] = lin.get("excursion", "")
        out[f"span_{h}"] = lin.get("span", "")
    if main_rec is not None:
        out["main_label_2000"] = lab(main_rec, 2000)
    else:
        out["main_label_2000"] = ""
    return out


def main_records(path, wanted):
    """{key: record} of the main records whose key is wanted."""
    got = {}
    for r in H.read_jsonl(path):
        k = key_of(r)
        if k in wanted:
            got[k] = r
    return got


def main():
    H.OUT.mkdir(parents=True, exist_ok=True)
    rows, checks = [], {"banner": H.BANNER}

    # ---- round 4 test, horizon part, and the rehearsal on development orbits
    for run, base, pairs in (
            ("R4", T137 / "test_run", (("N2", "N2"), ("N3", "N3"))),
            ("REH", T137 / "rehearsal_dev", (("N2dev", "H"), ("N3dev", "U")))):
        for folder, set_name in pairs:
            longs = list(H.read_jsonl(base / folder / "neighbours_long.jsonl"))
            wanted = {key_of(r) for r in longs}
            mains = main_records(base / folder / "neighbours.jsonl", wanted)
            for r in longs:
                rows.append(row_from(run, set_name, r["orbit"], r, mains.get(key_of(r))))
            checks[f"{run}_{folder}_long_records"] = len(longs)
            checks[f"{run}_{folder}_main_records_matched"] = len(mains)
            # check against horizon_neighbours.csv
            with open(base / folder / "horizon_neighbours.csv") as f:
                hn = {(d["orbit_id"], int(d["rho_index"]), int(d["k"])): d for d in csv.DictReader(f)}
            differ = compared = 0
            for r in longs:
                d = hn[key_of(r)]
                for h in (2000, 4000, 8000, 16000, 32000):
                    compared += 1
                    differ += int(int(d[f"regular_{h}"]) != int(LV2.label(r, h) == "regular_near"))
            checks[f"{run}_{folder}_regular_flags_compared_with_horizon_neighbours_csv"] = compared
            checks[f"{run}_{folder}_regular_flags_that_differ"] = differ

    # ---- experiment 130 (16 development orbits of the round-3 sets)
    ids = {}
    for s in ("A", "D", "C2", "L", "H", "U"):
        with open(T110 / s / "orbit_table.csv") as f:
            for i, d in enumerate(csv.DictReader(f), 1):
                ids[f"{s}#{i:03d}"] = (s, d["orbit_id"])
    plan = json.loads((E130 / "long_plan.json").read_text())
    planned = {o["orbit"]: set(int(x) for x in o["rungs"]) for o in plan["orbits"]}
    n130 = n130_out = 0
    for r in H.read_jsonl(E130 / "long_neighbours.jsonl"):
        if r["orbit"] not in planned or int(r["rho_index"]) not in planned[r["orbit"]]:
            n130_out += 1      # the six cost-check records outside the plan
            continue
        s, oid = ids[r["orbit"]]
        row = row_from("E130", s, oid, r, None)
        row["name_130"] = r["orbit"]
        rows.append(row)
        n130 += 1
    checks["E130_records_of_the_plan"] = n130
    checks["E130_records_outside_the_plan_dropped"] = n130_out

    # ---- round 3 second measurement (to 8,000 periods)
    for s in ("D", "U"):
        longs = list(H.read_jsonl(T110 / s / "neighbours_long.jsonl"))
        wanted = {key_of(r) for r in longs}
        mains = main_records(T110 / s / "neighbours.jsonl", wanted)
        for r in longs:
            rows.append(row_from("R3", s, r["orbit"], r, mains.get(key_of(r))))
        checks[f"R3_{s}_long_records"] = len(longs)
        checks[f"R3_{s}_main_records_matched"] = len(mains)

    # ---- label at 2,000 periods of the long run against the main run, where both exist
    both = diff = 0
    for r in rows:
        if r["src_2000"] == "long" and r["main_label_2000"]:
            both += 1
            diff += int((r["label_2000"] == "regular_near") != (r["main_label_2000"] == "regular_near"))
    checks["neighbours_with_2000_label_in_long_and_main_run"] = both
    checks["of_these_regular_flag_differs"] = diff

    # ---- counts against the development table of campaign 2
    cnt = collections.Counter()
    for r in rows:
        for h in HZ:
            if r[f"label_{h}"] != "":
                cnt[(r["run"], r["uid"], round(r["rho"], 12), h, "n")] += 1
                cnt[(r["run"], r["uid"], round(r["rho"], 12), h, "reg")] += int(r[f"label_{h}"] == "regular_near")
    run_of = {"long": ("R4", "E130", "R3"), "long_rehearsal": ("REH",)}
    cmp_n = cmp_bad = cmp_missing = 0
    bad_examples = []
    with open(H.DEV / "dev_share_curves.csv") as f:
        for d in csv.DictReader(f):
            if d["measurement"] not in run_of:
                continue
            found = False
            for run in run_of[d["measurement"]]:
                k = (run, d["uid"], round(float(d["rho"]), 12), int(d["horizon"]))
                if k + ("n",) in cnt:
                    found = True
                    cmp_n += 1
                    if cnt[k + ("n",)] != int(d["n"]) or cnt[k + ("reg",)] != int(d["n_regular"]):
                        cmp_bad += 1
                        if len(bad_examples) < 10:
                            bad_examples.append([run, d["uid"], d["rho"], d["horizon"], d["n"], d["n_regular"],
                                                 cnt[k + ("n",)], cnt[k + ("reg",)]])
            if not found:
                cmp_missing += 1
    checks["dev_share_curves_rows_compared"] = cmp_n
    checks["dev_share_curves_rows_that_differ"] = cmp_bad
    checks["dev_share_curves_long_rows_with_no_raw_record_read_here"] = cmp_missing
    checks["differ_examples"] = bad_examples

    cols = ["run", "set", "uid", "orbit_id", "name_130", "rho_index", "rho", "k", "status_long", "t_end_long",
            "energy_err_long", "steps", "cpu_integrate", "cpu_indicators", "cpu_linear", "cpu_total", "main_label_2000"]
    for h in HZ:
        cols += [f"src_{h}", f"label_{h}", f"megno_{h}", f"lnd_{h}", f"exc_{h}", f"lin_{h}", f"span_{h}", f"energy_{h}"]
    rows.sort(key=lambda r: (r["run"], r["set"], r["orbit_id"], r["rho_index"], r["k"]))
    with open(H.OUT / "neighbours_long.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow({c: r.get(c, "") for c in cols})
    checks["rows_written"] = len(rows)
    checks["rows_per_run"] = dict(collections.Counter(r["run"] for r in rows))
    (H.OUT / "h01_checks.json").write_text(json.dumps(checks, indent=1) + "\n")
    print(json.dumps(checks, indent=1))


if __name__ == "__main__":
    main()

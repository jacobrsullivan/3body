"""DEVELOPMENT PHASE (26 December 2026). Support script of notes/16_prefreeze_repairs.md.

The rehearsal on record (results/110_round3_test/rehearsal_dev_v3/, DEVELOPMENT orbits only)
against what experiments/110_round3_test/README.md section 13 and notes/15 claim for it. Own
code; of the pipeline only label_v2.py is imported (to read a share). Nothing is written.
  1. every neighbour record equals the stored record of the same draw (experiments 080, 090,
     113, 116), field for field outside the timing fields, the id and the linear excursion;
  2. the run before it (rehearsal_dev_v3_run1/) gave the same bytes for predictions, selection,
     tables and second plan, and the same neighbour records outside the timing fields;
  3. the seal of each set, recomputed here from the three things it fixes, is the one in
     predictions.sha256, in tables_meta.json, in the report and in the log line of stage 2;
  4. P of predictions.csv against the stored table of experiment 118;
  5. the checksums of the code recorded by the rehearsal against the present files.
    .env/bin/python -B notes/16_support_repairs/rp04_rehearsal_on_record.py
"""
import collections
import hashlib
import json
import pathlib
import sys

sys.dont_write_bytecode = True
ROOT = pathlib.Path(__file__).resolve().parents[2]
REH, RUN1 = ROOT / "results/110_round3_test/rehearsal_dev_v3", ROOT / "results/110_round3_test/rehearsal_dev_v3_run1"
TIMING = ("cpu_integrate", "cpu_indicators", "cpu_linear", "cpu_total", "wall_seconds")
TWINS = {"dev_opened": [("results/080_lockbox/liliao_large__nonhier135445/neighbours.jsonl", "iso")],
         "dev_R4": [("results/090_replication/R4/neighbours.jsonl", "iso")], "dev_R3": [("results/090_replication/R3/neighbours.jsonl", "iso")],
         "dev_L": [("results/113_lagrange_dev/dev_neighbours.jsonl", "iso")], "dev_H": [("results/116_hier_dev/dev_neighbours.jsonl", "d116")],
         "dev_U": [("results/116_hier_dev/dev_neighbours.jsonl", "d116")]}
TWINS_LONG = {"dev_U": [("results/116_hier_dev/dev_horizon_neighbours.jsonl", "d116x8k")]}


def rows(p):
    return [json.loads(x) for x in p.read_text().splitlines() if x.strip()] if p.exists() else []


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def strip(r, more=()):
    return json.dumps({k: v for k, v in r.items() if k not in TIMING + tuple(more)}, sort_keys=True)


def stored(files, orbits):
    out = {}
    for f, tag in files:
        with open(ROOT / f) as fh:
            for line in fh:
                if '"orbit"' not in line:
                    continue
                r = json.loads(line)
                if r.get("orbit") in orbits and r["id"].split("|")[1] == tag:
                    out[(r["orbit"], int(r["rho_index"]), int(r["k"]))] = r
    return out


def my_seal(d):
    sel = [e["id"] for e in json.loads((d / "selection.json").read_text())["entries"] if e["selected"]]
    prep = {r["id"]: r for r in rows(d / "prep.jsonl") if r.get("status") == "ok"}
    h = hashlib.sha256()
    for i in sel:
        h.update((json.dumps({"id": i, "orb": {k: v for k, v in prep[i]["orb"].items() if k != "cpu_per_period"}}, sort_keys=True) + "\n").encode())
    three = [(sha(d / "predictions.csv"), "predictions.csv"), (sha(d / "selection.json"), "selection.json"), (h.hexdigest(), "prep_rows_of_selected_orbits")]
    return hashlib.sha256("".join(f"{s}  {n}\n" for s, n in three).encode()).hexdigest(), three


tot = collections.Counter()
for name in ("dev_opened", "dev_R4", "dev_R3", "dev_L", "dev_H", "dev_U"):
    d, e = REH / name, RUN1 / name
    mine = rows(d / "neighbours.jsonl")
    orbits = {r["orbit"] for r in mine}
    st = stored(TWINS[name], orbits)
    same = sum(strip(r, ("id", "linear")) == strip(st[(r["orbit"], int(r["rho_index"]), int(r["k"]))], ("id", "linear"))
               for r in mine if (r["orbit"], int(r["rho_index"]), int(r["k"])) in st)
    twin = sum((r["orbit"], int(r["rho_index"]), int(r["k"])) in st for r in mine)
    lin = lin_same = 0
    for r in mine:
        t = st.get((r["orbit"], int(r["rho_index"]), int(r["k"])))
        if t is not None and "linear" in t:
            for hz, v in (r.get("linear") or {}).items():
                lin += 1
                lin_same += t["linear"].get(hz) == v
    long = rows(d / "neighbours_long.jsonl")
    stl = stored(TWINS_LONG.get(name, []), {r["orbit"] for r in long})
    ltwin = sum((r["orbit"], int(r["rho_index"]), int(r["k"])) in stl for r in long)
    lsame = sum(strip(r, ("id", "linear")) == strip(stl[(r["orbit"], int(r["rho_index"]), int(r["k"]))], ("id", "linear"))
                for r in long if (r["orbit"], int(r["rho_index"]), int(r["k"])) in stl)
    # the run before
    bytes_same = {f: (sha(d / f) == sha(e / f)) for f in ("predictions.csv", "selection.json", "orbit_table.csv", "share_curves.csv", "second_plan.json")
                  if (d / f).exists() or (e / f).exists() if (d / f).exists() and (e / f).exists()}
    nb = {}
    for f in ("neighbours.jsonl", "neighbours_long.jsonl", "recheck_tol.jsonl"):
        a, b = {r["id"]: strip(r) for r in rows(d / f)}, {r["id"]: strip(r) for r in rows(e / f)}
        nb[f] = (len(a), len(b), sum(a[k] == b.get(k) for k in a))
    seal, three = my_seal(d)
    rec = [ln.split("  ") for ln in (d / "predictions.sha256").read_text().splitlines() if ln and not ln.startswith("#")]
    meta = json.loads((d / "tables_meta.json").read_text())["fixed_predictions"]["seal"]
    rep = json.loads(next((d / "analysis").glob("r3_analysis_*.json")).read_text())["inputs"]["seal"]
    logged = [s["info"]["seal_checked_before_the_runs"] for s in rows(d / "stages.jsonl") if s["stage"] in ("neighbours", "second", "recheck")
              and isinstance(s.get("info"), dict) and "seal_checked_before_the_runs" in s["info"]]          # a stage that was skipped logs no seal
    seal_run1 = my_seal(e)[0]
    starts, ends = [s["stage"] for s in rows(d / "stage_starts.jsonl")], [s["stage"] for s in rows(d / "stages.jsonl")]
    print(f"{name}: {len(mine)} main records, {twin} with a stored twin, {same} equal; linear excursions {lin_same} of {lin} equal; "
          f"long {len(long)}, with a stored twin {ltwin}, equal {lsame}")
    print(f"    against the run before: bytes equal {bytes_same}; records (here, there, equal outside timing) {nb}")
    print(f"    seal recomputed here = recorded lines: {[tuple(x) for x in rec] == [(s, n) for s, n in three]}; = tables_meta: {meta == seal}; = report: {rep == seal}; "
          f"= logged by the neighbour stages: {set(logged) == {seal}} ({len(logged)} lines); = seal of the run before under the present rule: {seal_run1 == seal}; "
          f"stage starts equal stage ends: {starts == ends} {starts}")
    tot.update(main=len(mine), twin=twin, same=same, lin=lin, lin_same=lin_same, long=len(long), ltwin=ltwin, lsame=lsame,
               recheck=nb["recheck_tol.jsonl"][0], all_records=sum(v[0] for v in nb.values()), all_equal_run1=sum(v[2] for v in nb.values()))
print("totals:", dict(tot))

# 4. P against experiment 118 (development table), for the linearly stable rehearsal orbits
import csv  # noqa: E402
r118 = {}
with open(ROOT / "results/118_cap_judge/orbit_radii.csv") as fh:
    for r in csv.DictReader(fh):
        r118[r["id"]] = r
worst, n = 0.0, 0
for name in ("dev_opened", "dev_R4", "dev_R3", "dev_L", "dev_H", "dev_U"):
    with open(REH / name / "predictions.csv") as fh:
        for r in csv.DictReader(fh):
            if r["orbit_id"] in r118 and r.get("linearly_stable") in ("1", "1.0") and r118[r["orbit_id"]].get("PE") not in (None, ""):
                a, b = float(r["P"]), float(r118[r["orbit_id"]]["PE"])
                worst, n = max(worst, abs(a - b) / abs(b)), n + 1
print(f"P of the rehearsal against PE of results/118_cap_judge/orbit_radii.csv: {n} orbits, largest relative difference {worst:.2e}")

# 5. the code that the rehearsal recorded against the present files
used = json.loads((REH / "dev_R4" / "config_used.json").read_text())["code_sha256"]
where = {"110": "experiments/110_round3_test", "rfi_r3": "src/rfi_r3", "rfi": "src/rfi", "080": "experiments/080_lockbox", "100": "experiments/100_label_repair"}
diff = [k for k, v in used.items() if sha(ROOT / where[k.split("/")[0]] / k.split("/", 1)[1]) != v]
print(f"code checksums recorded by the rehearsal: {len(used)} files, {len(diff)} differ from the present files {diff}")

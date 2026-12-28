#!/usr/bin/env python
"""Round 3, protocol 8.4 step 5 (c): are the inputs of this recomputation the sealed files?

Per set: the SHA-256 of predictions.csv and of selection.json against the lines of
predictions.sha256; the digest of the preparation rows of the selected orbits, recomputed with
the rule read in r3_lib.prep_digest (for each selected orbit in selection order the JSON text,
sorted keys, of {"id", "orb"} without the key cpu_per_period, plus a line feed); the seal as the
SHA-256 of the three lines.  The seal does not cover the field `twist` of a preparation row (the
stability angles, Krein signs, twist matrix and action unit that the predictions use), so for the
60 recomputed orbits those values are compared with the columns of predictions.csv, which the
seal does cover (the csv holds 15 significant digits).

Reads only; writes input_checks.json.
Run:  PYTHONDONTWRITEBYTECODE=1 .env/bin/python -B \
        experiments/119_round3_recompute/c_predicted_radii/input_checks.py
"""
import csv
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
TEST = ROOT / "results" / "110_round3_test" / "test_run"
OUT = ROOT / "results" / "110_round3_test" / "recompute" / "c_predicted_radii"
SETS = ["A", "D", "C2", "L", "H", "U"]


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    out_path = Path(sys.argv[1]) if len(sys.argv) > 1 else OUT / "input_checks.json"
    if out_path.exists():
        raise SystemExit(f"{out_path} exists: refused (nothing is overwritten)")
    order = json.load(open(OUT / "selection_order.json"))
    res = {}
    for s in SETS:
        d = TEST / s
        lines = [ln for ln in (d / "predictions.sha256").read_text().splitlines() if ln and not ln.startswith("#")]
        recorded = {ln.split()[1]: ln.split()[0] for ln in lines}
        seal_line = [ln for ln in (d / "predictions.sha256").read_text().splitlines() if ln.startswith("# seal")][0]
        sel = json.load(open(d / "selection.json"))
        prep = {}
        for line in open(d / "prep.jsonl"):
            r = json.loads(line)
            if r.get("status") == "ok":
                prep[r["id"]] = r
        h = hashlib.sha256()
        for e in sel["entries"]:
            if e["selected"]:
                orb = {k: v for k, v in prep[e["id"]]["orb"].items() if k != "cpu_per_period"}
                h.update((json.dumps({"id": e["id"], "orb": orb}, sort_keys=True) + "\n").encode())
        mine = {"predictions.csv": sha(d / "predictions.csv"), "selection.json": sha(d / "selection.json"),
                "prep_rows_of_selected_orbits": h.hexdigest()}
        seal = hashlib.sha256("".join(f"{mine[n]}  {n}\n" for n in ("predictions.csv", "selection.json", "prep_rows_of_selected_orbits")).encode()).hexdigest()
        with open(d / "predictions.csv", newline="") as f:
            rows = {r["orbit_id"]: r for r in csv.DictReader(f)}
        worst = 0.0
        for oid in order[s]["earliest"]:
            p, r = prep[oid], rows[oid]
            tw, orb = p["twist"], p["orb"]
            pairs = [(tw["omega"][0], r["omega_1"]), (tw["omega"][1], r["omega_2"]), (tw["sigma"][0], r["sigma_1"]),
                     (tw["sigma"][1], r["sigma_2"]), (tw["tau"][0][0], r["tau_11"]), (tw["tau"][0][1], r["tau_12"]),
                     (tw["tau"][1][0], r["tau_21"]), (tw["tau"][1][1], r["tau_22"]), (tw["action_unit"], r["U"]),
                     (orb["period"], r["T"]), (orb["masses"][0], r["m1"]), (orb["masses"][1], r["m2"]), (orb["masses"][2], r["m3"])]
            for a, b in pairs:
                worst = max(worst, abs(float(a) - float(b)) / abs(float(b)))
            worst = max(worst, abs(float(orb["relative_rotation"]) - float(r["relative_rotation"])))
        res[s] = {"sha256": mine, "recorded_in_predictions_sha256": recorded,
                  "all_three_equal_the_recorded": mine == recorded,
                  "seal_recomputed": seal, "seal_line_of_the_file": seal_line, "seal_equal": seal in seal_line,
                  "twist_and_orbit_inputs_of_the_10_orbits_vs_csv_columns_max_rel": worst,
                  "sha256_of_whole_files_read": {"prep.jsonl": sha(d / "prep.jsonl"), "predict.jsonl": sha(d / "predict.jsonl")}}
        print(s, res[s]["all_three_equal_the_recorded"], res[s]["seal_equal"], seal, f"{worst:.1e}")
    with open(out_path, "w") as f:
        json.dump(res, f, indent=1)
    print("written", out_path)


if __name__ == "__main__":
    main()

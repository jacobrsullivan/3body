"""DEVELOPMENT PHASE. Red-team check (label redteam-code, 26 December 2026): what the tables and
the analysis do when ONE neighbour record of ONE in-scope orbit is missing. Development orbits of
the rehearsal set dev_H; nothing here is a test result; no orbit id is printed.

Usage (from the campaign folder; 3 s):
    cp -R results/110_round3_test/rehearsal_dev_v2/dev_H <scratch>/dev_H
    .env/bin/python -B notes/14_support_code/rc06_missing_neighbour.py <scratch>/dev_H
The folder given is a COPY: the script removes one line of its neighbours.jsonl and writes its
orbit_table.csv, share_curves.csv and tables_meta.json again.
"""
import json
import pathlib
import sys

sys.dont_write_bytecode = True
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "experiments" / "110_round3_test"))
import pandas as pd  # noqa: E402
import r3_analyse as AN  # noqa: E402
import r3_tables as T  # noqa: E402

run = pathlib.Path(sys.argv[1]).resolve()
if "rehearsal_dev_v2" in str(run):
    raise SystemExit("REFUSED: give a copy, not the rehearsal on record")
pred = pd.read_csv(run / "predictions.csv")
target = pred[pred["in_scope"] == 1]["orbit_id"].iloc[0]
lines = (run / "neighbours.jsonl").read_text().splitlines()
drop = next(i for i, line in enumerate(lines) if json.loads(line)["orbit"] == target and json.loads(line)["rho_index"] == 3)
del lines[drop]
(run / "neighbours.jsonl").write_text("\n".join(lines) + "\n")
print("DEVELOPMENT PHASE: one record of", len(lines) + 1, "removed: 1 of the 32 neighbours of rung index 3 of one in-scope orbit (31 of 32 = 0.97 of the rung remain)")
table, meta = T.write_tables(run)
row = table[table["orbit_id"] == target].iloc[0]
print("table: n_neighbours_expected", row["n_neighbours_expected"], "found", row["n_neighbours_found"], "complete", row["complete"],
      "| rho50_v2_final", row.get("rho50_v2_final"), "| share columns of this orbit that hold a number:",
      int(sum(pd.notna(row[c]) for c in table.columns if c.startswith("share_v2_final_r"))))
print("tables_meta: n_orbits", meta["n_orbits"], "n_complete", meta["n_complete"])
o, s, sl = AN.from_pipeline(pd.read_csv(run / "orbit_table.csv"), pd.read_csv(run / "share_curves.csv"))
res = AN.analyse(o, s, "H", sl, n_boot=200, n_perm=50)
print("analysis counts:", {k: res["counts"][k] for k in ("in_scope", "in_scope_scored", "technical_failures_in_scope", "technical_failures_all")})
print("analysis share_technical_failures:", res["informative"]["share_technical_failures"],
      "| limit in the protocol: a rung with fewer than", AN.MIN_NEIGHBOURS_SHARE, "of its neighbours")

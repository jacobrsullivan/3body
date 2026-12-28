"""h07: a second route to the counts, from the development table alone (no raw record), and
the widest pool to 8,000 periods (it adds the development runs of experiments 111, 113, 114
and 116, for which only share curves were read here).

DEVELOPMENT DATA ONLY; no integration. Reads V2/data/dev_table/dev_horizon.csv and compares
with results/006_horizon/h02_summary.json. Writes h07_check.json.
"""
from __future__ import annotations

import json

import pandas as pd

import hlib as H


def main():
    hz = pd.read_csv(H.DEV / "dev_horizon.csv")
    short = {v: k for k, v in H.RUN_NAME.items()}
    hz["run_short"] = hz["run"].map(short).fillna("DEV")
    hz["dup"] = [(r, u) in H.DUPLICATES for r, u in zip(hz.run_short, hz.uid)]
    S2 = json.loads((H.OUT / "h02_summary.json").read_text())
    out = {"banner": H.BANNER, "rows_of_dev_horizon": len(hz), "uids_in_more_than_one_run": sorted(hz.uid[hz.uid.duplicated()].tolist()),
           "rows_dropped_as_duplicates": int(hz.dup.sum())}
    p32 = hz[(~hz.dup) & hz.run_short.isin(["R4", "E130", "REH"])]
    net = {f"{a}_{b}": int(p32[f"n_regular_{a}"].sum() - p32[f"n_regular_{b}"].sum())
           for a, b in ((2000, 4000), (4000, 8000), (8000, 16000), (16000, 32000))}
    ref = {k: v for k, v in S2["net_loss_per_doubling"]["pool32"].items() if k != "1000_2000"}
    out["pool32_net_loss_per_doubling_from_dev_horizon"] = net
    out["pool32_net_loss_per_doubling_from_raw_records"] = ref
    out["equal"] = net == ref
    r4 = hz[hz.run_short == "R4"]
    out["R4_net_2000_8000_and_8000_32000"] = [int(r4.n_regular_2000.sum() - r4.n_regular_8000.sum()),
                                              int(r4.n_regular_8000.sum() - r4.n_regular_32000.sum())]
    wide = hz[~hz.dup]
    out["widest_pool_to_8000"] = {
        "orbit_runs": len(wide), "distinct_uids": int(wide.uid.nunique()),
        "net_2000_4000": int(wide.n_regular_2000.sum() - wide.n_regular_4000.sum()),
        "net_4000_8000": int(wide.n_regular_4000.sum() - wide.n_regular_8000.sum()),
        "by_run": {k: {"orbit_runs": len(g), "net_2000_4000": int(g.n_regular_2000.sum() - g.n_regular_4000.sum()),
                       "net_4000_8000": int(g.n_regular_4000.sum() - g.n_regular_8000.sum())}
                   for k, g in wide.groupby("run")}}
    w = out["widest_pool_to_8000"]
    w["ratio_4000_8000_over_2000_4000"] = w["net_4000_8000"] / w["net_2000_4000"]
    (H.OUT / "h07_check.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))
    if not out["equal"]:
        raise SystemExit("counts from the development table differ from the raw records")


if __name__ == "__main__":
    main()

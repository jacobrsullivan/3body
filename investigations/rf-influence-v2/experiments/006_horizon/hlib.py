"""Campaign 2, phase 0, lens "horizon": shared paths and small pure functions.

DEVELOPMENT DATA ONLY. Every orbit read here was measured in campaign 1; nothing computed
from it is a test result. No neighbour is integrated by any script of this folder.

Campaign 1 (V1) is read-only. Scripts of this folder must be started with V1's Python as
    env -u RFI_UNSEAL_LOCKBOX PYTHONDONTWRITEBYTECODE=1 V1/.env/bin/python -B <script>
(run_all.sh does this). Nothing is written under V1, and no sealed folder is opened.
"""
from __future__ import annotations

import json
import math
import os
import pathlib
import sys

sys.dont_write_bytecode = True
if os.environ.get("RFI_UNSEAL_LOCKBOX"):
    raise SystemExit("REFUSED: RFI_UNSEAL_LOCKBOX is set. Nothing was read.")

HERE = pathlib.Path(__file__).resolve().parent
V2 = HERE.parents[1]
V1 = V2.parent / "rf-influence-v1"
OUT = V2 / "results" / "006_horizon"
DEV = V2 / "data" / "dev_table"
HORIZONS = (1000, 2000, 4000, 8000, 16000, 32000)

BANNER = ("DEVELOPMENT DATA of campaign 1, read in phase 0 of campaign 2 (lens 'horizon'). "
          "Nothing here is a test result. No neighbour was integrated to make this file.")


def guard_path(p):
    """Refuse any path inside a sealed folder of campaign 1."""
    s = str(p)
    if "/sealed/" in s or s.endswith("/sealed"):
        raise SystemExit(f"REFUSED: {s} is inside a sealed folder")
    return p


def read_jsonl(path):
    guard_path(path)
    with open(path) as f:
        for line in f:
            line = line.strip()
            if line:
                yield json.loads(line)


def import_label_v2():
    """The label of campaign 1, imported read-only (pure functions; numpy only)."""
    d = str(V1 / "experiments" / "100_label_repair")
    if d not in sys.path:
        sys.path.insert(0, d)
    import label_v2  # noqa: E402
    return label_v2


def rho50_coded(rhos, shares, censor_factor=10 ** 0.5):
    """(value, code) of rho_50 for one share curve on increasing distances.

    A copy, as a pure function, of the reading rule of campaign 1
    (src/rfi/neighbourhood.py::regular_radius and experiments/110_round3_test/r3_tables.py::
    rho50_coded): the log-interpolated distance at which the share FIRST falls through 1/2
    between two adjacent distances; code -1 when the share is below 1/2 at the lowest distance,
    +1 when it never falls through 1/2. The censored values are not used in this folder (only
    code 0 radii enter any number), so the censor factor is immaterial here."""
    rhos = [float(r) for r in rhos]
    shares = [float(s) for s in shares]
    if shares[0] < 0.5:
        return rhos[0] / censor_factor, -1
    for (ra, sa), (rb, sb) in zip(zip(rhos[:-1], shares[:-1]), zip(rhos[1:], shares[1:])):
        if sa >= 0.5 > sb:
            w = (sa - 0.5) / (sa - sb)
            return float(math.exp(math.log(ra) + w * (math.log(rb) - math.log(ra)))), 0
    return rhos[-1] * censor_factor, 1


def place_of(rho, rho50):
    """Place of a distance relative to the orbit's rho_50 at 2,000 periods (campaign 1's bands)."""
    x = rho / rho50
    if x <= 0.5 * (1 + 1e-9):
        return "a: at most 0.5 x rho_50"
    if x <= 1.0 + 1e-9:
        return "b: 0.5 to 1 x rho_50"
    if x <= 2.0 * (1 + 1e-9):
        return "c: 1 to 2 x rho_50"
    return "d: above 2 x rho_50"


RUN_NAME = {"R4": "round-4 test, horizon part",
            "E130": "development, experiment 130 (round-4 design)",
            "REH": "rehearsal of the round-4 pipeline on development orbits",
            "R3": "round-3 test, second measurement"}
#: orbit-runs dropped from every pooled number because the same neighbours of the same orbit are
#: in another run that is kept (found here; see README): (run, uid)
DUPLICATES = {("REH", "H|hier114-T0000"),    # also in E130, same six distances, same draws
              ("R3", "U|hpro114-T0000"),     # also in REH (to 32,000 periods)
              ("R3", "U|hpro114-T0002"),     # also in REH
              ("R3", "U|hpro114-T0006")}     # also in E130


def load_neighbours():
    """neighbours_long.csv of h01 joined to the development table: rho_50 of the main run at
    2,000 periods, place of the distance, family group, turns; and the flag `dup`."""
    import pandas as pd
    d = pd.read_csv(OUT / "neighbours_long.csv", keep_default_na=False, na_values=[""], low_memory=False)
    hz = pd.read_csv(DEV / "dev_horizon.csv")
    hz["run_short"] = hz["run"].map({v: k for k, v in RUN_NAME.items()})
    hz = hz[hz.run_short.notna()][["run_short", "uid", "rho50_main_2000", "rho50_main_2000_code"]]
    d = d.merge(hz, left_on=["run", "uid"], right_on=["run_short", "uid"], how="left", validate="m:1")
    if d.rho50_main_2000.isna().any():
        raise SystemExit("an orbit-run of neighbours_long.csv is not in dev_horizon.csv")
    o = pd.read_csv(DEV / "dev_orbits.csv", low_memory=False)
    d = d.merge(o[["uid", "family_group", "family_supergroup", "role", "turns_min_2000"]], on="uid", how="left",
                validate="m:1")
    d["x"] = d.rho / d.rho50_main_2000
    d["place"] = [place_of(r, r50) for r, r50 in zip(d.rho, d.rho50_main_2000)]
    d["dup"] = [(r, u) in DUPLICATES for r, u in zip(d.run, d.uid)]
    for h in HORIZONS:
        d[f"reg_{h}"] = (d[f"label_{h}"] == "regular_near").where(d[f"label_{h}"].notna())
    return d

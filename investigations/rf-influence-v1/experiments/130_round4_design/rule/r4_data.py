"""Round 4 design, scout "rule": every development orbit with a measured radius, in one list.

DESIGN PHASE of round 4. All orbits here are development data (LOGBOOK.md entry 24): the six test
sets of round 3 (read-only, from results/110_round3_test/test_run/<set>/) and the seven earlier
development sets (the stand-in tables of experiment 112, which rest on experiments 104, 113, 116
and 118). In-scope orbits only (PROTOCOL_ROUND3.md section 4).

No sealed file is read: catalogue data are not loaded at all; the reference state of an orbit is
the field `orb` of its stored preparation row. RFI_UNSEAL_LOCKBOX is never set.

An orbit is named by a key "<set>#<row>": the set and its row number among the in-scope orbits of
the set, in the order of the source table. No orbit id is written by any script of this folder.

Sets and families
    key      family            what
    A        opened            round-3 test set A (128 in-scope orbits)
    D        case1             round-3 test set D (96)
    C2       case2             round-3 test set C2 (96)
    L        lagrange          round-3 test set L (64)
    H        hier_retro        round-3 test set H (64)
    U        hier_pro          round-3 test set U (64)
    devA     opened            development: opened family, opening 1 (117 in scope)
    devD     case1             development: replication set R3 (26)
    devC2    case2             development: replication set R4 (42)
    devC2p   case2             development: pilot2 of experiment 070 (13)
    devR2b   equal_mass        development: replication set R2b (the in-scope ones of the 38 scored by experiment 118)
    devL     lagrange          development: Lagrange set of experiments 111 and 113 (55)
    devH     hier_retro        development: hier114 set of experiment 116 (53)
The family "case1" is a slice of the family "hier_retro" (PROTOCOL_ROUND3.md 6.3); the two are
kept apart here and joined in one of the leave-one-family-out variants.
"""
from __future__ import annotations

import json
import os
import pathlib
import sys

os.environ.setdefault("PYTHONDONTWRITEBYTECODE", "1")
sys.dont_write_bytecode = True
if os.environ.get("RFI_UNSEAL_LOCKBOX"):
    raise SystemExit("REFUSED: RFI_UNSEAL_LOCKBOX is set.")

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
for _p in (ROOT / "src", ROOT / "experiments" / "112_round3_stats", ROOT / "experiments" / "104_dev_master", HERE):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

RUN = ROOT / "results" / "110_round3_test" / "test_run"
OUT = ROOT / "results" / "130_round4_design" / "rule"
CACHE = pathlib.Path(os.environ.get("RULE4_CACHE", "/private/tmp/claude-501/s/728465154207/scratchpad/rule_cache"))

R3_SETS = ("A", "D", "C2", "L", "H", "U")
DEV_SETS = ("devA", "devD", "devC2", "devC2p", "devR2b", "devL", "devH")
FAMILY = {"A": "opened", "devA": "opened", "D": "case1", "devD": "case1", "C2": "case2", "devC2": "case2", "devC2p": "case2",
          "devR2b": "equal_mass", "L": "lagrange", "devL": "lagrange", "H": "hier_retro", "devH": "hier_retro", "U": "hier_pro"}
STANDIN = {"devA": "A", "devD": "D", "devC2": "C2", "devC2p": "C2p", "devR2b": "R2b", "devL": "L", "devH": "H"}
MASTER_SET = {"devA": "opened", "devD": "R3", "devC2": "R4", "devC2p": "pilot2", "devR2b": "R2b"}
REG_COLS = ["P", "rho_geo", "E_perp", "rho_S2", "rho_cov_c", "rho_cov_c_PE", "rho_self", "rho_first_prim", "rho_geo_K1",
            "PN", "N3", "aLb", "rho_geo_dense", "P_dense", "E_perp_dense", "kappa_exact", "mu", "L"]
PARAMS = ["X", "q_in", "q_out", "beta", "q", "e", "m1", "m2", "m3", "level_shift_median_at_rung_nearest_P", "large_displacement"]


def read_jsonl(path):
    with open(path) as fh:
        return [json.loads(line) for line in fh if line.strip()]


def _twist(tw):
    return {"omega": [float(x) for x in tw["omega"]], "sigma": [int(x) for x in tw["sigma"]],
            "tau": np.asarray(tw["tau"], dtype=float).tolist(), "action_unit": float(tw["action_unit"]),
            "h3_max": tw.get("h3_max")}


def _orb(o):
    return {k: o[k] for k in ("masses", "state0", "period", "relative_rotation", "ell", "u", "d_min", "r_max", "energy",
                              "angular_momentum") if k in o}


def round3(set_name):
    """In-scope orbits of one round-3 test set: list of records (dicts)."""
    t = pd.read_csv(RUN / set_name / "orbit_table.csv")
    t = t[t["in_scope"] == 1].reset_index(drop=True)
    c = pd.read_csv(RUN / set_name / "share_curves.csv")
    c = c[c["which"] == "final"]
    prep = {p["id"]: p for p in read_jsonl(RUN / set_name / "prep.jsonl") if p.get("status") == "ok"}
    out = []
    for i, r in t.iterrows():
        p = prep[r["orbit_id"]]
        g = c[c["orbit_id"] == r["orbit_id"]].sort_values("rho")
        rec = {"key": "%s#%03d" % (set_name, i), "set": set_name, "family": FAMILY[set_name], "row": int(i),
               "orb": _orb(p["orb"]), "twist": _twist(p["twist"]), "K": int(r["K"]), "m": (int(r["m_1"]), int(r["m_2"])),
               "rho50": float(r["rho50_v2_final"]), "code": int(r["rho50_code_v2_final"]),
               "rungs": g["rho"].to_numpy(float), "n": g["n"].to_numpy(int), "n_regular": g["n_regular_v2"].to_numpy(int),
               "level_shift": g["level_shift_median"].to_numpy(float),
               "rho50_half": float(r["rho50_v2_half"]) if "rho50_v2_half" in r else np.nan,
               "n_periods": int(r["n_periods"])}
        for col in REG_COLS + PARAMS:
            if col in t.columns:
                rec[col] = r[col]
        out.append(rec)
    return out


def _dev_prep(set_name):
    if set_name in MASTER_SET:
        import m_lib as M
        return M.prep_by_id(MASTER_SET[set_name])
    if set_name == "devL":
        rows = read_jsonl(ROOT / "results/113_lagrange_dev/dev_prep.jsonl") + read_jsonl(ROOT / "results/111_lagrange_rehearsal/pilot_prep.jsonl")
    else:
        rows = read_jsonl(ROOT / "results/116_hier_dev/dev_prep.jsonl")
    return {p["id"]: p for p in rows if p.get("status") == "ok"}


def development(set_name):
    """In-scope orbits of one earlier development set: list of records like `round3`."""
    import st_lib as SL
    o, s = SL.stand_in(STANDIN[set_name])
    o = o[o["linearly_stable"].astype(bool) & o["in_scope"].astype(bool)].reset_index(drop=True)
    prep = _dev_prep(set_name)
    km = {}
    if set_name in MASTER_SET:
        P = pd.read_csv(ROOT / "results/106_refine_judge/predictions.csv")
        P = P[P["set"] == MASTER_SET[set_name]]
        km = {a: (int(k), (int(m1), int(m2))) for a, k, m1, m2 in zip(P["orbit_id"], P["K"], P["m_1"], P["m_2"])}
    out = []
    for i, r in o.iterrows():
        p = prep[r["orbit"]]
        g = s[s["orbit"] == r["orbit"]].sort_values("rho")
        K, m = km.get(r["orbit"], (1, (0, 0)))
        rec = {"key": "%s#%03d" % (set_name, i), "set": set_name, "family": FAMILY[set_name], "row": int(i),
               "orb": _orb(p["orb"]), "twist": _twist(p["twist"]), "K": K, "m": m,
               "rho50": float(r["rho50"]), "code": int(r["rho50_code"]),
               "rungs": g["rho"].to_numpy(float), "n": g["n"].to_numpy(int), "n_regular": g["n_regular"].to_numpy(int),
               "level_shift": g["level_shift_median"].to_numpy(float) if "level_shift_median" in g else None,
               "n_periods": int(r["n_final"]) if "n_final" in r and np.isfinite(r["n_final"]) else 2000}
        rec["P"] = r["PE"]
        for col in REG_COLS[1:] + PARAMS:
            if col in o.columns:
                rec[col] = r[col]
        out.append(rec)
    return out


def all_records(sets=None):
    out = []
    for s in (sets or (R3_SETS + DEV_SETS)):
        out += round3(s) if s in R3_SETS else development(s)
    return out


def cache_path(key):
    return CACHE / (key.replace("#", "_") + ".npz")


def load_phase_data(rec):
    """The cached output of rule4.phase_data for a record (written by r4_frames.py)."""
    z = np.load(cache_path(rec["key"]))
    return {"X": z["X"], "PV": z["PV"], "w": z["w"], "f": z["f"], "sigma": [int(x) for x in z["sigma"]],
            "eig_miss": float(z["eig_miss"]), "masses": np.asarray(rec["orb"]["masses"], dtype=float),
            "ell": float(rec["orb"]["ell"]), "u": float(rec["orb"]["u"]), "T": float(rec["orb"]["period"]),
            "theta": float(rec["orb"]["relative_rotation"])}

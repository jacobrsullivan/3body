#!/usr/bin/env python
"""Campaign 2, experiment 001: the development table.

DEVELOPMENT DATA ONLY. Every orbit in the three tables was measured in campaign 1
(../rf-influence-v1/); nothing here is a test result, and nothing is computed anew on an orbit
except arithmetic on stored columns (COLUMNS.md says which columns).

One command, from anywhere (the Python of campaign 1 is used read-only, because it has pandas
and pyarrow; no module of campaign 1 is imported):

    PYTHONDONTWRITEBYTECODE=1 <V1>/.env/bin/python -B build_table.py

Reads stored files under <V1>/results only (never data/, never a sealed/ folder, never a raw
catalogue; RFI_UNSEAL_LOCKBOX must be unset). Writes, under <V2>/data/dev_table/:
dev_orbits.csv, dev_share_curves.csv, dev_horizon.csv, COLUMNS.md, SOURCES.md, SHA256.txt;
and under <V2>/experiments/001_dev_table/: checks.json. No time stamp is written, so a second
run gives the same bytes.
"""
from __future__ import annotations

import collections
import csv
import hashlib
import json
import math
import os
import pathlib
import statistics
import sys

os.environ.setdefault("PYTHONDONTWRITEBYTECODE", "1")
sys.dont_write_bytecode = True
if os.environ.get("RFI_UNSEAL_LOCKBOX"):
    raise SystemExit("REFUSED: RFI_UNSEAL_LOCKBOX is set.")

HERE = pathlib.Path(__file__).resolve().parent
V2 = HERE.parents[1]
V1 = V2.parent / "rf-influence-v1"
OUT = V2 / "data" / "dev_table"
SEALED_SUBSETS = ("spatial10059", "pianotrio", "unequal1349", "free24582", "free_selfdual236")

# --------------------------------------------------------------------------- reading, guarded

_SOURCES = {}          # relative path -> sha256
_USED_FOR = collections.defaultdict(set)


def src(rel, used_for):
    """Path of a file of campaign 1, registered with its SHA-256. Refuses anything that is not
    under results/ and anything in a sealed or raw folder."""
    rel = str(rel)
    parts = pathlib.PurePosixPath(rel).parts
    if parts[0] != "results" or "sealed" in parts or "raw" in parts or ".." in parts:
        raise SystemExit(f"REFUSED: {rel} is outside results/ or in a sealed or raw folder")
    p = V1 / rel
    if rel not in _SOURCES:
        h = hashlib.sha256()
        with open(p, "rb") as fh:
            for chunk in iter(lambda: fh.read(1 << 20), b""):
                h.update(chunk)
        _SOURCES[rel] = h.hexdigest()
    _USED_FOR[rel].add(used_for)
    return p


def rcsv(rel, used_for):
    with open(src(rel, used_for), newline="") as fh:
        return list(csv.DictReader(fh))


def rjsonl(rel, used_for):
    with open(src(rel, used_for)) as fh:
        return [json.loads(line) for line in fh if line.strip()]


def rjson(rel, used_for):
    with open(src(rel, used_for)) as fh:
        return json.load(fh)


def rparquet(rel, used_for):
    import pandas as pd
    d = pd.read_parquet(src(rel, used_for))
    out = []
    for rec in d.to_dict("records"):
        out.append({k: (None if (isinstance(v, float) and math.isnan(v)) else (v.item() if hasattr(v, "item") else v))
                    for k, v in rec.items()})
    return out


def num(s):
    """A stored cell as int, float, text or None (empty)."""
    if s is None:
        return None
    if isinstance(s, bool):
        return int(s)
    if isinstance(s, (int, float)):
        return None if (isinstance(s, float) and math.isnan(s)) else s
    t = str(s).strip()
    if t == "" or t.lower() == "nan":
        return None
    if t in ("True", "true"):
        return 1
    if t in ("False", "false"):
        return 0
    try:
        return int(t)
    except ValueError:
        pass
    try:
        return float(t)
    except ValueError:
        return t


def fnum(s):
    v = num(s)
    return None if v is None or isinstance(v, str) else float(v)


def inum(s):
    v = num(s)
    if v is None or isinstance(v, str):
        return None
    return int(round(v))


# --------------------------------------------------------------------------- the radius rule

CENSOR = 3.0


def rho50_coded(rhos, shares):
    """rho_50 and its code as campaign 1 reads them (src/rfi/neighbourhood.py, regular_radius;
    experiments/137_round4_test/r4_tables.py, rho50_coded): the first pair of consecutive rungs
    at which the share goes from at least 1/2 to below 1/2, interpolated linearly in log rho.
    Code -1: below 1/2 at the lowest rung (value lowest rung / 3); +1: never falls through 1/2
    (value highest rung x 3)."""
    pairs = sorted(zip(rhos, shares))
    if not pairs:
        return None, None
    if pairs[0][1] < 0.5:
        return pairs[0][0] / CENSOR, -1
    for (ra, sa), (rb, sb) in zip(pairs[:-1], pairs[1:]):
        if sa >= 0.5 > sb:
            w = (sa - 0.5) / (sa - sb)
            return float(math.exp(math.log(ra) + w * (math.log(rb) - math.log(ra)))), 0
    return pairs[-1][0] * CENSOR, 1


# --------------------------------------------------------------------------- columns

COLS = []          # (name, origin, text)


def col(name, origin, text):
    COLS.append((name, origin, text))


S = "stored"
A = "arithmetic"
col("uid", A, "unique id of the row: `<set>|<orbit_id>`")
col("set", A, "set name. A, D, C2, L, H, U, K, U4, N2, N3 and devA, devD, devC2, devC2p, devR2b, devL, devH are the names of campaign 1 (`r4_dev.py`, `PROTOCOL_ROUND4.md`); devDp, devUp, pN1, pN2, pN3 are names given here (SOURCES.md)")
col("orbit_id", S, "record id as stored in campaign 1")
col("key_855", S, "key `<set>#<row>` of `results/132_round4_rule/dev_per_orbit.csv` for the 855 in-scope development orbits of rounds 1 to 3; empty otherwise")
col("c1_source", A, "the measurement of campaign 1 the row comes from (short tag; SOURCES.md)")
col("round", A, "round of campaign 1 in which the neighbours were measured: `1-2`, `3` or `4`")
col("stage", A, "`development`, `test` (a registered test set of round 3 or 4) or `pilot` (pN1, pN2, pN3, devUp: 16 neighbours per distance, no predicted radius stored).")
col("family", A, "family name (SOURCES.md, section 3)")
col("family_group", A, "group for leaving whole groups out: G01 to G10 (SOURCES.md, section 3)")
col("family_supergroup", A, "coarser group that joins the groups campaign 1 itself links (SOURCES.md, section 3)")
col("role", A, "`in_scope`, `hierarchical_in_scope` (N2 only), `linearly_unstable`, `out_of_scope_short_horizon` (linearly stable; only the 20-turn condition fails), `out_of_scope_other`, `undecided`")
col("in_855", A, "1 when the row is one of the 855 of `dev_per_orbit.csv`")
col("deciding_r4", S, "round-4 test sets: column `deciding` (1 for the 64 or 32 orbits on which the bars were read)")
col("horizon_list_r4", S, "round-4 test sets: 1 when the orbit was followed to 32,000 periods")
col("n_periods", S, "horizon of the main measurement in periods. 2,000 for every row except set devR2b (300, 382 or 1,000)")
col("m1", S, "mass of body 1 (order of the stored record)")
col("m2", S, "mass of body 2")
col("m3", S, "mass of body 3")
col("m_total", A, "m1 + m2 + m3")
col("heavy_share", A, "largest mass / m_total")
col("mid_share", A, "middle mass / m_total")
col("light_share", A, "smallest mass / m_total")
col("T", S, "period (G = 1, units of the stored record)")
col("relative_rotation", S, "rotation of the whole system per period (the orbit repeats up to this rotation), as stored in the preparation row (radians / 2 pi or radians as campaign 1 stores it: not checked here)")
col("energy", S, "energy in the centre-of-mass frame (`orb.energy`)")
col("angular_momentum", S, "angular momentum (`orb.angular_momentum`, the one planar component)")
col("ell", S, "length scale of the orbit (`orb.ell`)")
col("u_scale", S, "`orb.u` of the preparation row (a speed scale; meaning in `src/rfi/neighbourhood.py`, not checked here)")
col("d_min", S, "smallest distance between two bodies over the period")
col("r_max", S, "`orb.r_max`")
col("Tstar", S, "scale-free period `orb.scale_free_period` = T |E|^1.5 / (m_total)^2.5")
col("steps_per_period", S, "integrator steps per period of the reference orbit")
col("verdict", S, "verdict of linear stability used by campaign 1 for the row: `stable`, `unstable` or `undecided` (labeller A, `src/rfi/labels.py`)")
col("verdict_prep_state", S, "verdict stored in the preparation row (`label.verdict`); differs from `verdict` for 31 orbits of devA (SOURCES.md, section 5)")
col("linearly_stable", A, "1 when `verdict` is `stable`")
col("margin", S, "signed linear-stability margin of labeller A (positive: linearly stable)")
col("mu", S, "largest multiplier modulus (column `mu` of the set's table; for rows without one, `label.lam_max` of the preparation row)")
col("stab_index_1", S, "stability index rho_1 = lambda + 1/lambda of the first multiplier pair, real part (`label.rho`)")
col("stab_index_1_im", S, "imaginary part of rho_1")
col("stab_index_2", S, "real part of rho_2")
col("stab_index_2_im", S, "imaginary part of rho_2")
col("omega_1", S, "stability angle 1, turns per period (linearly stable orbits with a twist calculation)")
col("omega_2", S, "stability angle 2, turns per period")
col("sigma_1", S, "Krein sign of mode 1")
col("sigma_2", S, "Krein sign of mode 2")
col("krein_signs", A, "`equal` or `opposite` (sigma_1 x sigma_2)")
col("tau_11", S, "twist matrix, raw units")
col("tau_12", S, "twist matrix")
col("tau_22", S, "twist matrix")
col("action_unit", S, "U = T |E| (`twist.action_unit`)")
col("det_tau_hat", S, "determinant of the scale-free twist matrix tau x U")
col("tau_err_rel", S, "relative error estimate of the twist calculation")
col("h2_max", S, "largest quadratic coefficient of the normalising transformation")
col("h3_max", S, "largest cubic coefficient / divisor of the normalising transformation")
col("delta4", S, "distance to the nearest resonance of order at most 4 (`twist.delta4`)")
col("twist_status", S, "status of the twist calculation")
col("K", S, "the stored orbit is K circuits of a primitive orbit")
col("m_1", S, "whole number m_1 relating the angles to those of the primitive orbit")
col("m_2", S, "whole number m_2")
col("angle_min", A, "min over the two angles of min(omega, 1 - omega), turns per period")
col("angle_distance_min", A, "smallest distance of an angle from 0, 1/2 or 1")
col("turns_min", A, "n_periods x angle_min: turns of the slower rhythm in the measured horizon (equals the stored `turns_min` where campaign 1 stored one; checks.json)")
col("turns_min_2000", A, "2000 x angle_min (differs from `turns_min` only for devR2b)")
col("scope_twist_ok", S, "scope flag (stored for round-3 and round-4 test sets and round-4 pilots; arithmetic from stored columns for the catalogue development sets)")
col("scope_off_line", S, "scope flag: not exactly on a resonance line of order at most 4 (catalogue development sets: 1 for every row, from `results/112_round3_stats/standins/scope_counts.md`, which counts 0 orbits on a line)")
col("scope_angle_margin", S, "scope flag: both angles at least 0.003 from 0 and 1/2")
col("scope_turns", S, "scope flag: at least 20 turns of the slower rhythm in the horizon")
col("in_scope", S, "1 when linearly stable and all four scope flags hold")
col("S1_resdist", S, "round-1 score S1 of the preparation row (`scores`)")
col("S2_twist_reach", S, "round-1 score S2")
col("S3_nf_radius", S, "round-1 score S3")
col("S4_combined", S, "round-1 score S4 = min(S2, S3)")
col("S5_twist_cond", S, "round-1 score S5")
# family labels
col("lab_stratum", S, "catalogue sets: margin band st1 to st4 (un* for linearly unstable) of the sampling")
col("lab_beta", S, "Lagrange family: mass parameter beta")
col("lab_q", S, "Lagrange family: q = m3 / m2")
col("lab_e", S, "Lagrange family: eccentricity")
col("lab_X", S, "hierarchical families: nominal period ratio X")
col("lab_q_in", S, "hierarchical families: inner mass ratio")
col("lab_q_out", S, "hierarchical families: outer mass ratio")
col("lab_origin", S, "devH: `main`, `pilot` or `second` draw of experiment 116")
col("lab_m_in", S, "N2, N3: mass of the inner light body (heavy body = 1)")
col("lab_m_out", S, "N2, N3: mass of the outer light body")
col("lab_eps_in", S, "N2, N3: the family's own parameter eps_in")
col("lab_resonance", S, "N3: `2:1`, `3:1` or `3:2`")
col("lab_sign_out", S, "N3: label sign_out")
col("lab_side", S, "N3: label side")
col("lab_hierarchical", S, "N2: 1 for a hierarchical member (protocol 6.5 of round 4)")
col("lab_h_min_outer_over_inner", S, "N2: the ratio the hierarchy rule reads")
col("lab_closest_pair", S, "N2: closest pair of bodies")
col("lab_light_pair_turns_rot", S, "N2: turns of the light pair in the rotating frame")
col("lab_mu_in", S, "N1 pilot: label mu_in")
col("lab_mu_out", S, "N1 pilot: label mu_out")
col("lab_c", S, "N1 pilot: label c")
col("lab_delta", S, "N1 pilot: label delta")
# the round-4 rule
col("prediction_kind", S, "status of the round-4 rule library for the orbit: `radius`, `abstain`, `not_regular` (linearly unstable, round-4 tables)")
col("abstain_reason", S, "abstention case of the rule library; empty when it gave a radius")
col("P_R", S, "predicted radius of form R, rule library `r4_rule.py`, registered cloud (seed 1). Empty unless `prediction_kind` is `radius`")
col("P_V", S, "predicted radius of form V")
col("rho_geo", S, "base radius of form R (text-fixed cloud of round 4)")
col("rho_res", S, "base radius of form V")
col("E_perp", S, "excursion per unit rho (round-4 library)")
col("cap", S, "1.41 / E_perp as stored")
col("rho_S2", S, "rho_S2 of the round-4 library")
col("cap_binds_R", S, "1 when the cap is the predicted radius of form R")
col("cap_binds_V", S, "1 when the cap is the predicted radius of form V")
col("binding_R", A, "`cap` or `rho_geo` (recode of cap_binds_R)")
col("binding_V", A, "`cap` or `rho_res`")
col("rho_geo_infinite", S, "1 when no line gives a finite rho_geo")
col("rho_res_infinite", S, "1 when no line gives a finite rho_res")
col("definite_carrier_R", S, "1 when the carrier line of form R is sign-definite")
col("carrier_R", S, "carrier line of form R: `k1,k2,n`")
col("carrier_R_order", S, "order of the carrier line of form R")
col("carrier_R_class", S, "class of the carrier line of form R")
col("carrier_R_weight", S, "weight of the carrier line of form R")
col("carrier_V", S, "carrier line of form V")
col("carrier_V_order", S, "order")
col("carrier_V_class", S, "class")
col("carrier_V_weight", S, "weight")
col("ill_conditioned_R", S, "flag of the library")
col("ill_conditioned_V", S, "flag of the library")
col("conditioning_factor_R", S, "P_R at share 0.55 over share 0.45")
col("conditioning_factor_V", S, "the same for form V")
col("P_R_share_045", S, "P_R with the share 0.45 in the place of one half")
col("P_R_share_055", S, "P_R with the share 0.55")
col("P_V_share_045", S, "P_V with the share 0.45")
col("P_V_share_055", S, "P_V with the share 0.55")
col("E_perp_share_045", S, "E_perp at share 0.45")
col("E_perp_share_055", S, "E_perp at share 0.55")
col("weight_reaching_a_line_R", S, "weight of the cloud that reaches a line, form R")
col("weight_reaching_a_line_V", S, "the same for form V")
col("n_lines_R", S, "lines counted by form R")
col("n_lines_V", S, "lines counted by form V")
col("n_lines_definite", S, "sign-definite lines")
col("on_a_line", S, "1 when the orbit is exactly on a line")
col("kappa_1", S, "phase average of |c_1|^2 / 4 (round-4 library)")
col("kappa_2", S, "phase average of |c_2|^2 / 4")
col("kappa_exact", S, "kappa_1 + kappa_2")
col("eig_miss", S, "eigenvalue miss of the library's return map")
col("turning_points", S, "turning points of the shape curve")
col("hull_vertices", S, "vertices of the hull of the shape curve")
col("rank_ratio_min", S, "smallest rank ratio of the projector")
col("s_total", S, "`s_total` of the library")
col("P_R_cloud2", S, "P_R with the second cloud (seed 2)")
col("P_V_cloud2", S, "P_V with the second cloud")
col("rho_geo_cloud2", S, "rho_geo with the second cloud")
col("rho_res_cloud2", S, "rho_res with the second cloud")
col("E_perp_cloud2", S, "E_perp with the second cloud")
col("P_R_second", S, "round-4 test sets: P_R of the second code, text directions")
col("P_V_second", S, "round-4 test sets: P_V of the second code")
col("P_R_own", S, "round-4 test sets: P_R of the second code with its own directions (`second_code.csv`)")
col("P_V_own", S, "round-4 test sets: P_V of the second code with its own directions")
col("large_displacement_R", S, "round-4 test sets: flag `large displacement`, form R")
col("large_displacement_V", S, "round-4 test sets: the same for form V")
col("level_shift_median_R", S, "round-4 test sets: median level shift at the rung nearest P_R")
col("level_shift_median_V", S, "round-4 test sets: the same for P_V")
# the round-3 candidates
col("r3_P", S, "the registered primary of round 3, PE = min(rho_geo, 1.41 / E_perp), with the round-3 cloud (frozen code of round 3). Round-3 sets: column `P`; development sets: `PE` of experiment 118")
col("r3_rho_geo", S, "rho_geo of round 3")
col("r3_E_perp", S, "E_perp of round 3")
col("r3_cap_E", S, "1.41 / E_perp of round 3")
col("r3_PE_binds", S, "1 when the cap was the round-3 primary")
col("r3_rho_S2", S, "rho_S2 of round 3")
col("r3_rho_cov_c", S, "candidate rho_cov_c of round 3")
col("r3_rho_self", S, "candidate rho_self")
col("r3_aLb", S, "candidate aLb")
col("r3_rho_geo_K1", S, "candidate rho_geo_K1")
col("r3_rho_first_prim", S, "candidate rho_first_prim")
col("r3_PN", S, "candidate PN = min(rho_geo, c x N3)")
col("r3_PEN", S, "candidate PEN")
col("r3_N3", S, "N3 = 1 / sqrt(h3_max x kappa_exact)")
col("r3_cap_N", S, "cap from N3")
col("r3_kappa_exact", S, "kappa_exact of round 3")
col("r3_L", S, "linearised quantity L of experiment 084 at the orbit's horizon")
col("r3_S2", S, "scale-free action S2 as stored in the set's table")
# measurement
col("rho50", S, "measured radius rho_50 at `n_periods` under label v2. Censored values are the coded ones (lowest rung / 3, highest rung x 3)")
col("rho50_code", S, "0 inside the ladder, -1 below, +1 above")
col("rho50_origin", A, "`stored` or `computed_here_from_stored_counts` (arithmetic with the rule of campaign 1; SOURCES.md, section 4)")
col("rho50_half", S, "rho_50 at the half horizon (1,000 periods for n_periods = 2,000), same neighbours")
col("rho50_half_code", S, "its code")
col("ladder_min", S, "lowest measured distance")
col("ladder_max", S, "highest measured distance")
col("n_rungs", S, "number of measured distances")
col("n_per_rung_min", S, "fewest neighbours at a distance")
col("n_per_rung_max", S, "most neighbours at a distance")
col("n_neighbours", A, "neighbours in the share curve (sum over the distances)")
col("complete", S, "test sets: 1 when every planned neighbour has a result; empty where campaign 1 stored no such flag")
col("tail", S, "round-4 test sets: flag `tail`")
col("recrossing", S, "round-4 test sets: flag `re-crossing`")
col("max_share_below_half_everywhere", A, "1 when no distance has a share of at least 1/2")
col("x_R", A, "log10(rho50 / P_R); empty when either is missing. Censored rho50 enter with their coded value: filter on `rho50_code`")
col("x_V", A, "log10(rho50 / P_V)")
col("x_r3", A, "log10(rho50 / r3_P)")
# provenance
for _k, _t in (("orbit", "masses, period, linear stability quantities"), ("labels", "the family's own labels"),
               ("rule", "the round-4 rule columns"), ("r3", "the round-3 candidate columns"),
               ("measure", "rho50, codes, ladder and counts")):
    col(f"src_{_k}", A, f"files of campaign 1 that hold {_t}: paths relative to `rf-influence-v1/`, joined by `;`")
    col(f"sha_{_k}", A, "SHA-256 of those files, same order")
COLNAMES = [c[0] for c in COLS]
COLSET = set(COLNAMES)

FAMILY = {  # set -> (family, group, supergroup, round, stage, c1_source)
    "A": ("opened", "G01_opened", "S1_opened", "3", "test", "round-3 test set A"),
    "devA": ("opened", "G01_opened", "S1_opened", "1-2", "development", "opening 1 (experiment 080), label v2 applied in experiment 100"),
    "D": ("case1", "G02_case1", "S5_hierarchical", "3", "test", "round-3 test set D"),
    "devD": ("case1", "G02_case1", "S5_hierarchical", "1-2", "development", "replication set R3 (experiment 090, ladder extended in 102)"),
    "devDp": ("case1", "G02_case1", "S5_hierarchical", "1-2", "development", "pilot1 of experiment 070"),
    "C2": ("case2", "G03_case2", "S2_case2", "3", "test", "round-3 test set C2"),
    "devC2": ("case2", "G03_case2", "S2_case2", "1-2", "development", "replication set R4 (experiment 090)"),
    "devC2p": ("case2", "G03_case2", "S2_case2", "1-2", "development", "pilot2 of experiment 070"),
    "devR2b": ("equal_mass", "G04_equal_mass", "S3_equal_mass", "1-2", "development", "replication set R2b (experiment 090)"),
    "L": ("lagrange", "G05_lagrange", "S4_lagrange", "3", "test", "round-3 test set L"),
    "devL": ("lagrange", "G05_lagrange", "S4_lagrange", "3", "development", "Lagrange development set (experiments 113 and 111)"),
    "K": ("lagrange", "G05_lagrange", "S4_lagrange", "4", "test", "round-4 control K"),
    "H": ("hier_retro", "G06_hier_retro", "S5_hierarchical", "3", "test", "round-3 test set H"),
    "devH": ("hier_retro", "G06_hier_retro", "S5_hierarchical", "3", "development", "hier114 development set (experiment 116)"),
    "U": ("hier_pro", "G07_hier_pro", "S5_hierarchical", "3", "test", "round-3 test set U"),
    "U4": ("hier_pro", "G07_hier_pro", "S5_hierarchical", "4", "test", "round-4 control U4"),
    "devUp": ("hier_pro", "G07_hier_pro", "S5_hierarchical", "3", "pilot", "blind pilot of hpro114 (experiment 114, prograde)"),
    "N2": ("quasi_satellite", "G08_quasi_satellite", "S6_quasi_satellite", "4", "test", "round-4 test set N2"),
    "pN2": ("quasi_satellite", "G08_quasi_satellite", "S6_quasi_satellite", "4", "pilot", "round-4 pilot of N2 (experiment 133)"),
    "N3": ("resonant", "G09_resonant", "S5_hierarchical", "4", "test", "round-4 test set N3"),
    "pN3": ("resonant", "G09_resonant", "S5_hierarchical", "4", "pilot", "round-4 pilot of N3 (experiment 133)"),
    "pN1": ("horseshoe", "G10_horseshoe", "S7_horseshoe", "4", "pilot", "round-4 gate orbits of N1 (experiment 133)"),
}
SET_ORDER = list(FAMILY)

ROWS = []
SHARES = []        # dict rows of dev_share_curves
HORIZ = []         # dict rows of dev_horizon
CHECKS = collections.OrderedDict()


def srcs(row, kind, rels):
    rels = [r for r in rels if r]
    old = row.get(f"src_{kind}")
    allr = (old.split(";") if old else []) + [r for r in rels if not old or r not in old.split(";")]
    row[f"src_{kind}"] = ";".join(allr)
    row[f"sha_{kind}"] = ";".join(_SOURCES[r] for r in allr)


def new_row(set_name, orbit_id):
    fam, grp, sup, rnd, stage, c1 = FAMILY[set_name]
    return {"uid": f"{set_name}|{orbit_id}", "set": set_name, "orbit_id": orbit_id, "family": fam, "family_group": grp,
            "family_supergroup": sup, "round": rnd, "stage": stage, "c1_source": c1, "in_855": 0}


def prep_fields(row, p):
    """Orbit quantities of a stored preparation row."""
    o = p.get("orb") or {}
    lab = p.get("label") or {}
    tw = p.get("twist") or {}
    m = o.get("masses") or p.get("masses")
    row["m1"], row["m2"], row["m3"] = (float(x) for x in m)
    row["T"] = o.get("period")
    row["relative_rotation"] = o.get("relative_rotation")
    row["energy"] = o.get("energy")
    am = o.get("angular_momentum")
    row["angular_momentum"] = am[0] if isinstance(am, list) and len(am) == 1 else (am if not isinstance(am, list) else None)
    row["ell"], row["u_scale"], row["d_min"], row["r_max"] = o.get("ell"), o.get("u"), o.get("d_min"), o.get("r_max")
    row["Tstar"] = o.get("scale_free_period")
    row["steps_per_period"] = o.get("steps_per_period")
    if lab:
        row["verdict_prep_state"] = lab.get("verdict")
        row["margin"] = lab.get("margin")
        row["mu"] = lab.get("lam_max")
        rho = lab.get("rho") or []
        if len(rho) >= 1:
            row["stab_index_1"], row["stab_index_1_im"] = rho[0]
        if len(rho) >= 2:
            row["stab_index_2"], row["stab_index_2_im"] = rho[1]
    else:
        row["verdict_prep_state"] = p.get("verdict_of_state_used") or p.get("verdict")
        row["margin"] = p.get("margin")
        row["mu"] = p.get("mu")
    row["twist_status"] = tw.get("status") or p.get("twist_status")
    if tw.get("omega"):
        row["omega_1"], row["omega_2"] = (float(x) for x in tw["omega"])
        row["sigma_1"], row["sigma_2"] = (int(x) for x in tw["sigma"])
        if tw.get("tau"):
            t = tw["tau"]
            row["tau_11"], row["tau_12"], row["tau_22"] = float(t[0][0]), float(t[0][1]), float(t[1][1])
        for a, b in (("action_unit", "action_unit"), ("det_tau_hat", "det_tau_hat"), ("tau_err_rel", "tau_err_rel"),
                     ("h2_max", "h2_max"), ("h3_max", "h3_max"), ("delta4", "delta4")):
            if tw.get(b) is not None:
                row[a] = tw[b]
    sc = p.get("scores") or {}
    for k in ("S1_resdist", "S2_twist_reach", "S3_nf_radius", "S4_combined", "S5_twist_cond"):
        if sc.get(k) is not None:
            row[k] = sc[k]


RULE_COLS = ["abstain_reason", "P_R", "P_V", "rho_geo", "rho_res", "E_perp", "cap", "rho_S2", "cap_binds_R", "cap_binds_V",
             "rho_geo_infinite", "rho_res_infinite", "definite_carrier_R", "carrier_R", "carrier_R_order", "carrier_R_class",
             "carrier_R_weight", "carrier_V", "carrier_V_order", "carrier_V_class", "carrier_V_weight", "ill_conditioned_R",
             "ill_conditioned_V", "conditioning_factor_R", "conditioning_factor_V", "P_R_share_045", "P_R_share_055",
             "P_V_share_045", "P_V_share_055", "E_perp_share_045", "E_perp_share_055", "weight_reaching_a_line_R",
             "weight_reaching_a_line_V", "n_lines_R", "n_lines_V", "n_lines_definite", "on_a_line", "kappa_1", "kappa_2",
             "kappa_exact", "eig_miss", "turning_points", "hull_vertices", "rank_ratio_min", "s_total", "P_R_cloud2",
             "P_V_cloud2", "rho_geo_cloud2", "rho_res_cloud2", "E_perp_cloud2"]
TEXT_RULE = {"abstain_reason", "carrier_R", "carrier_V", "carrier_R_class", "carrier_V_class"}
RADII = ("P_R", "P_V", "rho_geo", "rho_res", "rho_S2", "P_R_cloud2", "P_V_cloud2", "rho_geo_cloud2", "rho_res_cloud2",
         "P_R_second", "P_V_second", "P_R_own", "P_V_own")


def rule_fields(row, r, kind):
    """The round-4 rule columns from a stored table row r (dev_per_orbit.csv or orbit_table.csv)."""
    row["prediction_kind"] = kind
    for c in RULE_COLS:
        v = r.get(c)
        row[c] = (v if v not in (None, "") else None) if c in TEXT_RULE else num(v)
    if kind != "radius":
        for c in RADII:
            row[c] = None


def add_shares(row, measurement, horizon, triples, rel):
    """triples: (rho_index or None, rho, n, n_regular). Returns the sorted list."""
    tr = sorted(triples, key=lambda t: t[1])
    for j, (ri, rho, n, k) in enumerate(tr):
        SHARES.append({"uid": row["uid"], "set": row["set"], "orbit_id": row["orbit_id"], "measurement": measurement,
                       "horizon": int(horizon), "rho_index": ri if ri is not None else j, "rho": float(rho), "n": int(n),
                       "n_regular": int(k), "src": rel})
    return tr


def ladder_fields(row, tr):
    row["ladder_min"], row["ladder_max"], row["n_rungs"] = tr[0][1], tr[-1][1], len(tr)
    row["n_per_rung_min"], row["n_per_rung_max"] = min(t[2] for t in tr), max(t[2] for t in tr)
    row["n_neighbours"] = sum(t[2] for t in tr)
    row["max_share_below_half_everywhere"] = int(all(t[3] / t[2] < 0.5 for t in tr))


def counts_from_share(share, n, tol=1e-6):
    k = share * n
    assert abs(k - round(k)) < tol, (share, n)
    return int(round(k))


# --------------------------------------------------------------------------- the 855 (rule columns of rounds 1 to 3)

DEV855_REL = "results/132_round4_rule/dev_per_orbit.csv"


def load_855():
    rows = rcsv(DEV855_REL, "rule columns and stored rho50 of the 855 in-scope development orbits")
    assert len(rows) == 855
    return {r["key"]: r for r in rows}


def attach_855(row, d855, key):
    r = d855[key]
    row["key_855"], row["in_855"] = key, 1
    rule_fields(row, r, {"radius": "radius"}.get(r["status"], r["status"]))
    row["K"], row["m_1"], row["m_2"] = inum(r["K"]), inum(r["m_1"]), inum(r["m_2"])
    srcs(row, "rule", [DEV855_REL])
    return r


# --------------------------------------------------------------------------- round-3 test sets

R3_SETS = ("A", "D", "C2", "L", "H", "U")
R3_CAND = {"r3_P": "P", "r3_rho_geo": "rho_geo", "r3_E_perp": "E_perp", "r3_cap_E": "cap_E", "r3_PE_binds": "PE_binds",
           "r3_rho_S2": "rho_S2", "r3_rho_cov_c": "rho_cov_c", "r3_rho_self": "rho_self", "r3_aLb": "aLb",
           "r3_rho_geo_K1": "rho_geo_K1", "r3_rho_first_prim": "rho_first_prim", "r3_PN": "PN", "r3_PEN": "PEN", "r3_N3": "N3",
           "r3_cap_N": "cap_N", "r3_kappa_exact": "kappa_exact", "r3_L": "L", "r3_S2": "S2"}


def scope_from_table(row, r):
    for a, b in (("scope_twist_ok", "scope_twist_ok"), ("scope_off_line", "scope_off_line"),
                 ("scope_angle_margin", "scope_angle_margin"), ("scope_turns", "scope_turns"), ("in_scope", "in_scope")):
        row[a] = inum(r.get(b))


def load_round3(d855, checks):
    base = "results/110_round3_test/test_run"
    for s in R3_SETS:
        rel_t, rel_p, rel_c = f"{base}/{s}/orbit_table.csv", f"{base}/{s}/prep.jsonl", f"{base}/{s}/share_curves.csv"
        t = rcsv(rel_t, f"round-3 test set {s}: orbit quantities, round-3 candidates, measured radius")
        prep = {p["id"]: p for p in rjsonl(rel_p, f"round-3 test set {s}: preparation rows (orbit, label, twist)") if p.get("status") == "ok"}
        curves = collections.defaultdict(list)
        for c in rcsv(rel_c, f"round-3 test set {s}: share curves at 1,000, 2,000 (and 4,000, 8,000) periods"):
            curves[(c["orbit_id"], c["which"])].append(c)
        j = 0
        for r in t:
            row = new_row(s, r["orbit_id"])
            prep_fields(row, prep[r["orbit_id"]])
            grp = r["group"]
            row["role"] = {"in_scope": "in_scope", "linearly_unstable": "linearly_unstable",
                           "short_horizon": "out_of_scope_short_horizon"}[grp]
            row["verdict"] = r["verdict"]
            row["n_periods"] = inum(r["n_periods"])
            if num(r.get("mu")) is not None:
                row["mu"] = fnum(r["mu"])
            if num(r.get("margin_state_used")) is not None:
                row["margin"] = fnum(r["margin_state_used"])
            row["K"], row["m_1"], row["m_2"] = inum(r.get("K")), inum(r.get("m_1")), inum(r.get("m_2"))
            scope_from_table(row, r)
            row["_turns_stored"] = fnum(r.get("turns_min"))
            row["lab_stratum"] = r.get("stratum") or None
            for a, b in (("lab_beta", "beta"), ("lab_q", "q"), ("lab_e", "e"), ("lab_X", "X"), ("lab_q_in", "q_in"), ("lab_q_out", "q_out")):
                row[a] = fnum(r.get(b))
            if r["prediction_kind"] == "radius":
                for a, b in R3_CAND.items():
                    row[a] = fnum(r.get(b))
            row["rho50"], row["rho50_code"], row["rho50_origin"] = fnum(r["rho50_v2_final"]), inum(r["rho50_code_v2_final"]), "stored"
            row["rho50_half"], row["rho50_half_code"] = fnum(r["rho50_v2_half"]), inum(r["rho50_code_v2_half"])
            row["complete"] = inum(r["complete"])
            for which, hz in (("final", None), ("half", None), ("long", None), ("long_half", None)):
                cs = curves.get((r["orbit_id"], which))
                if not cs:
                    continue
                meas = "main" if which in ("final", "half") else "long"
                tr = add_shares(row, meas, int(cs[0]["horizon"]),
                                [(int(c["rho_index"]), float(c["rho"]), int(c["n"]), int(c["n_regular_v2"])) for c in cs], rel_c)
                if which == "final":
                    ladder_fields(row, tr)
                    v, cd = rho50_coded([x[1] for x in tr], [x[3] / x[2] for x in tr])
                    checks["rho50_recomputed_from_counts"].append((row["uid"], v, cd, row["rho50"], row["rho50_code"]))
            srcs(row, "orbit", [rel_p, rel_t])
            srcs(row, "labels", [rel_t])
            srcs(row, "r3", [rel_t])
            srcs(row, "measure", [rel_t, rel_c])
            if grp == "in_scope":
                d = attach_855(row, d855, "%s#%03d" % (s, j))
                j += 1
                checks["rho50_855"].append((row["uid"], row["rho50"], row["rho50_code"], float(d["rho50"]), int(d["code"])))
                checks["reg_855"].append((row["uid"], row.get("r3_P"), fnum(d["reg_P"]), row.get("r3_E_perp"), fnum(d["reg_E_perp"])))
            # the second measurement at 8,000 periods (D: 32 short-horizon orbits; U: 12 in-scope orbits)
            if inum(r.get("second_measurement")) == 1:
                h = {"uid": row["uid"], "set": s, "orbit_id": r["orbit_id"], "run": "round-3 test, second measurement",
                     "n_per_rung": 32, "rho50_main_2000": row["rho50"], "rho50_main_2000_code": row["rho50_code"],
                     "rho50_2000": fnum(r.get("rho50_v2_final_on_long_rungs")), "code_2000": inum(r.get("rho50_code_v2_final_on_long_rungs")),
                     "rho50_4000": fnum(r.get("rho50_v2_long_half")), "code_4000": inum(r.get("rho50_code_v2_long_half")),
                     "rho50_8000": fnum(r.get("rho50_v2_long")), "code_8000": inum(r.get("rho50_code_v2_long")),
                     "src": f"{rel_t};{rel_c}"}
                lc = sorted(curves[(r["orbit_id"], "long")], key=lambda c: float(c["rho"]))
                lh = {float(c["rho"]): c for c in curves[(r["orbit_id"], "long_half")]}
                fin = {float(c["rho"]): c for c in curves[(r["orbit_id"], "final")]}
                hlf = {float(c["rho"]): c for c in curves[(r["orbit_id"], "half")]}
                rungs = [float(c["rho"]) for c in lc]
                h["rungs"] = " ".join(repr(x) for x in rungs)
                h["n_rungs"] = len(rungs)
                h["n_total"] = sum(int(c["n"]) for c in lc)
                h["n_regular_8000"] = sum(int(c["n_regular_v2"]) for c in lc)
                h["n_regular_4000"] = sum(int(lh[x]["n_regular_v2"]) for x in rungs)
                h["n_regular_2000"] = sum(int(fin[x]["n_regular_v2"]) for x in rungs)
                h["n_regular_1000"] = sum(int(hlf[x]["n_regular_v2"]) for x in rungs)
                h["counts_2000_from"] = "main run on the same rungs (campaign 1 found the long runs' labels at 2,000 periods equal to the main runs' for set U; for set D no such count is stored)"
                HORIZ.append(h)
            ROWS.append(row)
        assert j == sum(1 for r in t if r["group"] == "in_scope")


# --------------------------------------------------------------------------- round-4 test sets

R4_SETS = ("K", "U4", "N2", "N3")


def load_round4(checks):
    base = "results/137_round4_test/test_run"
    for s in R4_SETS:
        rel_t, rel_p, rel_c = f"{base}/{s}/orbit_table.csv", f"{base}/{s}/prep.jsonl", f"{base}/{s}/share_curves.csv"
        rel_2, rel_pr = f"{base}/{s}/second_code.csv", f"{base}/{s}/predictions.csv"
        t = rcsv(rel_t, f"round-4 test set {s}: orbit quantities, both forms, labels, measured radius")
        pr = {r["orbit_id"]: r for r in rcsv(rel_pr, f"round-4 test set {s}: the sealed predictions (compared with orbit_table.csv)")}
        prep = {p["id"]: p for p in rjsonl(rel_p, f"round-4 test set {s}: preparation rows") if p.get("status") == "ok"}
        sec = {r["id"]: r for r in rcsv(rel_2, f"round-4 test set {s}: second code, radii with its own directions")}
        curves = collections.defaultdict(list)
        for c in rcsv(rel_c, f"round-4 test set {s}: share curves at 1,000 and 2,000 periods"):
            curves[(c["orbit_id"], c["which"])].append(c)
        ndiff = 0
        for r in t:
            oid = r["orbit_id"]
            for c in ("P_R", "P_V", "rho_geo", "rho_res", "E_perp", "cap", "m_in", "m_out", "eps_in", "beta", "X"):
                if c in r and r[c] != pr[oid].get(c):
                    ndiff += 1
            row = new_row(s, oid)
            prep_fields(row, prep[oid])
            row["role"] = {"deciding": "in_scope", "hierarchical_in_scope": "hierarchical_in_scope",
                           "linearly_unstable": "linearly_unstable"}[r["role"]]
            row["deciding_r4"] = inum(r["deciding"])
            row["horizon_list_r4"] = inum(r["horizon_list"])
            row["verdict"] = r["verdict"]
            row["n_periods"] = inum(r["n_periods"])
            if num(r.get("mu")) is not None:
                row["mu"] = fnum(r["mu"])
            if num(r.get("margin_state_used")) is not None:
                row["margin"] = fnum(r["margin_state_used"])
            row["K"], row["m_1"], row["m_2"] = inum(r.get("K")), inum(r.get("m_1")), inum(r.get("m_2"))
            scope_from_table(row, r)
            row["_turns_stored"] = fnum(r.get("turns_min"))
            for a, b in (("lab_beta", "beta"), ("lab_q", "q"), ("lab_e", "e"), ("lab_X", "X"), ("lab_q_in", "q_in"),
                         ("lab_q_out", "q_out"), ("lab_m_in", "m_in"), ("lab_m_out", "m_out"), ("lab_eps_in", "eps_in"),
                         ("lab_sign_out", "sign_out"), ("lab_side", "side"), ("lab_hierarchical", "hierarchical"),
                         ("lab_h_min_outer_over_inner", "h_min_outer_over_inner"),
                         ("lab_light_pair_turns_rot", "light_pair_turns_in_rotating_frame")):
                row[a] = num(r.get(b))
            row["lab_resonance"] = r.get("resonance") or None
            row["lab_closest_pair"] = r.get("closest_pair") or None
            rule_fields(row, r, r["prediction_kind"])
            if r["prediction_kind"] == "radius":
                row["P_R_second"], row["P_V_second"] = fnum(r.get("P_R_second")), fnum(r.get("P_V_second"))
                if oid in sec and sec[oid].get("status") == "radius":
                    row["P_R_own"], row["P_V_own"] = fnum(sec[oid].get("P_R_own")), fnum(sec[oid].get("P_V_own"))
                for c in ("large_displacement_R", "large_displacement_V", "level_shift_median_R", "level_shift_median_V"):
                    row[c] = num(r.get(c))
            row["rho50"], row["rho50_code"], row["rho50_origin"] = fnum(r["rho50_v2_final"]), inum(r["rho50_code_v2_final"]), "stored"
            row["rho50_half"], row["rho50_half_code"] = fnum(r["rho50_v2_half"]), inum(r["rho50_code_v2_half"])
            row["complete"], row["tail"], row["recrossing"] = inum(r["complete"]), inum(r["tail"]), inum(r["recrossing"])
            for which in ("final", "half"):
                cs = curves.get((oid, which))
                if not cs:
                    continue
                tr = add_shares(row, "main", int(cs[0]["horizon"]),
                                [(int(c["rho_index"]), float(c["rho"]), int(c["n"]), int(c["n_regular_v2"])) for c in cs], rel_c)
                if which == "final":
                    ladder_fields(row, tr)
                    v, cd = rho50_coded([x[1] for x in tr], [x[3] / x[2] for x in tr])
                    checks["rho50_recomputed_from_counts"].append((row["uid"], v, cd, row["rho50"], row["rho50_code"]))
            srcs(row, "orbit", [rel_p, rel_t])
            srcs(row, "labels", [rel_t])
            srcs(row, "rule", [rel_t, rel_pr, rel_2])
            srcs(row, "measure", [rel_t, rel_c])
            ROWS.append(row)
        checks["round4_orbit_table_vs_sealed_predictions_cells_that_differ"][s] = ndiff
        if s in ("N2", "N3"):
            load_r4_horizon(base, s, s, "round-4 test, horizon part")


def load_r4_horizon(base, folder, set_name, run, id_map=None):
    rel_h, rel_l = f"{base}/{folder}/horizon_table.csv", f"{base}/{folder}/share_curves_long.csv"
    long_c = collections.defaultdict(lambda: collections.defaultdict(list))
    for c in rcsv(rel_l, f"{run} ({folder}): counts per distance at 2,000 to 32,000 periods"):
        long_c[c["orbit_id"]][int(c["horizon"])].append(c)
    byuid = {r["uid"]: r for r in ROWS}
    for r in rcsv(rel_h, f"{run} ({folder}): rho_50 at each horizon"):
        oid = r["orbit_id"]
        uid = f"{set_name if id_map is None else id_map[oid]}|{oid}"
        main = byuid[uid]
        h = {"uid": uid, "set": main["set"], "orbit_id": oid, "run": run, "n_per_rung": 32,
             "rho50_main_2000": fnum(r["rho50_main"]), "rho50_main_2000_code": inum(r["code_main"]),
             "n_rungs": inum(r["n_rungs"]), "src": f"{rel_h};{rel_l}",
             "counts_2000_from": "the long runs read at 2,000 periods"}
        for hz in (2000, 4000, 8000, 16000, 32000):
            h[f"rho50_{hz}"], h[f"code_{hz}"] = fnum(r[f"rho50_{hz}"]), inum(r[f"rho50_code_{hz}"])
            cs = sorted(long_c[oid][hz], key=lambda c: float(c["rho"]))
            h[f"n_regular_{hz}"] = sum(int(c["n_regular_v2"]) for c in cs)
            add_shares(main, "long" if run.startswith("round-4 test") else "long_rehearsal", hz,
                       [(int(c["rho_index"]), float(c["rho"]), int(c["n"]), int(c["n_regular_v2"])) for c in cs], rel_l)
            if hz == 2000:
                h["n_total"] = sum(int(c["n"]) for c in cs)
                h["rungs"] = " ".join(repr(float(c["rho"])) for c in cs)
        HORIZ.append(h)


# --------------------------------------------------------------------------- round-4 pilots

def load_pilots(checks):
    base = "results/133_round4_pilot/pilot"
    fam = "results/131_round4_families"
    rel_lad = f"{base}/ladder_result.json"
    lad = rjson(rel_lad, "round-4 pilots: stored rho_50 of the 32 in-scope pilot orbits of N2 and N3")
    stored = {}
    for f in lad["families"]:
        for e in f.get("radii") or []:
            stored[e["id"]] = e
    for s in ("N1", "N2", "N3"):
        name = "p" + s
        rel_p, rel_n, rel_pl = f"{base}/{s}/prep.jsonl", f"{base}/{s}/neighbours.jsonl", f"{base}/{s}/plan.json"
        rel_lab, rel_rec = f"{fam}/labels/{s}_pilot_labels.jsonl", f"{fam}/lists/{s}_pilot_records.json"
        prep = rjsonl(rel_p, f"round-4 pilot {s}: preparation rows (orbit, verdict, margin, mu; no twist)")
        plan = rjson(rel_pl, f"round-4 pilot {s}: plan (ladder, neighbours per distance)")
        labs = {x["id"]: x for x in rjsonl(rel_lab, f"round-4 pilot {s}: stored linear stability quantities of the pilot list (angles, signs, K, m, scope, hierarchy)")}
        recs = {x["id"]: x for x in rjson(rel_rec, f"round-4 pilot {s}: generated records with the family's labels")["records"]}
        cnt = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0]))
        rhos = {}
        with open(src(rel_n, f"round-4 pilot {s}: neighbour records (label v2 word per neighbour at 1,000 and 2,000 periods, counted here)")) as fh:
            for line in fh:
                if not line.strip():
                    continue
                nb = json.loads(line)
                for hz in ("1000", "2000"):
                    c = cnt[(nb["orbit"], hz)][int(nb["rho_index"])]
                    c[0] += 1
                    c[1] += int((nb.get("label_a") or {}).get(hz) == "regular_near")
                rhos[int(nb["rho_index"])] = float(nb["rho"])
        for p in prep:
            oid = p["id"]
            row = new_row(name, oid)
            prep_fields(row, p)
            L, G = labs[oid], recs[oid]["given"]
            row["role"] = {"in_scope": "in_scope", "unstable": "linearly_unstable",
                           "hierarchical_in_scope": "hierarchical_in_scope"}[p["role"]]
            row["verdict"] = p["verdict"]
            row["n_periods"] = int(plan["plan"]["n_periods"])
            if L.get("omega"):
                row["omega_1"], row["omega_2"] = (float(x) for x in L["omega"])
                row["sigma_1"], row["sigma_2"] = (int(x) for x in L["sigma"])
                row["K"] = L.get("K")
                if L.get("m"):
                    row["m_1"], row["m_2"] = (int(x) for x in L["m"])
                row["tau_err_rel"] = L.get("tau_err_rel")
            sc = L.get("scope") or {}
            row["scope_twist_ok"] = None if sc.get("twist_ok") is None else int(sc["twist_ok"])
            row["scope_off_line"] = None if sc.get("on_a_line") is None else int(not sc["on_a_line"])
            row["scope_angle_margin"] = None if sc.get("away_from_0_and_half") is None else int(sc["away_from_0_and_half"])
            row["scope_turns"] = None if sc.get("enough_turns") is None else int(sc["enough_turns"])
            row["in_scope"] = None if sc.get("in_scope") is None else int(sc["in_scope"])
            if sc.get("turns"):
                row["_turns_stored"] = min(float(x) for x in sc["turns"])
            for a, b in (("lab_m_in", "m_in"), ("lab_m_out", "m_out"), ("lab_eps_in", "eps_in"), ("lab_sign_out", "sign_out"),
                         ("lab_side", "side"), ("lab_mu_in", "mu_in"), ("lab_mu_out", "mu_out"), ("lab_c", "c"), ("lab_delta", "delta")):
                row[a] = num(G.get(b))
            row["lab_resonance"] = G.get("resonance")
            hy = L.get("hierarchy") or {}
            if hy:
                row["lab_hierarchical"] = int(bool(hy.get("hierarchical")))
                row["lab_h_min_outer_over_inner"] = hy.get("h_min_outer_over_inner")
                row["lab_light_pair_turns_rot"] = hy.get("light_pair_turns_in_rotating_frame")
            for hz in ("1000", "2000"):
                c = cnt[(oid, hz)]
                tr = add_shares(row, "main", int(hz), [(i, rhos[i], c[i][0], c[i][1]) for i in sorted(c)], rel_n)
                v, cd = rho50_coded([x[1] for x in tr], [x[3] / x[2] for x in tr])
                if hz == "2000":
                    ladder_fields(row, tr)
                    row["rho50"], row["rho50_code"], row["rho50_origin"] = v, cd, "computed_here_from_stored_counts"
                    if oid in stored:
                        checks["pilot_rho50_vs_ladder_result"].append((row["uid"], v, cd, float(stored[oid]["rho_50"]), int(stored[oid]["code"])))
                        row["rho50"], row["rho50_code"], row["rho50_origin"] = float(stored[oid]["rho_50"]), int(stored[oid]["code"]), "stored"
                else:
                    row["rho50_half"], row["rho50_half_code"] = v, cd
            srcs(row, "orbit", [rel_p, rel_lab])
            srcs(row, "labels", [rel_rec, rel_lab])
            srcs(row, "measure", [rel_n, rel_pl] + ([rel_lad] if oid in stored else []))
            ROWS.append(row)


# --------------------------------------------------------------------------- catalogue development sets (rounds 1 and 2)

MASTER = {"opened": ("devA", "results/080_lockbox/liliao_large__nonhier135445"),
          "R3": ("devD", "results/090_replication/R3"),
          "R4": ("devC2", "results/090_replication/R4"),
          "pilot2": ("devC2p", "results/070_regular_pilot/liliao_large__roadmap_case2"),
          "pilot1": ("devDp", "results/070_regular_pilot/liliao_large__roadmap_case1"),
          "R2b": ("devR2b", "results/090_replication/R2b")}
GLOBAL_RUNGS = [1e-5, 3e-5, 1e-4, 3e-4, 1e-3, 3e-3, 1e-2, 3e-2, 1e-1]
ANGLE_MARGIN, MIN_TURNS = 0.003, 20.0


def load_master(d855, checks):
    rel_m = "results/104_dev_master/dev_orbits.csv"
    rel_s = "results/104_dev_master/dev_share_curves.parquet"
    rel_j = "results/106_refine_judge/predictions.csv"
    rel_r = "results/118_cap_judge/orbit_radii.csv"
    rel_o = "results/100_label_repair/label_v2_outcomes.csv"
    master = rcsv(rel_m, "catalogue development sets: the master table of the linearly stable orbits (orbit quantities, measured radius)")
    judge = rcsv(rel_j, "catalogue development sets: round-3 candidate radii, K and m")
    assert len(master) == 441 and all(a["orbit_id"] == b["orbit_id"] and a["set"] == b["set"] for a, b in zip(master, judge))
    radii = {(r["set"], r["id"]): r for r in rcsv(rel_r, "development sets: the round-3 primary PE, E_perp, N3 (experiment 118)")}
    sh = collections.defaultdict(list)
    for c in rparquet(rel_s, "catalogue development sets: share curves of the linearly stable orbits"):
        sh[(c["set"], c["orbit_id"])].append(c)
    outcomes = rcsv(rel_o, "catalogue development sets: label v2 outcomes per orbit, the linearly unstable ones included (share per distance, three decimals)")
    preps = {}
    for mset, (name, folder) in MASTER.items():
        preps[mset] = {p["id"]: p for p in rjsonl(f"{folder}/prep.jsonl", f"{name}: preparation rows (orbit, label, twist)") if p.get("status") == "ok"}
    counters = collections.Counter()
    for r, jd in zip(master, judge):
        mset = r["set"]
        if mset not in MASTER:
            continue                      # R2: the same orbits as R2b at shorter horizons (SOURCES.md)
        name, folder = MASTER[mset]
        rel_p = f"{folder}/prep.jsonl"
        row = new_row(name, r["orbit_id"])
        prep_fields(row, preps[mset][r["orbit_id"]])
        row["verdict"] = "stable"
        row["n_periods"] = inum(r["n_final"])
        row["mu"] = fnum(r["mu"])
        row["lab_stratum"] = r["stratum"]
        row["K"], row["m_1"], row["m_2"] = inum(jd["K"]), inum(jd["m_1"]), inum(jd["m_2"])
        o1, o2, N = float(r["omega_1"]), float(r["omega_2"]), float(r["n_final"])
        dist = min(abs(o1), abs(o1 - 0.5), abs(o1 - 1.0), abs(o2), abs(o2 - 0.5), abs(o2 - 1.0))
        turns = N * min(o1, 1 - o1, o2, 1 - o2)
        row["scope_twist_ok"] = int(r["twist_status"] == "ok")
        row["scope_off_line"] = 1
        row["scope_angle_margin"] = int(dist >= ANGLE_MARGIN)
        row["scope_turns"] = int(turns >= MIN_TURNS)
        row["in_scope"] = int(row["scope_twist_ok"] and row["scope_angle_margin"] and row["scope_turns"])
        row["role"] = ("in_scope" if row["in_scope"] else
                       "out_of_scope_short_horizon" if (row["scope_twist_ok"] and row["scope_angle_margin"]) else "out_of_scope_other")
        rr = radii.get((mset, r["orbit_id"]))
        for a, b in (("r3_rho_geo", "rho_geo"), ("r3_rho_S2", "rho_S2"), ("r3_rho_cov_c", "rho_cov_c"), ("r3_rho_self", "rho_self"),
                     ("r3_aLb", "aLb"), ("r3_rho_geo_K1", "rho_geo_K1"), ("r3_rho_first_prim", "rho_first_prim")):
            row[a] = fnum(jd.get(b))
        row["r3_L"], row["r3_S2"], row["r3_kappa_exact"] = fnum(r.get("L")), fnum(r.get("S2")), fnum(r.get("kappa_exact"))
        if rr:
            for a, b in (("r3_P", "PE"), ("r3_E_perp", "E_perp"), ("r3_cap_E", "cap_E"), ("r3_PN", "PN"), ("r3_PEN", "PEN"),
                         ("r3_N3", "N3"), ("r3_cap_N", "cap_N")):
                row[a] = fnum(rr.get(b))
            row["r3_PE_binds"] = int(fnum(rr["PE"]) < fnum(rr["rho_geo"]))
        row["rho50"], row["rho50_code"], row["rho50_origin"] = fnum(r["rho50_v2_final"]), inum(r["rho50_code_v2_final"]), "stored"
        row["rho50_half"], row["rho50_half_code"] = fnum(r["rho50_v2_half"]), inum(r["rho50_code_v2_half"])
        cs = sh[(mset, r["orbit_id"])]
        for which, hz in (("final", inum(r["n_final"])), ("half", inum(r["n_half"]))):
            tr = add_shares(row, "main", hz, [(int(c["rung"]), float(c["rho"]), int(c["n"]),
                                              counts_from_share(float(c[f"share_v2_{which}"]), int(c["n"]))) for c in cs], rel_s)
            if which == "final":
                ladder_fields(row, tr)
                v, cd = rho50_coded([x[1] for x in tr], [x[3] / x[2] for x in tr])
                checks["rho50_recomputed_from_counts"].append((row["uid"], v, cd, row["rho50"], row["rho50_code"]))
        srcs(row, "orbit", [rel_p, rel_m, rel_j])
        srcs(row, "labels", [rel_m])
        srcs(row, "r3", [rel_j, rel_m] + ([rel_r] if rr else []))
        srcs(row, "measure", [rel_m, rel_s])
        # the key of the 855: in-scope orbits in the order of the master table; for R2b only the 38
        # orbits that experiment 118 scored (r4_dev.py, st_lib.stand_in)
        if row["in_scope"] and mset != "pilot1" and (mset != "R2b" or rr):
            key = "%s#%03d" % (name, counters[name])
            counters[name] += 1
            d = attach_855(row, d855, key)
            checks["rho50_855"].append((row["uid"], row["rho50"], row["rho50_code"], float(d["rho50"]), int(d["code"])))
            checks["reg_855"].append((row["uid"], row.get("r3_P"), fnum(d["reg_P"]), row.get("r3_E_perp"), fnum(d["reg_E_perp"])))
        ROWS.append(row)
    checks["keys_855_per_set"].update(counters)
    # linearly unstable and undecided sampled orbits: label v2 outcomes of experiment 100
    for o in outcomes:
        key = (o["set"], o["verdict"])
        if key not in (("open", "unstable"), ("pilot2", "unstable"), ("pilot1", "undecided")):
            continue
        mset = {"open": "opened"}.get(o["set"], o["set"])
        name, folder = MASTER[mset]
        rel_p = f"{folder}/prep.jsonl"
        row = new_row(name, o["id"])
        prep_fields(row, preps[mset][o["id"]])
        row["verdict"] = o["verdict"]
        row["role"] = "linearly_unstable" if o["verdict"] == "unstable" else "undecided"
        row["n_periods"] = inum(o["n_final"])
        row["mu"] = fnum(o["mu"])
        row["margin"] = fnum(o["margin"]) if row.get("margin") is None else row["margin"]
        row["lab_stratum"] = o["stratum"]
        row["in_scope"] = 0
        v = [float(x) for x in o["share_by_rung"].split()]
        rungs = GLOBAL_RUNGS if len(v) == 9 else GLOBAL_RUNGS[2:7]
        assert len(v) == len(rungs)
        first = 0 if len(v) == 9 else 2
        tr = []
        for j, (rho, share) in enumerate(zip(rungs, v)):
            n = 64 if (mset == "opened" and first + j == 2) else 32
            tr.append((first + j, rho, n, counts_from_share(share, n, tol=0.04)))
        tr = add_shares(row, "main", inum(o["n_final"]), tr, rel_o)
        ladder_fields(row, tr)
        row["rho50"], row["rho50_code"] = rho50_coded([x[1] for x in tr], [x[3] / x[2] for x in tr])
        row["rho50_origin"] = "computed_here_from_stored_counts"
        srcs(row, "orbit", [rel_p, rel_o])
        srcs(row, "labels", [rel_o])
        srcs(row, "measure", [rel_o])
        ROWS.append(row)


# --------------------------------------------------------------------------- generated development sets of round 3

def load_lagrange_dev(d855, checks):
    rel_t = "results/113_lagrange_dev/dev_orbit_table.csv"
    rel_c = "results/113_lagrange_dev/dev_share_curves.csv"
    rel_r = "results/118_cap_judge/orbit_radii.csv"
    rel_c118 = "results/118_cap_judge/lagrange_share_curves.csv"
    t = rcsv(rel_t, "devL: orbit table of the Lagrange development set (labels, linear stability, candidates, measured radius)")
    radii = {r["id"]: r for r in rcsv(rel_r, "development sets: the round-3 primary PE, E_perp, N3 (experiment 118)") if r["set"] == "lagrange_all"}
    prep = {}
    for rel in ("results/113_lagrange_dev/dev_prep.jsonl", "results/111_lagrange_rehearsal/pilot_prep.jsonl"):
        for p in rjsonl(rel, "devL: preparation rows"):
            if p.get("status") == "ok":
                prep[p["id"]] = (p, rel)
    curves = collections.defaultdict(list)
    for c in rcsv(rel_c, "devL: share curves at 1,000 and 2,000 periods (counts)"):
        curves[(c["id"], int(c["horizon"]))].append(c)
    c118 = collections.defaultdict(dict)
    for c in rcsv(rel_c118, "devL: share curves as experiment 118 wrote them (compared with those of experiment 113)"):
        c118[c["id"]][float(c["rho"])] = c
    j = 0
    ndiff = 0
    for r in t:
        oid = r["id"]
        row = new_row("devL", oid)
        p, rel_p = prep[oid]
        prep_fields(row, p)
        if oid.startswith("lag111"):
            row["c1_source"] = "Lagrange pilot orbits of experiment 111, with the share curves that experiment 113 stores for them (32 neighbours on 13 distances, 16 on 4)"
        stable = r["verdict"] == "stable"
        row["verdict"] = r["verdict"]
        row["role"] = "in_scope" if stable else "linearly_unstable"
        row["in_scope"] = int(stable)
        row["n_periods"] = 2000
        row["mu"] = fnum(r["mu"])
        row["lab_beta"], row["lab_q"], row["lab_e"] = fnum(r["beta"]), fnum(r["q"]), fnum(r["e"])
        row["K"] = inum(r.get("K"))
        rr = radii.get(oid)
        if stable:
            for a, b in (("r3_rho_geo", "rho_geo"), ("r3_rho_S2", "rho_S2"), ("r3_rho_cov_c", "rho_cov_c"), ("r3_rho_self", "rho_self"),
                         ("r3_rho_first_prim", "rho_geo_no_fraction"), ("r3_L", "L"), ("r3_S2", "S2"), ("r3_kappa_exact", "kappa_exact")):
                row[a] = fnum(r.get(b))
            for a, b in (("r3_P", "PE"), ("r3_E_perp", "E_perp"), ("r3_cap_E", "cap_E"), ("r3_PN", "PN"), ("r3_PEN", "PEN"),
                         ("r3_N3", "N3"), ("r3_cap_N", "cap_N")):
                row[a] = fnum(rr.get(b))
            row["r3_PE_binds"] = int(fnum(rr["PE"]) < fnum(rr["rho_geo"]))
            row["rho50"], row["rho50_code"] = fnum(rr["rho50"]), inum(rr["code"])
        else:
            row["rho50"], row["rho50_code"] = fnum(r["rho50"]), inum(r["code"])
        row["rho50_origin"] = "stored"
        row["rho50_half"], row["rho50_half_code"] = fnum(r["rho50_1000"]), inum(r["code_1000"])
        for hz in (2000, 1000):
            cs = curves[(oid, hz)]
            tr = add_shares(row, "main", hz, [(int(c["rho_index"]), float(c["rho"]), int(c["n"]), int(c["regular_near"])) for c in cs], rel_c)
            if hz == 2000:
                ladder_fields(row, tr)
                v, cd = rho50_coded([x[1] for x in tr], [x[3] / x[2] for x in tr])
                checks["rho50_recomputed_from_counts"].append((row["uid"], v, cd, row["rho50"], row["rho50_code"]))
                if stable:
                    for x in tr:
                        c = c118[oid].get(x[1])
                        if c is None or int(c["n"]) != x[2] or counts_from_share(float(c["share"]), int(c["n"])) != x[3]:
                            ndiff += 1
        srcs(row, "orbit", [rel_p, rel_t])
        srcs(row, "labels", [rel_t])
        if stable:
            srcs(row, "r3", [rel_t, rel_r])
        srcs(row, "measure", [rel_t, rel_c] + ([rel_r, rel_c118] if stable else []))
        if stable:
            d = attach_855(row, d855, "devL#%03d" % j)
            j += 1
            checks["rho50_855"].append((row["uid"], row["rho50"], row["rho50_code"], float(d["rho50"]), int(d["code"])))
            checks["reg_855"].append((row["uid"], row.get("r3_P"), fnum(d["reg_P"]), row.get("r3_E_perp"), fnum(d["reg_E_perp"])))
        ROWS.append(row)
    checks["keys_855_per_set"]["devL"] = j
    checks["devL_share_cells_that_differ_between_experiments_113_and_118"] = ndiff
    # horizon runs of experiments 113 (32 neighbours) and 111 (16 neighbours), to 8,000 periods
    for rel, run in (("results/113_lagrange_dev/dev_horizon.json", "development, experiment 113"),
                     ("results/111_lagrange_rehearsal/pilot_horizon.json", "development, experiment 111 (pilot)")):
        json_horizon(rel, run, "devL")


def json_horizon(rel, run, set_name):
    h = rjson(rel, f"{run}: rho_50 and shares at 2,000, 4,000 and 8,000 periods")
    byuid = {r["uid"]: r for r in ROWS}
    n = int(h["n_neighbours"])
    for e in h["orbits"]:
        uid = f"{set_name}|{e['id']}"
        main = byuid[uid]
        rungs = e.get("rung_distances") or (e.get("rungs") if e.get("rungs") and isinstance(e["rungs"][0], float) else None) or h.get("rungs") or h.get("ladder")
        rungs = [float(x) for x in rungs]
        out = {"uid": uid, "set": set_name, "orbit_id": e["id"], "run": run, "n_per_rung": n,
               "rho50_main_2000": main.get("rho50"), "rho50_main_2000_code": main.get("rho50_code"),
               "rungs": " ".join(repr(x) for x in rungs), "n_rungs": len(rungs), "n_total": n * len(rungs), "src": rel,
               "counts_2000_from": "the long runs read at 2,000 periods"}
        for hz in (2000, 4000, 8000):
            out[f"rho50_{hz}"], out[f"code_{hz}"] = e.get(f"rho50_{hz}"), e.get(f"code_{hz}")
            ks = [counts_from_share(float(s), n) for s in e[f"share_{hz}"]]
            assert len(ks) == len(rungs), (rel, e["id"])
            out[f"n_regular_{hz}"] = sum(ks)
            add_shares(main, "long", hz, [(None, rho, n, k) for rho, k in zip(rungs, ks)], rel)
        HORIZ.append(out)


def load_hier_dev(d855, checks):
    rel_t = "results/116_hier_dev/dev_orbit_table.csv"
    rel_c = "results/116_hier_dev/dev_share_curves.csv"
    rel_p = "results/116_hier_dev/dev_prep.jsonl"
    rel_r = "results/118_cap_judge/orbit_radii.csv"
    t = rcsv(rel_t, "devH: orbit table of the hier114 development set")
    radii = {r["id"]: r for r in rcsv(rel_r, "development sets: the round-3 primary PE, E_perp, N3 (experiment 118)") if r["set"] == "hier114"}
    prep = {p["id"]: p for p in rjsonl(rel_p, "devH: preparation rows") if p.get("status") == "ok"}
    curves = collections.defaultdict(list)
    for c in rcsv(rel_c, "devH: share curves at 1,000 and 2,000 periods"):
        curves[c["id"]].append(c)
    j = 0
    for r in t:
        oid = r["id"]
        row = new_row("devH", oid)
        p = prep[oid]
        prep_fields(row, p)
        stable = r["verdict"] == "stable"
        row["verdict"] = r["verdict"]
        row["role"] = "in_scope" if stable else "linearly_unstable"
        row["in_scope"] = int(stable)
        row["n_periods"] = 2000
        row["mu"] = fnum(r["mu"])
        row["lab_X"], row["lab_q_in"], row["lab_q_out"], row["lab_origin"] = fnum(r["X"]), fnum(r["q_in"]), fnum(r["q_out"]), r["origin"]
        row["K"] = inum(r.get("K"))
        if p.get("m"):
            row["m_1"], row["m_2"] = (int(x) for x in p["m"])
        rr = radii.get(oid)
        if stable:
            for a, b in (("r3_rho_geo", "rho_geo"), ("r3_rho_S2", "rho_S2"), ("r3_rho_cov_c", "rho_cov_c"), ("r3_rho_self", "rho_self"),
                         ("r3_rho_first_prim", "rho_geo_no_fraction"), ("r3_kappa_exact", "kappa_exact")):
                row[a] = fnum(r.get(b))
            for a, b in (("r3_P", "PE"), ("r3_E_perp", "E_perp"), ("r3_cap_E", "cap_E"), ("r3_PN", "PN"), ("r3_PEN", "PEN"),
                         ("r3_N3", "N3"), ("r3_cap_N", "cap_N")):
                row[a] = fnum(rr.get(b))
            row["r3_PE_binds"] = int(fnum(rr["PE"]) < fnum(rr["rho_geo"]))
            row["rho50"], row["rho50_code"] = fnum(rr["rho50"]), inum(rr["code"])
        else:
            row["rho50"], row["rho50_code"] = fnum(r["rho50"]), inum(r["code"])
        row["rho50_origin"] = "stored"
        row["rho50_half"], row["rho50_half_code"] = fnum(r["rho50_1000"]), inum(r["code_1000"])
        cs = curves[oid]
        tr = add_shares(row, "main", 2000, [(int(c["rho_index"]), float(c["rho"]), int(c["n"]), int(c["regular_near"])) for c in cs], rel_c)
        add_shares(row, "main", 1000, [(int(c["rho_index"]), float(c["rho"]), int(c["n"]),
                                        counts_from_share(float(c["share_1000"]), int(c["n"]))) for c in cs], rel_c)
        ladder_fields(row, tr)
        v, cd = rho50_coded([x[1] for x in tr], [x[3] / x[2] for x in tr])
        checks["rho50_recomputed_from_counts"].append((row["uid"], v, cd, row["rho50"], row["rho50_code"]))
        srcs(row, "orbit", [rel_p, rel_t])
        srcs(row, "labels", [rel_t])
        if stable:
            srcs(row, "r3", [rel_t, rel_r])
        srcs(row, "measure", [rel_t, rel_c] + ([rel_r] if stable else []))
        if stable:
            d = attach_855(row, d855, "devH#%03d" % j)
            j += 1
            checks["rho50_855"].append((row["uid"], row["rho50"], row["rho50_code"], float(d["rho50"]), int(d["code"])))
            checks["reg_855"].append((row["uid"], row.get("r3_P"), fnum(d["reg_P"]), row.get("r3_E_perp"), fnum(d["reg_E_perp"])))
        ROWS.append(row)
    checks["keys_855_per_set"]["devH"] = j
    json_horizon("results/116_hier_dev/dev_horizon.json", "development, experiment 116", "devH")


def load_pilots_114(checks):
    """The two blind pilots of experiment 114 (16 neighbours per distance, three ladders in stages).
    hpro114-P*: six orbits that are in no other set (set devUp). hier114-P*: six orbits that
    experiment 116 measured again with 32 neighbours as part of its development set (rows of
    devH with lab_origin `pilot`); their pilot curves are kept as extra measurements of those
    rows and give no row of their own."""
    byuid = {r["uid"]: r for r in ROWS}
    for name, folder, fine in (("devH", "results/114_unseen_family", "eighth"), ("devUp", "results/114_unseen_family/prograde", "fine")):
        rel_t, rel_p, rel_c = f"{folder}/pilot_orbits.csv", f"{folder}/pilot_prep.jsonl", f"{folder}/pilot_share_curves.csv"
        t = rcsv(rel_t, f"pilot of experiment 114 ({folder.split('/')[-1]}): orbit table (labels, angles, rho_50 per ladder stage)")
        curves = collections.defaultdict(list)
        for c in rcsv(rel_c, f"pilot of experiment 114 ({folder.split('/')[-1]}): share curves, one ladder per stage, 16 neighbours"):
            curves[(c["orbit"], c["stage"])].append(c)
        if name == "devUp":
            prep = {p["id"]: p for p in rjsonl(rel_p, "devUp: preparation rows") if p.get("status") == "ok"}
        for r in t:
            oid = r["id"]
            if name == "devH":
                row = byuid[f"devH|{oid}"]
                assert row["lab_origin"] == "pilot"
                tag = "pilot114"
            else:
                row = new_row(name, oid)
                p = prep[oid]
                prep_fields(row, p)
                stable = r["verdict"] == "stable"
                row["verdict"] = r["verdict"]
                row["role"] = "in_scope" if (stable and inum(r["in_scope"]) == 1) else ("linearly_unstable" if not stable else "out_of_scope_other")
                row["in_scope"] = inum(r["in_scope"])
                row["n_periods"] = 2000
                row["mu"] = fnum(r["mu"])
                row["lab_X"], row["lab_q_in"], row["lab_q_out"] = fnum(r["X"]), fnum(r["q_in"]), fnum(r["q_out"])
                row["K"] = p.get("K")
                if p.get("m"):
                    row["m_1"], row["m_2"] = (int(x) for x in p["m"])
                row["rho50"], row["rho50_code"], row["rho50_origin"] = fnum(r[f"rho_50_{fine}"]), inum(r[f"rho_50_code_{fine}"]), "stored"
                row["rho50_half"] = fnum(r[f"rho_50_at_1000_periods_{fine}"])
                tag = "main"
            for (o2, stage), cs in sorted(curves.items()):
                if o2 != oid:
                    continue
                tr = add_shares(row, f"{tag}:{stage}", 2000, [(None, float(c["rho"]), int(c["n"]), int(c["regular_near"])) for c in cs], rel_c)
                add_shares(row, f"{tag}:{stage}", 1000, [(None, float(c["rho"]), int(c["n"]),
                                                         counts_from_share(float(c["share_1000"]), int(c["n"]))) for c in cs], rel_c)
                v, cd = rho50_coded([x[1] for x in tr], [x[3] / x[2] for x in tr])
                suffix = {"eighth": "eighth", "fine": "fine", "half": "half", "quarter": "quarter"}[stage]
                checks["rho50_recomputed_from_counts"].append((f"{row['uid']} pilot stage {stage}", v, cd, fnum(r[f"rho_50_{suffix}"]), inum(r[f"rho_50_code_{suffix}"])))
                if name == "devUp" and stage == fine:
                    ladder_fields(row, tr)
            if name == "devUp":
                srcs(row, "orbit", [rel_p, rel_t])
                srcs(row, "labels", [rel_t])
                srcs(row, "measure", [rel_t, rel_c])
                ROWS.append(row)
        json_horizon(f"{folder}/pilot_horizon.json", f"development, experiment 114 (pilot of {'hier114' if name == 'devH' else 'hpro114'}, 16 neighbours)", name)


# --------------------------------------------------------------------------- the development horizon run of round 4 (16 orbits)

def load_dev_horizon_130(checks):
    rel = "results/130_round4_design/horizon/long_orbits.csv"
    byuid = {r["uid"]: r for r in ROWS}
    ids = {}
    for s in R3_SETS:
        t = rcsv(f"results/110_round3_test/test_run/{s}/orbit_table.csv", f"round-3 test set {s}: orbit quantities, round-3 candidates, measured radius")
        ids[s] = [r["orbit_id"] for r in t]
    bad = 0
    for r in rcsv(rel, "the development horizon run of experiment 130: 16 in-scope orbits of the round-3 sets to 32,000 periods"):
        s, k = r["set"], int(r["row"])
        oid = ids[s][k - 1]                       # data row of the frozen orbit_table.csv, counted from 1
        uid = f"{s}|{oid}"
        main = byuid[uid]
        rungs = [float(x) for x in r["rung_distances"].split()]
        h = {"uid": uid, "set": s, "orbit_id": oid, "run": "development, experiment 130 (round-4 design)", "n_per_rung": 32,
             "rho50_main_2000": main["rho50"], "rho50_main_2000_code": main["rho50_code"],
             "rungs": " ".join(repr(x) for x in rungs), "n_rungs": len(rungs), "n_total": 32 * len(rungs), "src": rel,
             "counts_2000_from": "the long runs read at 2,000 periods"}
        for hz in (1000, 2000, 4000, 8000, 16000, 32000):
            h[f"rho50_{hz}"], h[f"code_{hz}"] = fnum(r[f"rho50_{hz}"]), inum(r[f"code_{hz}"])
            ks = [counts_from_share(float(x), 32, tol=0.02) for x in r[f"shares_{hz}"].split()]
            assert sum(ks) == int(r[f"n_regular_{hz}"]), (uid, hz)
            h[f"n_regular_{hz}"] = sum(ks)
            add_shares(main, "long", hz, [(None, rho, 32, k2) for rho, k2 in zip(rungs, ks)], rel)
        if main["role"] != "in_scope" or abs(math.log10(h["rho50_2000"] / main["rho50"])) > 1e-9:
            bad += 1
        HORIZ.append(h)
    checks["horizon_130_orbits_whose_rho50_at_2000_differs_from_the_main_table"] = bad


def load_rehearsal_horizon(checks):
    """Four orbits of sets H and U followed to 32,000 periods in the rehearsal of the round-4
    pipeline on development orbits (the main records of that rehearsal are the stored round-3
    records and add nothing)."""
    base = "results/137_round4_test/rehearsal_dev"
    load_r4_horizon(base, "N2dev", "H", "rehearsal of the round-4 pipeline on development orbits")
    load_r4_horizon(base, "N3dev", "U", "rehearsal of the round-4 pipeline on development orbits")


# --------------------------------------------------------------------------- derived columns, checks, writing

def derive(row):
    ms = sorted([row["m1"], row["m2"], row["m3"]])
    tot = sum(ms)
    row["m_total"] = tot
    row["light_share"], row["mid_share"], row["heavy_share"] = ms[0] / tot, ms[1] / tot, ms[2] / tot
    row["linearly_stable"] = int(row["verdict"] == "stable")
    if row.get("omega_1") is not None:
        o1, o2 = row["omega_1"], row["omega_2"]
        row["angle_min"] = min(o1, 1 - o1, o2, 1 - o2)
        row["angle_distance_min"] = min(abs(o1), abs(o1 - 0.5), abs(o1 - 1.0), abs(o2), abs(o2 - 0.5), abs(o2 - 1.0))
        row["turns_min"] = row["n_periods"] * row["angle_min"]
        row["turns_min_2000"] = 2000 * row["angle_min"]
        row["krein_signs"] = "equal" if row["sigma_1"] * row["sigma_2"] > 0 else "opposite"
    if row.get("cap_binds_R") is not None:
        row["binding_R"] = "cap" if row["cap_binds_R"] else "rho_geo"
        row["binding_V"] = "cap" if row["cap_binds_V"] else "rho_res"
    for x, p in (("x_R", "P_R"), ("x_V", "P_V"), ("x_r3", "r3_P")):
        if row.get("rho50") and row.get(p) and row[p] > 0 and math.isfinite(row[p]):
            row[x] = math.log10(row["rho50"] / row[p])


def fmt(v):
    if v is None:
        return ""
    if isinstance(v, bool):
        return str(int(v))
    if isinstance(v, float):
        if math.isnan(v):
            return ""
        if math.isinf(v):
            return "inf" if v > 0 else "-inf"
        return repr(v)
    return str(v)


def write_csv(path, names, rows):
    with open(path, "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(names)
        for r in rows:
            w.writerow([fmt(r.get(c)) for c in names])


SHARE_COLS = ["uid", "set", "orbit_id", "measurement", "horizon", "rho_index", "rho", "n", "n_regular", "src"]
HORIZ_COLS = (["uid", "set", "orbit_id", "run", "n_per_rung", "n_rungs", "rungs", "n_total", "rho50_main_2000", "rho50_main_2000_code"]
              + [f"{a}_{h}" for h in (1000, 2000, 4000, 8000, 16000, 32000) for a in ("rho50", "code", "n_regular")]
              + ["dlog_2000_8000", "dlog_2000_32000", "counts_2000_from", "src"])


def med(xs):
    return statistics.median(xs)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    checks = collections.defaultdict(list)
    checks["keys_855_per_set"] = collections.Counter()
    checks["round4_orbit_table_vs_sealed_predictions_cells_that_differ"] = {}
    d855 = load_855()
    load_round3(d855, checks)
    load_round4(checks)
    load_pilots(checks)
    load_master(d855, checks)
    load_lagrange_dev(d855, checks)
    load_hier_dev(d855, checks)
    load_pilots_114(checks)
    load_dev_horizon_130(checks)
    load_rehearsal_horizon(checks)

    turn_bad = turn_n = 0
    for row in ROWS:
        derive(row)
        ts = row.pop("_turns_stored", None)
        if ts is not None and row.get("turns_min") is not None:
            turn_n += 1
            if abs(ts - row["turns_min"]) > 1e-6 * max(1.0, abs(ts)):
                turn_bad += 1
        extra = set(row) - COLSET
        assert not extra, extra
    order = {s: i for i, s in enumerate(SET_ORDER)}
    idx = {id(r): i for i, r in enumerate(ROWS)}
    ROWS.sort(key=lambda r: (order[r["set"]], idx[id(r)]))
    uids = [r["uid"] for r in ROWS]
    pos = {u: i for i, u in enumerate(uids)}
    SHARES.sort(key=lambda r: (pos[r["uid"]], r["measurement"], r["horizon"], r["rho"]))
    for h in HORIZ:
        for a, b in (("dlog_2000_8000", 8000), ("dlog_2000_32000", 32000)):
            if h.get(f"rho50_{b}") and h.get("rho50_2000") and h.get(f"code_{b}") == 0 and h.get("code_2000") == 0:
                h[a] = math.log10(h[f"rho50_{b}"] / h["rho50_2000"])
    HORIZ.sort(key=lambda r: (pos[r["uid"]], r["run"]))

    write_csv(OUT / "dev_orbits.csv", COLNAMES, ROWS)
    write_csv(OUT / "dev_share_curves.csv", SHARE_COLS, SHARES)
    write_csv(OUT / "dev_horizon.csv", HORIZ_COLS, HORIZ)

    # ------------------------------------------------------------------ checks
    C = collections.OrderedDict()
    C["what_this_is"] = "checks of the development table of campaign 2 (development data of campaign 1; no test result)"
    per_set = collections.OrderedDict()
    for s in SET_ORDER:
        rs = [r for r in ROWS if r["set"] == s]
        per_set[s] = collections.OrderedDict(
            [("rows", len(rs))] + sorted(collections.Counter(r["role"] for r in rs).items()) + [("in_855", sum(r["in_855"] for r in rs))])
    C["rows_per_set"] = per_set
    C["rows_total"] = len(ROWS)
    C["duplicate_uids"] = len(uids) - len(set(uids))
    C["orbit_ids_in_more_than_one_set"] = sorted(k for k, v in collections.Counter(r["orbit_id"] for r in ROWS).items() if v > 1)
    C["in_855_total"] = sum(r["in_855"] for r in ROWS)
    C["in_855_per_set"] = collections.OrderedDict((s, sum(r["in_855"] for r in ROWS if r["set"] == s)) for s in SET_ORDER if any(r["in_855"] for r in ROWS if r["set"] == s))
    exp855 = {"A": 128, "D": 96, "C2": 96, "L": 64, "H": 64, "U": 64, "devA": 117, "devD": 26, "devC2": 42, "devC2p": 13, "devR2b": 37, "devL": 55, "devH": 53}
    C["in_855_per_set_equals_r4_dev_py"] = C["in_855_per_set"] == exp855
    C["keys_855_all_used_once"] = sorted(r["key_855"] for r in ROWS if r.get("key_855")) == sorted(d855)
    d = checks["rho50_855"]
    C["rho50_855_against_dev_per_orbit"] = {
        "compared": len(d), "largest_relative_difference": max(abs(a / c - 1) for _, a, b, c, e in d),
        "codes_that_differ": sum(1 for _, a, b, c, e in d if b != e)}
    d = [(u, a, b, c, e) for u, a, b, c, e in checks["reg_855"] if a is not None and b is not None]
    C["round3_primary_of_the_855_against_reg_P_of_dev_per_orbit"] = {
        "compared": len(d), "largest_relative_difference_P": max(abs(a / b - 1) for _, a, b, c, e in d),
        "largest_relative_difference_E_perp": max(abs(c / e - 1) for _, a, b, c, e in d if c and e)}
    d = checks["rho50_recomputed_from_counts"]
    bad = [(u, v, cd, s0, c0) for u, v, cd, s0, c0 in d if cd != c0 or abs(v / s0 - 1) > 1e-9]
    C["rho50_recomputed_from_the_share_counts_against_the_stored_value"] = {
        "compared": len(d), "differ": len(bad), "the_rows_that_differ": [list(b) for b in bad[:40]],
        "largest_relative_difference": max(abs(v / s0 - 1) for u, v, cd, s0, c0 in d)}
    d = checks["pilot_rho50_vs_ladder_result"]
    C["round4_pilot_rho50_recomputed_against_ladder_result_json"] = {
        "compared": len(d), "largest_relative_difference": max(abs(a / c - 1) for _, a, b, c, e in d),
        "codes_that_differ": sum(1 for _, a, b, c, e in d if b != e)}
    C["stored_turns_min_against_n_periods_x_angle_min"] = {"compared": turn_n, "differ_by_more_than_1e-6_relative": turn_bad}
    C["round4_orbit_table_vs_sealed_predictions_cells_that_differ"] = checks["round4_orbit_table_vs_sealed_predictions_cells_that_differ"]
    C["devL_share_cells_that_differ_between_experiments_113_and_118"] = checks["devL_share_cells_that_differ_between_experiments_113_and_118"]
    C["horizon_130_orbits_whose_rho50_at_2000_differs_from_the_main_table"] = checks["horizon_130_orbits_whose_rho50_at_2000_differs_from_the_main_table"]
    exp_counts = {"round-4 test": {"K": 40, "U4": 40, "N2": 84, "N3": 80}, "round-4 pilots": {"pN1": 2, "pN2": 20, "pN3": 18},
                  "round-3 test": {"A": 208, "D": 128, "C2": 96, "L": 80, "H": 65, "U": 80}}
    C["row_counts_against_campaign_1"] = collections.OrderedDict(
        (k, {"expected": v, "found": {s: per_set[s]["rows"] for s in v}, "equal": all(per_set[s]["rows"] == n for s, n in v.items())})
        for k, v in exp_counts.items())
    C["linearly_unstable_rows_of_rounds_1_to_3"] = {
        "found": sum(1 for r in ROWS if r["role"] == "linearly_unstable" and r["round"] in ("1-2", "3")),
        "expected_from_S9_and_PROTOCOL_ROUND4": 446}
    medians = collections.OrderedDict()
    log42 = {"N2": (0.264, 0.278), "N3": (0.229, 0.244), "K": (-0.097, 0.015)}
    for s in R4_SETS:
        rs = [r for r in ROWS if r["set"] == s and r.get("deciding_r4") == 1]
        mR, mV = med([r["x_R"] for r in rs]), med([r["x_V"] for r in rs])
        e = {"deciding_orbits": len(rs), "median_x_R": mR, "median_x_V": mV,
             "cap_is_the_predicted_radius_R": sum(r["cap_binds_R"] for r in rs), "cap_is_the_predicted_radius_V": sum(r["cap_binds_V"] for r in rs),
             "rho50_codes": dict(sorted(collections.Counter(r["rho50_code"] for r in rs).items()))}
        ls = sorted(math.log10(r["rho50"]) for r in rs)
        e["log10_rho50_16_to_84_percent_range_by_linear_interpolation"] = _pct(ls, 84) - _pct(ls, 16)
        if s in log42:
            e["logbook_entry_42"] = {"median_x_R": log42[s][0], "median_x_V": log42[s][1]}
            e["equal_to_three_decimals"] = (round(mR, 3) == log42[s][0] and round(mV, 3) == log42[s][1])
        medians[s] = e
    C["round4_medians_of_the_deciding_orbits"] = medians
    hz = [h for h in HORIZ if h["run"] == "round-4 test, horizon part"]
    dl = [math.log10(h["rho50_32000"] / h["rho50_2000"]) for h in hz]
    C["round4_horizon_part"] = {
        "orbits": len(hz), "median_change_dex_2000_to_32000": med(dl),
        "smaller_equal_larger": [sum(1 for x in dl if x < 0), sum(1 for x in dl if x == 0), sum(1 for x in dl if x > 0)],
        "net_loss_2000_to_8000": sum(h["n_regular_2000"] - h["n_regular_8000"] for h in hz),
        "net_loss_8000_to_32000": sum(h["n_regular_8000"] - h["n_regular_32000"] for h in hz),
        "logbook_entry_42": {"median": -0.014, "smaller_equal_larger": [31, 16, 1], "net_losses": [88, 54]}}
    hz = [h for h in HORIZ if h["run"].startswith("development, experiment 130")]
    dl = [math.log10(h["rho50_32000"] / h["rho50_2000"]) for h in hz]
    C["development_horizon_run_of_experiment_130"] = {
        "orbits": len(hz), "median_change_dex_2000_to_32000": med(dl),
        "smaller_equal_larger": [sum(1 for x in dl if x < 0), sum(1 for x in dl if x == 0), sum(1 for x in dl if x > 0)],
        "net_loss_2000_to_8000": sum(h["n_regular_2000"] - h["n_regular_8000"] for h in hz),
        "net_loss_8000_to_32000": sum(h["n_regular_8000"] - h["n_regular_32000"] for h in hz),
        "logbook_entry_25_and_S8": {"median": -0.017, "smaller_equal_larger": [13, 3, 0], "net_losses": [45, 28]}}
    C["horizon_rows_per_run"] = dict(sorted(collections.Counter(h["run"] for h in HORIZ).items()))
    C["share_curve_rows"] = len(SHARES)
    C["share_curve_rows_per_measurement_and_horizon"] = {f"{k[0]} @ {k[1]}": v for k, v in sorted(collections.Counter((r["measurement"].split(":")[0], r["horizon"]) for r in SHARES).items())}
    C["n_periods_per_set_other_than_2000"] = {s: dict(sorted(collections.Counter(r["n_periods"] for r in ROWS if r["set"] == s).items()))
                                              for s in SET_ORDER if any(r["n_periods"] != 2000 for r in ROWS if r["set"] == s)}
    C["verdict_differs_from_the_preparation_row"] = dict(sorted(collections.Counter(
        f"{r['set']}: table {r['verdict']}, preparation row {r.get('verdict_prep_state')}" for r in ROWS
        if r.get("verdict_prep_state") and r["verdict"] != r["verdict_prep_state"]).items()))
    grp = collections.OrderedDict()
    for g in sorted({r["family_group"] for r in ROWS}):
        rs = [r for r in ROWS if r["family_group"] == g]
        grp[g] = collections.OrderedDict([
            ("supergroup", rs[0]["family_supergroup"]), ("sets", [s for s in SET_ORDER if any(r["set"] == s for r in rs)]),
            ("rows", len(rs)), ("in_scope_incl_hierarchical", sum(1 for r in rs if r["role"] in ("in_scope", "hierarchical_in_scope"))),
            ("in_scope_with_P_R_and_rho50_inside_the_ladder_at_2000_periods",
             sum(1 for r in rs if r["role"] in ("in_scope", "hierarchical_in_scope") and r.get("P_R") and r["rho50_code"] == 0 and r["n_periods"] == 2000)),
            ("linearly_unstable", sum(1 for r in rs if r["role"] == "linearly_unstable")),
            ("out_of_scope_or_undecided", sum(1 for r in rs if r["role"].startswith("out_of_scope") or r["role"] == "undecided"))])
    C["family_groups"] = grp
    # fill matrix
    fill = collections.OrderedDict()
    for name, _, _ in COLS:
        fill[name] = collections.OrderedDict((s, sum(1 for r in ROWS if r["set"] == s and r.get(name) is not None)) for s in SET_ORDER)
    empty_whole = collections.OrderedDict((name, [s for s in SET_ORDER if fill[name][s] == 0]) for name, _, _ in COLS)
    C["columns_empty_for_whole_sets"] = collections.OrderedDict((k, v) for k, v in empty_whole.items() if v)
    C["sources_hashed"] = len(_SOURCES)

    write_columns_md(fill, per_set)
    write_sources_md(C)
    (HERE / "checks.json").write_text(json.dumps(C, indent=1) + "\n")
    lines = []
    for f in ("dev_orbits.csv", "dev_share_curves.csv", "dev_horizon.csv", "COLUMNS.md", "SOURCES.md"):
        lines.append(f"{hashlib.sha256((OUT / f).read_bytes()).hexdigest()}  {f}")
    lines.append(f"{hashlib.sha256((HERE / 'build_table.py').read_bytes()).hexdigest()}  ../../experiments/001_dev_table/build_table.py")
    lines.append(f"{hashlib.sha256((HERE / 'checks.json').read_bytes()).hexdigest()}  ../../experiments/001_dev_table/checks.json")
    (OUT / "SHA256.txt").write_text("\n".join(lines) + "\n")
    print(json.dumps({k: C[k] for k in ("rows_total", "duplicate_uids", "in_855_total", "in_855_per_set_equals_r4_dev_py",
                                        "keys_855_all_used_once", "rho50_855_against_dev_per_orbit", "row_counts_against_campaign_1",
                                        "linearly_unstable_rows_of_rounds_1_to_3", "sources_hashed", "share_curve_rows")}, indent=1))
    print(json.dumps(C["round4_medians_of_the_deciding_orbits"], indent=1))
    print("\n".join(lines))


def _pct(sorted_vals, q):
    k = (len(sorted_vals) - 1) * q / 100.0
    f = int(math.floor(k))
    c = min(f + 1, len(sorted_vals) - 1)
    return sorted_vals[f] + (sorted_vals[c] - sorted_vals[f]) * (k - f)


def write_columns_md(fill, per_set):
    L = []
    L.append("# Columns of the development table of campaign 2")
    L.append("")
    L.append("*Written by `experiments/001_dev_table/build_table.py`; do not edit by hand. DEVELOPMENT DATA: every orbit was measured in campaign 1, and nothing found on these tables is a test result. An empty cell means that campaign 1 stored no such value for the row; nothing was computed to fill it.*")
    L.append("")
    L.append("Origin `stored`: copied from a file of campaign 1 (numbers are written with the shortest text that gives the same double). Origin `arithmetic`: formed here from stored columns by the arithmetic the text names, or a name or recode given here.")
    L.append("")
    L.append("## 1. `dev_orbits.csv`: one row per measured orbit of a set")
    L.append("")
    L.append("| Column | Origin | Meaning | Rows filled, of %d |" % len(ROWS))
    L.append("|---|---|---|---|")
    for name, origin, text in COLS:
        L.append(f"| `{name}` | {origin} | {text} | {sum(fill[name].values())} |")
    L.append("")
    L.append("## 2. Columns that are empty for whole sets")
    L.append("")
    L.append("Rows filled per set (a dot: none). Sets in the order of the table; the header gives the number of rows of the set.")
    L.append("")
    L.append("| Column | " + " | ".join(f"{s} ({per_set[s]['rows']})" for s in SET_ORDER) + " |")
    L.append("|---|" + "---|" * len(SET_ORDER))
    for name, origin, text in COLS:
        if all(fill[name][s] == per_set[s]["rows"] for s in SET_ORDER):
            continue
        L.append(f"| `{name}` | " + " | ".join(("." if fill[name][s] == 0 else str(fill[name][s])) for s in SET_ORDER) + " |")
    L.append("")
    L.append("Read with these rules of the sources in mind:")
    L.append("")
    L.append("- The round-4 rule columns (`P_R` to `E_perp_cloud2`) exist for the 855 in-scope development orbits of rounds 1 to 3 and for the in-scope orbits of the round-4 test sets. They do not exist for any pilot orbit (pN1, pN2, pN3, devUp, devDp), for any linearly unstable orbit, or for the linearly stable orbits out of scope of the development sets.")
    L.append("- Stability angles, Krein signs and the twist matrix exist for linearly stable orbits with a twist calculation only. For the round-4 pilots (pN1, pN2, pN3) the angles, signs, K and m are stored and the twist matrix is not.")
    L.append("- The round-3 candidates (`r3_*`) exist for linearly stable orbits of rounds 1 to 3; `r3_P`, `r3_E_perp` and the capped readings exist for the orbits that experiment 118 scored (not for devDp, and for 38 of the 101 rows of devR2b). They do not exist for round 4.")
    L.append("- `rho50_half` is not stored for the linearly unstable and undecided orbits of devA, devC2p and devDp (their stored share curves have the final horizon only).")
    L.append("")
    L.append("## 3. `dev_share_curves.csv`: one row per orbit, measurement, horizon and distance")
    L.append("")
    L.append("| Column | Meaning |")
    L.append("|---|---|")
    for n, t in (("uid, set, orbit_id", "as in `dev_orbits.csv`"),
                 ("measurement", "`main`: the measurement behind `rho50` (for devUp `main:<stage>`, one ladder per stage of the pilot of experiment 114; `rho50` is that of the finest stage); `pilot114:<stage>`: the earlier 16-neighbour pilot curves of the six orbits hier114-P* of devH, which are not the measurement behind their `rho50`; `long`: the same neighbours followed beyond 2,000 periods on planned distances only; `long_rehearsal`: the long runs of the rehearsal of the round-4 pipeline on four orbits of sets H and U"),
                 ("horizon", "periods at which the label is read"),
                 ("rho_index", "index of the distance in the ladder of the source (position in the sorted list where the source stores none)"),
                 ("rho", "distance"),
                 ("n", "neighbours sampled at the distance"),
                 ("n_regular", "neighbours regular over `horizon` periods under label v2 (`regular_near` of `experiments/100_label_repair/label_v2.py` of campaign 1). Stored as a count where the source has counts; where the source stores a share (the master table; the label v2 outcomes of experiment 100, three decimals; the JSON horizon files; `long_orbits.csv`, three decimals) the count is share x n, rounded, and the build stops if a product is not a whole number within the tolerance"),
                 ("src", "file of campaign 1; its SHA-256 is in `SOURCES.md`")):
        L.append(f"| `{n}` | {t} |")
    L.append("")
    L.append("## 4. `dev_horizon.csv`: one row per orbit and long run")
    L.append("")
    L.append("| Column | Meaning |")
    L.append("|---|---|")
    for n, t in (("uid, set, orbit_id", "as in `dev_orbits.csv`"),
                 ("run", "which long run of campaign 1"),
                 ("n_per_rung", "neighbours per distance of the long run"),
                 ("n_rungs, rungs", "the planned distances of the long run (a part of the ladder around the fall of the share)"),
                 ("n_total", "neighbours of the long run"),
                 ("rho50_main_2000, rho50_main_2000_code", "rho_50 of the main measurement on the whole ladder (`dev_orbits.csv`)"),
                 ("rho50_<h>, code_<h>", "rho_50 read on the planned distances at h periods, stored; empty where the run was not read at h"),
                 ("n_regular_<h>", "regular neighbours on the planned distances at h periods (sum of the counts of `dev_share_curves.csv`)"),
                 ("dlog_2000_8000, dlog_2000_32000", "arithmetic: log10(rho50_h / rho50_2000) when both codes are 0"),
                 ("counts_2000_from", "where the counts at 2,000 periods come from"),
                 ("src", "files of campaign 1")):
        L.append(f"| `{n}` | {t} |")
    L.append("")
    (OUT / "COLUMNS.md").write_text("\n".join(L) + "\n")


def write_sources_md(C):
    text = (HERE / "SOURCES_TEMPLATE.md").read_text()
    L = ["| File (relative to `rf-influence-v1/`) | SHA-256 | Used for |", "|---|---|---|"]
    for rel in sorted(_SOURCES):
        L.append(f"| `{rel}` | `{_SOURCES[rel]}` | {'; '.join(sorted(_USED_FOR[rel]))} |")
    rows = ["| Set | Rows | Roles | Of the 855 |", "|---|---|---|---|"]
    for s, e in C["rows_per_set"].items():
        roles = ", ".join(f"{k} {v}" for k, v in e.items() if k not in ("rows", "in_855"))
        rows.append(f"| {s} | {e['rows']} | {roles} | {e['in_855']} |")
    grp = ["| Group | Supergroup | Sets | Rows | In scope (hierarchical members of N2 included) | In scope with P_R, rho_50 inside the ladder, 2,000 periods | Linearly unstable | Out of scope or undecided |", "|---|---|---|---|---|---|---|---|"]
    for g, e in C["family_groups"].items():
        grp.append(f"| {g} | {e['supergroup']} | {', '.join(e['sets'])} | {e['rows']} | {e['in_scope_incl_hierarchical']} | {e['in_scope_with_P_R_and_rho50_inside_the_ladder_at_2000_periods']} | {e['linearly_unstable']} | {e['out_of_scope_or_undecided']} |")
    text = text.replace("{{SOURCE_TABLE}}", "\n".join(L)).replace("{{ROWS_TABLE}}", "\n".join(rows)).replace("{{GROUP_TABLE}}", "\n".join(grp))
    text = text.replace("{{N_SOURCES}}", str(len(_SOURCES))).replace("{{N_ROWS}}", str(C["rows_total"]))
    (OUT / "SOURCES.md").write_text(text)


if __name__ == "__main__":
    main()

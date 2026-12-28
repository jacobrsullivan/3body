"""Round 3: the analysis script (statistics, bar verdicts, report tables).

STATUS: written in the DEVELOPMENT PHASE of round 3 and tested on development orbits only. It
becomes binding when the round-3 manifest lists its checksum. The statistics, bars and rules it
implements are written out in PROTOCOL_ROUND3.md section 7 and, with their reasons, in
notes/13_round3_statistics.md. Version 2.1 (26 December 2026) holds the repairs made after three
adversarial reviews (notes/15_round3_review_response.md); where the note of the statistics and
this file differ, the protocol and this file hold (the note carries a dated list of the changes).
Version 2.2 (the same day) holds the changes made after the last check before the freeze
(notes/17_prefreeze_response.md): the pattern "catalogue families only" needs "not met" on L, H
and U; the printed rule says "at least half of a cloud"; the bars on "P minus C0" are decided on
one quotient of whole numbers; with a config of phase "test" the script asks whether the round-3
manifest holds before it reads or writes anything. No bar, threshold or statistic was changed.

What it does. For one test set (A, D, C2, L, H or U) it takes
  orbits   one row per orbit: identity, scope flags, strata, one predicted radius per candidate;
  shares   one row per (orbit, rung): number of neighbours and number of regular neighbours
           under label v2 at the horizon of the set;
and computes every registered statistic, the verdict of every deciding bar, bootstrap intervals
with a fixed seed, and the tables of the report, as JSON and Markdown. It integrates nothing,
reads no catalogue, and never sets or reads RFI_UNSEAL_LOCKBOX except to refuse to run when it
is set. It uses numpy and pandas only.

Terms (defined in full in notes/13_round3_statistics.md, section 1)
  linearly stable   verdict of labeller A for displacements in the plane
  in scope          linearly stable and the scope condition of the protocol holds (computed from
                    the orbit alone before any neighbour run; this script reads the flag)
  rung, ladder      one measured distance rho; the list of rungs of a set
  share             regular neighbours / sampled neighbours at a rung (label v2)
  rho_50            smallest distance at which the share falls through 1/2, interpolated in log rho
                    between two consecutive measured rungs; code 0 inside the ladder; code -1
                    below it (value = smallest rung / 3); code +1 above it (largest rung x 3)
  near pair         an (orbit, rung) pair with |log10(rung / rho_50)| <= 0.5 (coded value used)
  x                 log10(rho_50 / predicted radius), for orbits with code 0; x > 0: too strict
  P                 the primary: PE = min(rho_geo, 1.41 / E_perp)
                    (results/118_cap_judge/frozen_candidates_v2.md, sections 3, 5 and 13)
  C1                comparator rho_S2 (no tuned number)
  comparator C2     rho_geo without the cap (not to be confused with test set C2)
  C0                one radius for every orbit of the set, refitted on the scored sample (and
                    again inside every resample)
  C3                one radius for every orbit of the set, fixed from development data before
                    the freeze (REGISTERED[set]["c3"])
  stratum           a group of in-scope orbits defined before any neighbour run (band of the
                    nominal period ratio X, band of the mass parameter beta, flag "large
                    displacement"); reported beside the deciding statistics, never deciding

Interface
  analyse(orbits, shares, set_name, shares_long=None, n_boot=N_BOOT) -> dict
  write_report(result, out_dir) -> (json path, markdown path)
  from_pipeline(orbit_table, share_curves) -> (orbits, shares, shares_long)
  conclude({set: verdict}) -> the sentence of the overall conclusion for that pattern of outcomes
  command line, as stage 3b of experiments/110_round3_test/r3_run.py (run from the campaign folder):
      .env/bin/python experiments/110_round3_test/r3_analyse.py --config <config> --set <set>
  on two table files:
      .env/bin/python experiments/110_round3_test/r3_analyse.py --set A --orbits <file> --shares <file> --out <folder>
  the overall conclusion from the reports of the six sets:
      .env/bin/python experiments/110_round3_test/r3_analyse.py --conclude --config <config>

Column names expected (aliases in ALIASES are accepted and renamed):
  orbits: orbit, linearly_stable (bool), in_scope (bool), short_horizon_only (bool, optional),
          PE (or rho_geo and E_perp, from which PE is then computed here), rho_geo, rho_S2, any
          of the reported candidates; m1, m2 (or the cell coordinates registered for the set);
          the strata X_band, beta_band, large_displacement (empty where not applicable);
          optional verdict, rho50, rho50_code (cross-checked)
  shares: orbit, rho (the distance of the rung), n, n_regular
  From the pipeline (orbit_table.csv, share_curves.csv; read through from_pipeline): orbit_id,
  verdict "stable" / "unstable", in_scope, out_of_scope_only_turns, P and PE (compared), primary,
  P_abstains (P then has no value here), C3 (used, and compared with REGISTERED[set]["c3"]),
  E_perp (PE is compared with min(rho_geo, 1.41 / E_perp)), stratum_X_band, stratum_beta_band,
  large_displacement, X_nominal, beta, rho50_v2_final; which = "final" / "long", n_regular_v2.

Not in this file: the selection of orbits, the scope flags, the strata and every predicted
radius are computed by the pipeline before any neighbour run. This script computes no radius
except, as a fallback and as a check, PE from the two columns rho_geo and E_perp.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import pathlib
import re
import sys

if os.environ.get("RFI_UNSEAL_LOCKBOX"):
    raise SystemExit("REFUSED: RFI_UNSEAL_LOCKBOX is set. The round-3 analysis never unseals.")

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

# --------------------------------------------------------------------------------------------
# registered numbers
# --------------------------------------------------------------------------------------------
VERSION = "r3_analyse 2.2"
SEED = 20261231                     # bootstrap and permutation seed (sequence [SEED, stream])
N_BOOT = 10000                      # bootstrap replicates
N_PERM = 2000                       # permutations of the predictions inside the set
INTERVAL = (2.5, 97.5)              # every interval is a 95 % percentile interval
NEAR_HALF_DECADE = 0.5              # a near pair lies within this many decades of rho_50
CENSOR_FACTOR = 3.0                 # coded value of a radius outside the ladder
CELLS_PER_SIDE = 4                  # mass cells: 4 x 4 cells of equal count
REF_TOLERANCE_DEX = 0.05            # the reference distance must be a rung to this tolerance
C_E = 1.41                          # constant of the excursion cap (tuned on 24 Lagrange orbits)

PRIMARY = "PE"                      # P = min(rho_geo, 1.41 / E_perp)
COMPARATOR = "rho_S2"               # C1
UNCAPPED = "rho_geo"                # comparator C2: rho_geo without the cap
SINGLE = "C0"                       # one radius for every orbit, refitted on the scored sample
FIXED = "C3"                        # one radius for every orbit, fixed from development data
# secondary readings, reported with no bar when the orbit table supplies the column
REPORTED = ["PN", "PEN", "rho_cov_c", "rho_cov_c_PE", "rho_self", "aLb", "rho_geo_dense", "PE_dense",
            "rho_geo_K1", "rho_first_prim", "NN"]
NEAREST = "NN"                      # the measured radius of the nearest measured development orbit (sets A, D, C2)
LABELS = {"PE": "P = min(rho_geo, 1.41 / E_perp)", "rho_S2": "C1 (rho_S2)", "rho_geo": "comparator C2 (rho_geo without the cap)",
          "C0": "C0 (one refitted radius)", "C3": "C3 (one radius fixed from development data)",
          "PN": "PN = min(rho_geo, 5.12 x N3)", "PEN": "the smaller of both caps",
          "rho_cov_c": "rho_cov x 0.637", "rho_cov_c_PE": "rho_cov x 0.637 with the cap 1.41 / E_perp",
          "rho_self": "rho_self", "aLb": "a L^b", "rho_geo_dense": "rho_geo, dense cloud of 512 directions",
          "PE_dense": "P, dense cloud of 512 directions", "rho_geo_K1": "rho_geo, every record one circuit",
          "rho_first_prim": "rho_geo, no fraction",
          "NN": "NN (the measured radius of the nearest development orbit of the reference table of this comparator; uses the two masses only)"}
NN_NEAR, NN_FAR = "near (at most 10 grid steps)", "far (more than 10 grid steps)"
# strata of the catalogue sets that say how close an orbit lies to a measured development orbit
NN_STRATUM = {"what": "distance in the mass plane to the nearest development orbit of the reference table of comparator NN",
              "expected": {NN_NEAR: None, NN_FAR: None}}

# Per set: the deciding bars (role "level": the size of the radius; role "second": something a
# rule with no knowledge of the single orbit cannot meet), the reference distance of the
# orbit-level reading, the limits below which the set is uninformative, the coordinates of the
# mass cells, the strata with the values expected in advance, and C3.
# Sources of every number: notes/13_round3_statistics.md, sections 3 to 7;
# results/112_round3_stats/passmarks.md, passmarks_v2.md, strata_expected.json.
# C3 ("c3"): the median measured rho_50 (a radius outside the ladder at its coded value) of all
# linearly stable development orbits of the family, as results/110_round3_test/sets/C3_radii.json
# holds it; the pipeline writes the same number into the column C3 of the predictions, and the
# analysis uses that column and compares it with the number here.
X_EDGES_H = [1.0, 1.5, 2.5, 4.0, 8.0]
X_EDGES_U = [3.0, 4.0, 5.5, 7.0, 9.0]
BETA_BAND = [0.08, 0.12]
REGISTERED = {
    "A": {
        "title": "fresh sample of the opened family liliao_large/nonhier135445",
        "kind": "in-family",
        "reference_rho": 1e-3, "reported_rhos": [3e-4, 3e-3],
        "bars": [
            {"id": "A1", "role": "second", "statistic": "diff_P_C0", "op": ">=", "value": 0.10,
             "words": "share of near pairs right of P minus that of one refitted radius at least +0.10"},
            {"id": "A2", "role": "level", "statistic": "abs_median_x_P", "op": "<=", "value": 0.10,
             "words": "abs(median x) of P at most 0.10"},
        ],
        "orbit_level_bar": {"id": "A3", "role": "orbit-level", "statistic": "ba_ref_P", "op": ">=", "value": 0.88,
                            "words": "balanced accuracy of the orbit-level outcome at rho = 1e-3 at least 0.88"},
        "min_in_scope": 90, "min_class": 20,
        "cell_coords": ["m1", "m2"], "c3": 0.001316074012952492,
        "has_negative_controls": True,
        # reported beside the bars (no expectation registered): the band of the stored stability margin
        # from which the list was drawn (st2: margin from 1e-4 to 1e-3, the band next to measured orbits),
        # and the distance to the nearest measured development orbit
        "strata": {"stratum": {"what": "band of the stability margin stored by opening 1 (st2: 1e-4 to 1e-3; st3: 1e-3 to 1e-2; st4: above 1e-2)",
                               "expected": {"st2": None, "st3": None, "st4": None}},
                   "NN_band": NN_STRATUM},
        "without_stratum": {"column": "stratum", "level": "st2"},
    },
    "D": {
        "title": "fresh orbits of liliao_large/roadmap_case1",
        "kind": "transfer of the numbers to a catalogue family seen in development",
        "reference_rho": 0.1, "reported_rhos": [0.056, 0.178],
        "bars": [
            {"id": "D1", "role": "level", "statistic": "abs_median_x_P", "op": "<=", "value": 0.15,
             "words": "abs(median x) of P at most 0.15"},
            {"id": "D2", "role": "second", "statistic": "half_width_x_P", "op": "<=", "value": 0.14,
             "words": "half width of x of P at most 0.14"},
            # added 26 December 2026 (review finding statistics-1): for any single radius the ratio is 1,
            # so that no rule without knowledge of the single orbit can meet this bar
            {"id": "D3", "role": "second", "statistic": "ratio_half_width_x_P_to_radii", "op": "<=", "value": 0.80,
             "words": "half width of x of P at most 0.80 times the half width of log10 rho_50 of the same orbits"},
        ],
        "orbit_level_bar": None,
        "min_in_scope": 64, "min_class": 20,
        "cell_coords": ["m1", "m2"], "c3": 0.13341664064126332,
        "has_negative_controls": False,
        "horizon": {"main": 2000, "long": 8000, "min_pairs": 20},
        "strata": {"NN_band": NN_STRATUM},
    },
    "C2": {
        "title": "fresh orbits of liliao_large/roadmap_case2",
        "kind": "transfer of the numbers to a catalogue family seen in development",
        "reference_rho": 3e-3, "reported_rhos": [1e-3, 1e-2],
        "bars": [
            {"id": "C2-1", "role": "level", "statistic": "abs_median_x_P", "op": "<=", "value": 0.20,
             "words": "abs(median x) of P at most 0.20"},
            {"id": "C2-2", "role": "second", "statistic": "diff_P_C0", "op": ">=", "value": 0.03,
             "words": "share of near pairs right of P minus that of one refitted radius at least +0.03"},
        ],
        "orbit_level_bar": None,
        "min_in_scope": 64, "min_class": 20,
        "cell_coords": ["m1", "m2"], "c3": 0.002408224685280692,
        "has_negative_controls": False,
        "strata": {"NN_band": NN_STRATUM},
    },
    "L": {
        "title": "elliptic Lagrange solutions (a generated family seen in development)",
        "kind": "fresh orbits of a generated family seen in development; the cap constant was tuned on this family",
        # two rungs, because one distance is fragile here (results/118_cap_judge/verdict.md, section 8.2)
        "reference_rho": 3.16e-3, "reported_rhos": [5.62e-3, 1.78e-3],
        "bars": [
            {"id": "L1", "role": "level", "statistic": "abs_median_x_P", "op": "<=", "value": 0.20,
             "words": "abs(median x) of P at most 0.20"},
            {"id": "L2", "role": "second", "statistic": "diff_P_C0", "op": ">=", "value": 0.03,
             "words": "share of near pairs right of P minus that of one refitted radius at least +0.03"},
        ],
        "orbit_level_bar": None,
        "min_in_scope": 40, "min_class": 15,
        "cell_coords": [["beta", "e"], ["beta", "q"], ["m1", "m2"]], "c3": 0.0038959562960614804,
        "has_negative_controls": True,
        # expected in advance: median x of P on the Lagrange development orbits of the band (12 and 43 orbits)
        "strata": {"beta_band": {"what": "band of the mass parameter beta", "source_column": "beta", "edges": BETA_BAND,
                                 "expected": {"0.08 to 0.12": {"median_x": 0.47, "development_orbits": 12},
                                              "rest": {"median_x": -0.08, "development_orbits": 43}}}},
    },
    "H": {
        "title": "retrograde hierarchical family hier114 (a generated family seen in development; it contains roadmap_case1)",
        "kind": "fresh orbits of a generated family seen in development; the size of the radius along the period ratio X only",
        "reference_rho": 0.133, "reported_rhos": [0.1, 0.178],
        "bars": [
            {"id": "H1", "role": "level", "statistic": "abs_median_x_P", "op": "<=", "value": 0.25,
             "words": "abs(median x) of P at most 0.25"},
        ],
        "orbit_level_bar": None,
        "min_in_scope": 40, "min_class": 15,
        "cell_coords": [["X", "q_in"], ["X", "m2"], ["m1", "m2"]], "c3": 0.12834240872314703,
        "has_negative_controls": True,
        "large_displacement_qualifier": 0.25,
        "x_law": {"column": "X", "band_column": "X_band"},
        # expected in advance: median x of P on the hier114 development orbits of the band (9, 11, 15, 18 orbits; 26 and 27)
        "strata": {"X_band": {"what": "band of the nominal period ratio X", "source_column": "X", "edges": X_EDGES_H,
                              "expected": {"1 to 1.5": {"median_x": 0.19, "development_orbits": 9}, "1.5 to 2.5": {"median_x": -0.12, "development_orbits": 11},
                                           "2.5 to 4": {"median_x": -0.09, "development_orbits": 15}, "4 to 8": {"median_x": -0.22, "development_orbits": 18}}},
                   "large_displacement": {"what": "median level shift of the draws at the rung nearest P above 0.05",
                                          "expected": {"yes": {"median_x": -0.22, "development_orbits": 26}, "no": {"median_x": 0.12, "development_orbits": 27}}}},
    },
    "U": {
        "title": "prograde hierarchical family hpro114 (the family not seen in development)",
        "kind": "transfer of form and numbers to a family not seen in development",
        # no distance can be fixed in advance without the outcomes of this family: the orbit-level
        # reading is taken at the rung nearest the median measured radius and is reported only
        "reference_rho": "rung nearest the median measured radius", "reported_rhos": [],
        "bars": [
            {"id": "U1", "role": "level", "statistic": "abs_median_x_P", "op": "<=", "value": 0.30,
             "words": "abs(median x) of P at most 0.30"},
            {"id": "U2", "role": "second", "statistic": "diff_P_C0", "op": ">=", "value": 0.03,
             "words": "share of near pairs right of P minus that of one refitted radius at least +0.03"},
        ],
        "orbit_level_bar": None,
        "level_only_outcome": True,
        "min_in_scope": 40, "min_class": 15,
        "min_inside_ladder": 30,
        "min_spread_for_second_bar": 0.5,
        "top_rung_rule": {"share_above": 0.1, "max_share_of_orbits": 0.1},
        "second_measurement": {"main": 2000, "long": 8000, "planned_orbits": 12, "min_scored": 8, "max_abs_median_change": 0.1},
        "cell_coords": [["X", "q_in"], ["X", "m2"], ["m1", "m2"]], "c3": 0.015058015228275377,
        "has_negative_controls": True,
        "large_displacement_qualifier": 0.25,
        "x_law": {"column": "X", "band_column": "X_band"},
        # expected in advance IF the prograde family behaves like the retrograde family hier114 at the same X:
        # median x of P on the hier114 development orbits with X in the band (10, 5, 12 orbits; one orbit above 7).
        # Nothing of hpro114 entered these numbers.
        "strata": {"X_band": {"what": "band of the nominal period ratio X", "source_column": "X", "edges": X_EDGES_U,
                              "expected": {"3 to 4": {"median_x": 0.02, "development_orbits": 10}, "4 to 5.5": {"median_x": -0.25, "development_orbits": 5},
                                           "5.5 to 7": {"median_x": -0.21, "development_orbits": 12}, "7 to 9": {"median_x": -0.26, "development_orbits": 1}}},
                   "large_displacement": {"what": "median level shift of the draws at the rung nearest P above 0.05",
                                          "expected": {"yes": {"median_x": -0.22, "development_orbits": 26}, "no": {"median_x": 0.12, "development_orbits": 27}}}},
    },
}
MAX_SHARE_OUTSIDE_LADDER = 1.0 / 3.0     # more in-scope radii outside the ladder: uninformative
MAX_SHARE_TECHNICAL = 0.10               # more in-scope orbits with a technical failure: uninformative
MAX_SHARE_NO_RADIUS = 0.05                # more in-scope orbits without a finite radius of P: bars on x not met
X_STATISTICS = ("abs_median_x_P", "half_width_x_P", "ratio_half_width_x_P_to_radii")
MIN_NEIGHBOURS_SHARE = 1.0               # an orbit fails technically when a rung holds fewer than
#                                          this share of its planned neighbours: every planned
#                                          neighbour must have a result (the pipeline writes no
#                                          share for an orbit with a missing neighbour)
NEIGHBOURS_PER_RUNG = 32                 # planned neighbours per rung of every registered set
MIN_STRATUM = 3                          # a stratum with fewer scored orbits is listed with its count only

# development set (or family) named in a rehearsal config -> design used in the rehearsal
REHEARSAL_DESIGN = {"opened": "A", "R3": "D", "R4": "C2", "pilot2": "C2", "lagrange": "L", "lagrange_dev": "L", "lag113": "L",
                    "hier114": "H", "hier114_dev": "H", "hier116": "H"}

ALIASES = {
    "orbits": {"orbit_id": "orbit", "id": "orbit", "scope": "in_scope", "in_scope_flag": "in_scope",
               "short_horizon": "short_horizon_only", "scope_short_horizon_only": "short_horizon_only",
               "rho50_v2": "rho50", "rho50_code_v2": "rho50_code", "rho_50": "rho50", "rho_50_code": "rho50_code",
               "censoring_code": "rho50_code", "rho_aLb": "aLb", "rho_cov_x0637": "rho_cov_c",
               "rho_PE": "PE", "P_PE": "PE", "rho_P": "PE", "P": "PE",
               "rho_PN": "PN", "rho_PEN": "PEN", "P_dense": "PE_dense", "rho_PE_dense": "PE_dense",
               "rho_cov_c_capped": "rho_cov_c_PE", "large_displacement_flag": "large_displacement",
               # the names r3_predict.py and r3_sets.py write
               "stratum_X_band": "X_band", "stratum_beta_band": "beta_band", "x_band": "X_band",
               "X_nominal": "X", "par_X": "X", "par_beta": "beta", "par_e": "e", "par_q": "q", "par_q_in": "q_in", "par_q_out": "q_out"},
    "shares": {"orbit_id": "orbit", "id": "orbit", "n_reg": "n_regular", "regular": "n_regular", "n_neighbours": "n"},
}


# --------------------------------------------------------------------------------------------
# reading a share curve
# --------------------------------------------------------------------------------------------
def read_rho50(rungs, share):
    """rho_50 as the campaign reads it (rfi.neighbourhood.regular_radius, then the coding of
    lockbox_lib.rho50_coded): the lowest pair of consecutive measured rungs at which the share goes
    from >= 1/2 to < 1/2, interpolated linearly in log rho. Returns (value, code)."""
    rungs = np.asarray(rungs, float)
    share = np.asarray(share, float)
    if share[0] < 0.5:
        return float(rungs[0] / CENSOR_FACTOR), -1
    for i in range(len(rungs) - 1):
        if share[i] >= 0.5 > share[i + 1]:
            w = (share[i] - 0.5) / (share[i] - share[i + 1])
            return float(math.exp(math.log(rungs[i]) + w * (math.log(rungs[i + 1]) - math.log(rungs[i])))), 0
    return float(rungs[-1] * CENSOR_FACTOR), 1


def expanded_percentile(values_sorted, weights_sorted, q):
    """Percentile (numpy's default, linear) of the sample in which sorted value i occurs
    weights_sorted[..., i] times (whole numbers). weights_sorted may be (B, n): one result per
    row. NaN for a row of total weight 0."""
    v = np.asarray(values_sorted, float)
    w = np.atleast_2d(np.asarray(weights_sorted, float))
    cs = np.cumsum(w, axis=1)
    m = cs[:, -1]
    pos = np.clip(q / 100.0 * (m - 1.0), 0.0, None)
    lo, hi = np.floor(pos), np.ceil(pos)
    i_lo = np.minimum((cs > lo[:, None]).argmax(axis=1), len(v) - 1)
    i_hi = np.minimum((cs > hi[:, None]).argmax(axis=1), len(v) - 1)
    out = v[i_lo] + (pos - lo) * (v[i_hi] - v[i_lo])
    out[m <= 0] = np.nan
    return out


class Engine:
    """Everything the statistics need for one set, as arrays over orbits.

    rungs  (R,) increasing distances; share (O, R) share of regular neighbours, NaN where an
    orbit was not measured at a rung. Predictions are passed per call as (O,) arrays:
    a number, +inf ("no limit found": yes at every rung), 0 (linearly unstable: no at every
    rung) or NaN (abstention: counted as wrong on every pair)."""

    def __init__(self, rungs, share):
        self.rungs = np.asarray(rungs, float)
        self.share = np.asarray(share, float)
        assert self.share.ndim == 2 and self.share.shape[1] == len(self.rungs)
        assert np.all(np.diff(self.rungs) > 0)
        self.meas = ~np.isnan(self.share)
        self.n_orb = self.share.shape[0]
        self.z = np.where(self.meas, self.share >= 0.5, False)
        r50 = np.empty(self.n_orb)
        code = np.empty(self.n_orb, int)
        if self.meas.all():
            r50, code = self._read_all()
        else:
            for i in range(self.n_orb):
                mk = self.meas[i]
                r50[i], code[i] = read_rho50(self.rungs[mk], self.share[i, mk])
        self.rho50, self.code = r50, code
        self.near = self.meas & (np.abs(np.log10(self.rungs[None, :] / self.rho50[:, None])) <= NEAR_HALF_DECADE + 1e-12)
        self.n_near = self.near.sum(axis=1).astype(float)
        self.cuts = np.concatenate([[self.rungs[0] / 2], np.sqrt(self.rungs[:-1] * self.rungs[1:]), [self.rungs[-1] * 2]])
        # per orbit and cut: near pairs for which "regular when rho <= cut" is right
        self.kcut = np.stack([((self.rungs[None, :] <= c) == self.z)[...] & self.near for c in self.cuts], axis=2).sum(axis=1).astype(float)

    def _read_all(self):
        s = self.share
        lg = np.log(self.rungs)
        down = (s[:, :-1] >= 0.5) & (s[:, 1:] < 0.5)
        lowest = down.argmax(axis=1)
        has = down.any(axis=1)
        rows = np.arange(self.n_orb)
        a, b = s[rows, lowest], s[rows, lowest + 1]
        with np.errstate(divide="ignore", invalid="ignore"):
            w = (a - 0.5) / (a - b)
        val = np.exp(lg[lowest] + w * (lg[lowest + 1] - lg[lowest]))
        code = np.zeros(self.n_orb, int)
        below = s[:, 0] < 0.5
        above = ~below & ~has
        val = np.where(below, self.rungs[0] / CENSOR_FACTOR, np.where(above, self.rungs[-1] * CENSOR_FACTOR, val))
        code[below], code[above] = -1, 1
        return val, code

    def say(self, pred):
        """(O, R) the rule's answer per pair; False where the prediction is NaN."""
        p = np.asarray(pred, float)
        with np.errstate(invalid="ignore"):
            return self.rungs[None, :] <= p[:, None]

    def near_right(self, pred):
        """Per orbit: near pairs for which the rule is right. An abstention (NaN) is right on
        none of its pairs."""
        p = np.asarray(pred, float)
        right = (self.say(p) == self.z) & self.near & ~np.isnan(p)[:, None]
        return right.sum(axis=1).astype(float)

    def x(self, pred):
        """log10(rho_50 / prediction); NaN when the radius is outside the ladder or the
        prediction is not a positive finite number."""
        p = np.asarray(pred, float)
        ok = (self.code == 0) & np.isfinite(p) & (p > 0)
        out = np.full(self.n_orb, np.nan)
        out[ok] = np.log10(self.rho50[ok] / p[ok])
        return out

    def confusion(self, pred):
        """Per orbit over all its measured pairs: (tp, fp, tn, fn) with "positive" = share >= 1/2.
        An abstention counts as wrong on every pair."""
        p = np.asarray(pred, float)
        say = self.say(p)
        ab = np.isnan(p)[:, None]
        say = np.where(ab, ~self.z, say)
        tp = (say & self.z & self.meas).sum(axis=1)
        fp = (say & ~self.z & self.meas).sum(axis=1)
        tn = (~say & ~self.z & self.meas).sum(axis=1)
        fn = (~say & self.z & self.meas).sum(axis=1)
        return np.stack([tp, fp, tn, fn], axis=1).astype(float)

    def rung_index(self, rho):
        j = int(np.argmin(np.abs(np.log10(self.rungs / rho))))
        if abs(math.log10(self.rungs[j] / rho)) > REF_TOLERANCE_DEX:
            raise ValueError(f"the distance {rho:g} is not a rung of the ladder {self.rungs.tolist()}")
        return j

    def confusion_at(self, pred, rho):
        """Per orbit at one rung: (tp, fp, tn, fn); zeros when the orbit has no measurement there."""
        j = self.rung_index(rho)
        p = np.asarray(pred, float)
        z, mk = self.z[:, j], self.meas[:, j]
        with np.errstate(invalid="ignore"):
            say = self.rungs[j] <= p
        say = np.where(np.isnan(p), ~z, say)
        return np.stack([say & z & mk, say & ~z & mk, ~say & ~z & mk, ~say & z & mk], axis=1).astype(float)


# --------------------------------------------------------------------------------------------
# statistics from weights (one code path for the point values, every bootstrap and the
# simulations of experiment 112: a sample is a vector of whole-number weights over the orbits)
# --------------------------------------------------------------------------------------------
def balanced(c):
    """c (..., 4) = tp, fp, tn, fn -> sensitivity, specificity, balanced accuracy."""
    c = np.asarray(c, float)
    tp, fp, tn, fn = c[..., 0], c[..., 1], c[..., 2], c[..., 3]
    with np.errstate(divide="ignore", invalid="ignore"):
        sens = tp / (tp + fn)
        spec = tn / (tn + fp)
    return sens, spec, (sens + spec) / 2


class Scorer:
    """Holds per-orbit arrays for one engine, one scored population and a list of candidates,
    and turns weight matrices (B, O) into statistics (B,)."""

    def __init__(self, E: Engine, preds: dict, scope: np.ndarray, extra: np.ndarray | None = None, ref_rho=None):
        self.E, self.preds = E, {k: np.asarray(v, float) for k, v in preds.items()}
        self.scope = np.asarray(scope, bool)
        self.extra = np.zeros(E.n_orb, bool) if extra is None else np.asarray(extra, bool)   # negative controls
        self.k = {c: E.near_right(p) for c, p in self.preds.items()}
        self.xs = {c: E.x(p) for c, p in self.preds.items()}
        self.order = {c: np.argsort(np.where(np.isnan(x), np.inf, x), kind="stable") for c, x in self.xs.items()}
        self.conf = {c: E.confusion(p) for c, p in self.preds.items()}
        self.ref_rho = ref_rho
        self.conf_ref = {c: E.confusion_at(p, ref_rho) for c, p in self.preds.items()} if ref_rho is not None else {}

    # -- near pairs -------------------------------------------------------------------------
    def near(self, W, cand):
        W = np.atleast_2d(W) * self.scope
        n = W @ self.E.n_near
        with np.errstate(divide="ignore", invalid="ignore"):
            if cand == SINGLE:
                return (W @ self.E.kcut).max(axis=1) / n
            return (W @ self.k[cand]) / n

    def best_cut(self, W):
        W = np.atleast_2d(W) * self.scope
        return self.E.cuts[(W @ self.E.kcut).argmax(axis=1)]

    # -- x ------------------------------------------------------------------------------------
    def x_percentile(self, W, cand, q):
        o = self.order[cand]
        x = self.xs[cand][o]
        w = (np.atleast_2d(W) * self.scope)[:, o] * ~np.isnan(x)
        return expanded_percentile(np.where(np.isnan(x), 0.0, x), w, q)

    def x_single(self, W, q):
        """Percentile of x for C0: log10(rho_50 / best cut of the same weights), orbits inside."""
        Wm = np.atleast_2d(W) * self.scope
        cut = self.best_cut(Wm)
        lr = np.log10(self.E.rho50)
        o = np.argsort(lr, kind="stable")
        w = Wm[:, o] * (self.E.code[o] == 0)
        return expanded_percentile(lr[o], w, q) - np.log10(cut)

    def half_width_radii_same_orbits(self, W, cand=PRIMARY):
        """Half of the 16 % to 84 % range of log10(rho_50) over exactly the orbits that enter x of
        the candidate (radius inside the ladder and a finite positive prediction). It is the half
        width of x that ANY single radius has on those orbits."""
        Wm = np.atleast_2d(W) * self.scope
        lr = np.log10(self.E.rho50)
        o = np.argsort(lr, kind="stable")
        w = Wm[:, o] * ~np.isnan(self.xs[cand][o])
        return (expanded_percentile(lr[o], w, 84) - expanded_percentile(lr[o], w, 16)) / 2

    def near_orbit_weighted(self, W, cand):
        """The share of near pairs right with every orbit weighted alike: the mean over the scored
        orbits of (near pairs right / near pairs of the orbit). For C0 the cut that is best by
        this measure. Reported beside the pooled share (review finding statistics-8)."""
        Wm = np.atleast_2d(W) * self.scope * (self.E.n_near > 0)
        n = Wm.sum(axis=1)
        nn = np.where(self.E.n_near > 0, self.E.n_near, 1.0)
        with np.errstate(divide="ignore", invalid="ignore"):
            if cand == SINGLE:
                return (Wm @ (self.E.kcut / nn[:, None])).max(axis=1) / n
            return (Wm @ (self.k[cand] / nn)) / n

    def radius_spread(self, W):
        """16 % to 84 % range of log10(rho_50) over the scored orbits with a radius inside the
        ladder: what the half width of x of any single radius is, times two."""
        Wm = np.atleast_2d(W) * self.scope
        lr = np.log10(self.E.rho50)
        o = np.argsort(lr, kind="stable")
        w = Wm[:, o] * (self.E.code[o] == 0)
        return expanded_percentile(lr[o], w, 84) - expanded_percentile(lr[o], w, 16)

    # -- balanced accuracies --------------------------------------------------------------------
    def ba_pairs(self, W, cand, with_extra=False, W_extra=None):
        Wm = np.atleast_2d(W) * self.scope
        c = Wm @ self.conf[cand]
        if with_extra:
            c = c + self._extra_no(np.atleast_2d(W if W_extra is None else W_extra), self.E.meas.sum(axis=1), self.E.z.sum(axis=1))
        return balanced(c)

    def _extra_no(self, We, n_meas, n_yes):
        """Negative controls are predicted "no" at every rung by every candidate: per orbit
        tp = 0, fp = 0, tn = pairs with share < 1/2, fn = pairs with share >= 1/2."""
        We = We * self.extra
        tn = We @ (n_meas - n_yes).astype(float)
        fn = We @ n_yes.astype(float)
        z = np.zeros_like(tn)
        return np.stack([z, z, tn, fn], axis=1)

    def ba_pairs_single(self, W, with_extra=False, W_extra=None):
        """All-pairs balanced accuracy of C0 with the cut that is best on the near pairs."""
        Wm = np.atleast_2d(W) * self.scope
        ci = (Wm @ self.E.kcut).argmax(axis=1)
        out = np.zeros((Wm.shape[0], 4))
        for j, c in enumerate(self.E.cuts):
            rows = ci == j
            if rows.any():
                out[rows] = Wm[rows] @ self.E.confusion(np.full(self.E.n_orb, c))
        if with_extra:
            out = out + self._extra_no(np.atleast_2d(W if W_extra is None else W_extra), self.E.meas.sum(axis=1), self.E.z.sum(axis=1))
        return balanced(out)

    def ba_ref(self, W, cand, W_extra=None, rho=None):
        """Orbit-level outcome at the reference distance: in-scope orbits with the candidate's
        answer, negative controls with the answer "no"."""
        Wm = np.atleast_2d(W) * self.scope
        table = self.conf_ref if rho is None else {cand: self.E.confusion_at(self.preds[cand], rho)}
        c = Wm @ table[cand]
        j = self.E.rung_index(self.ref_rho if rho is None else rho)
        zj = (self.E.z[:, j] & self.E.meas[:, j]).astype(float)
        mj = self.E.meas[:, j].astype(float)
        c = c + self._extra_no(np.atleast_2d(W if W_extra is None else W_extra), mj, zj)
        return balanced(c)

    def ba_ref_all_yes(self, W, W_extra=None, rho=None):
        """The trivial orbit-level rule "regular exactly when linearly stable" (also what one
        radius for every orbit gives at a single distance when the radius is above it)."""
        Wm = np.atleast_2d(W) * self.scope
        c = Wm @ self.E.confusion_at(np.full(self.E.n_orb, np.inf), self.ref_rho if rho is None else rho)
        j = self.E.rung_index(self.ref_rho if rho is None else rho)
        c = c + self._extra_no(np.atleast_2d(W if W_extra is None else W_extra), self.E.meas[:, j].astype(float),
                               (self.E.z[:, j] & self.E.meas[:, j]).astype(float))
        return balanced(c)

    # -- the statistics that carry bars ---------------------------------------------------------
    def bar_statistics(self, W, W_extra=None):
        """dict of (B,) arrays: the statistics a deciding bar can name."""
        W = np.atleast_2d(W)
        out = {"near_P": self.near(W, PRIMARY), "near_C0": self.near(W, SINGLE)}
        if COMPARATOR in self.preds:
            out["near_C1"] = self.near(W, COMPARATOR)
            out["diff_P_C1"] = out["near_P"] - out["near_C1"]
        # One quotient of whole numbers, (near pairs right of P - near pairs right of C0) / near
        # pairs: the difference of the two rounded shares can fall a rounding step below a bar
        # that it equals exactly (12/100 - 2/100 < 0.10 in double precision), and the bars say
        # "at least" (finding coldread-F2 of the last check before the freeze).
        Wm = W * self.scope
        with np.errstate(divide="ignore", invalid="ignore"):
            out["diff_P_C0"] = ((Wm @ self.k[PRIMARY]) - (Wm @ self.E.kcut).max(axis=1)) / (Wm @ self.E.n_near)
        med = self.x_percentile(W, PRIMARY, 50)
        out["median_x_P"] = med
        out["abs_median_x_P"] = np.abs(med)
        out["half_width_x_P"] = (self.x_percentile(W, PRIMARY, 84) - self.x_percentile(W, PRIMARY, 16)) / 2
        out["half_width_log10_rho50_same_orbits"] = self.half_width_radii_same_orbits(W, PRIMARY)
        with np.errstate(divide="ignore", invalid="ignore"):
            ratio = out["half_width_x_P"] / out["half_width_log10_rho50_same_orbits"]
        out["ratio_half_width_x_P_to_radii"] = np.where(out["half_width_log10_rho50_same_orbits"] > 0, ratio, np.nan)
        if self.ref_rho is not None:
            out["ba_ref_P"] = self.ba_ref(W, PRIMARY, W_extra)[2]
        return out


def mass_cells(u, v, ids, g=CELLS_PER_SIDE):
    """Cells of (nearly) equal count from two coordinates alone: orbits are sorted by u (ties by
    id) and cut into g bands of equal count; inside a band they are sorted by v (ties by id) and
    cut into g cells. Returns one whole number per orbit, 0 .. g*g - 1."""
    u, v = np.asarray(u, float), np.asarray(v, float)
    ids = np.asarray([str(s) for s in ids])
    n = len(u)
    cell = np.zeros(n, int)
    o = np.lexsort((ids, u))
    band = np.empty(n, int)
    band[o] = (np.arange(n) * g) // n
    for b in range(g):
        mem = np.flatnonzero(band == b)
        oo = mem[np.lexsort((ids[mem], v[mem]))]
        cell[oo] = b * g + (np.arange(len(oo)) * g) // max(len(oo), 1)
    return cell


def weights_orbits(rng, members, n_orb, n_boot):
    """(B, O) whole-number weights: the members resampled with replacement, others 0."""
    members = np.asarray(members)
    W = np.zeros((n_boot, n_orb))
    if len(members) == 0:
        return W
    draw = rng.integers(0, len(members), size=(n_boot, len(members)))
    for b in range(n_boot):
        W[b] = np.bincount(members[draw[b]], minlength=n_orb)
    return W


def weights_cells(rng, members, cells, n_orb, n_boot):
    """(B, O) weights of a block bootstrap: the cells that hold the members are resampled with
    replacement, as many as there are, and a drawn cell brings all its members."""
    members = np.asarray(members)
    labels = np.unique(cells[members])
    W = np.zeros((n_boot, n_orb))
    draw = rng.integers(0, len(labels), size=(n_boot, len(labels)))
    onehot = np.zeros((len(labels), n_orb))
    for i, lab in enumerate(labels):
        onehot[i, members[cells[members] == lab]] = 1.0
    for b in range(n_boot):
        W[b] = np.bincount(draw[b], minlength=len(labels)) @ onehot
    return W


def interval(a, lo=2.5, hi=97.5):
    a = np.asarray(a, float)
    a = a[~np.isnan(a)]
    if len(a) == 0:
        return [None, None]
    return [float(np.percentile(a, lo)), float(np.percentile(a, hi))]


def spearman(a, b):
    a = pd.Series(np.asarray(a, float)).rank().to_numpy()
    b = pd.Series(np.asarray(b, float)).rank().to_numpy()
    if len(a) < 3 or a.std() == 0 or b.std() == 0:
        return None
    return float(np.corrcoef(a, b)[0, 1])


def binom_tail(k, n):
    """P(X >= k) for X binomial(n, 1/2)."""
    if n == 0:
        return 1.0
    return float(sum(math.comb(n, i) for i in range(k, n + 1)) / 2.0 ** n)


# --------------------------------------------------------------------------------------------
# tables
# --------------------------------------------------------------------------------------------
def _capped(radius, cap):
    """min(radius, cap) as results/118_cap_judge/frozen_candidates_v2.md defines it: no value
    (abstention) when the radius is undefined or negative or the cap is undefined or not
    positive; a radius of +infinity gives the cap."""
    r, c = np.asarray(radius, float), np.asarray(cap, float)
    with np.errstate(invalid="ignore"):
        bad = np.isnan(r) | np.isnan(c) | (r < 0) | (c <= 0)
        return np.where(bad, np.nan, np.minimum(r, c))


def with_primary(orbits: pd.DataFrame):
    """The orbit table with the column of the primary, PE = min(rho_geo, 1.41 / E_perp), and a
    note on where it came from. The pipeline writes the column; when a table has rho_geo and
    E_perp and no column PE, it is computed here by the same rule. When all three are there, the
    column is compared with the rule on every orbit with a positive rho_geo and a defined E_perp."""
    o = orbits.rename(columns={k: v for k, v in ALIASES["orbits"].items() if k in orbits.columns and v not in orbits.columns}).copy()
    info = {"constant_C_E": C_E}
    cap = None
    if "E_perp" in o.columns:
        e = pd.to_numeric(o["E_perp"], errors="coerce").to_numpy(float)
        with np.errstate(divide="ignore", invalid="ignore"):
            cap = np.where(np.isfinite(e) & (e > 0), C_E / e, np.nan)
    elif "cap_E" in o.columns:
        cap = pd.to_numeric(o["cap_E"], errors="coerce").to_numpy(float)
    if PRIMARY in o.columns:
        info["source"] = "column PE of the orbit table"
        if "P" in o.columns:
            # the pipeline writes the primary twice: as P (the radius its config names as primary) and as PE
            a, b = pd.to_numeric(o["P"], errors="coerce").to_numpy(float), pd.to_numeric(o[PRIMARY], errors="coerce").to_numpy(float)
            same = (np.isnan(a) & np.isnan(b)) | (a == b)
            info["column_P_against_column_PE"] = {"orbits": int(len(a)), "orbits_that_differ": int((~same).sum())}
            for col_ in ("primary_name", "primary"):
                if col_ in o.columns:
                    info["primary_named_by_the_pipeline"] = sorted({str(v) for v in o[col_].dropna().unique()})
                    break
        if cap is not None and UNCAPPED in o.columns:
            rg = pd.to_numeric(o[UNCAPPED], errors="coerce").to_numpy(float)
            pe = pd.to_numeric(o[PRIMARY], errors="coerce").to_numpy(float)
            want = _capped(rg, cap)
            both = np.isfinite(want) & np.isfinite(pe) & (want > 0)
            rel = np.abs(pe[both] - want[both]) / want[both]
            info["check_against_min_of_rho_geo_and_cap"] = {
                "orbits_compared": int(both.sum()), "largest_relative_difference": float(rel.max()) if len(rel) else None,
                "orbits_that_differ_by_more_than_1e-9": int((rel > 1e-9).sum()),
                "orbits_where_only_one_of_the_two_is_a_positive_number": int((np.isfinite(want) & (want > 0)).sum() + (np.isfinite(pe) & (pe > 0)).sum() - 2 * both.sum())}
    elif cap is not None and UNCAPPED in o.columns:
        o[PRIMARY] = _capped(pd.to_numeric(o[UNCAPPED], errors="coerce").to_numpy(float), cap)
        info["source"] = "computed here as min(rho_geo, 1.41 / E_perp): the orbit table has no column PE"
    else:
        raise KeyError("orbit table: the column 'PE' of the primary is missing, and it cannot be computed here (needs rho_geo and E_perp)")
    if "P_abstains" in o.columns:
        # where the pipeline says that P abstains (K and m disagree, an undefined input), P has no value here whatever the column holds
        ab = (pd.to_numeric(o["P_abstains"], errors="coerce").fillna(0).to_numpy(float) == 1)
        had = np.isfinite(pd.to_numeric(o[PRIMARY], errors="coerce").to_numpy(float))
        info["orbits_with_P_abstains_equal_to_1"] = int(ab.sum())
        info["of_these_with_a_number_in_the_column_set_aside_here"] = int((ab & had).sum())
        o[PRIMARY] = np.where(ab, np.nan, pd.to_numeric(o[PRIMARY], errors="coerce").to_numpy(float))
    return o, info


def band_key(v):
    """One spelling for the label of a band: "1 to 1.5" for any text that holds two numbers
    ("[1, 1.5)", "1-1.5", "X 1 to 1.5" all give it); None for an empty cell."""
    if v is None or (isinstance(v, float) and math.isnan(v)):
        return None
    s = str(v).strip()
    if s == "" or s.lower() in ("nan", "none", "na"):
        return None
    nums = re.findall(r"\d+\.?\d*(?:[eE][-+]?\d+)?|\.\d+", s)
    if len(nums) >= 2:
        return f"{float(nums[-2]):g} to {float(nums[-1]):g}"
    return s.lower()


def flag_key(v):
    """ "yes" / "no" for a flag written as 1 / 0, True / False or yes / no; None for an empty cell."""
    if v is None or (isinstance(v, float) and math.isnan(v)):
        return None
    s = str(v).strip().lower()
    if s in ("1", "1.0", "true", "yes", "y"):
        return "yes"
    if s in ("0", "0.0", "false", "no", "n"):
        return "no"
    return None


def stratum_labels(o: pd.DataFrame, column: str, spec: dict):
    """Per orbit the label of its stratum (None: not applicable). The pipeline writes the column
    with the predictions, before any neighbour run. When the column is missing and the design
    names a source column with edges (X or beta), the band is formed here from that column."""
    if column == "large_displacement":
        return [flag_key(v) for v in o[column]] if column in o.columns else [None] * len(o)
    edges = spec.get("edges")
    if column in o.columns and o[column].notna().any():
        lab = [band_key(v) for v in o[column]]
        if column == "beta_band" and edges:
            inside = f"{edges[0]:g} to {edges[1]:g}"
            lab = [None if k is None else (inside if k == inside else "rest") for k in lab]
        return lab
    src = spec.get("source_column")
    if src and src in o.columns and edges:
        v = pd.to_numeric(o[src], errors="coerce").to_numpy(float)
        out = []
        for a in v:
            if not np.isfinite(a):
                out.append(None)
            elif column == "beta_band":
                out.append(f"{edges[0]:g} to {edges[1]:g}" if edges[0] <= a <= edges[1] else "rest")
            else:
                k = None
                for lo, hi in zip(edges[:-1], edges[1:]):
                    if lo <= a < hi or (hi == edges[-1] and a == hi):
                        k = f"{lo:g} to {hi:g}"
                out.append(k if k is not None else "outside the registered bands")
        return out
    return [None] * len(o)


def normalise_tables(orbits: pd.DataFrame, shares: pd.DataFrame):
    """Rename accepted aliases, add the column of the primary, check the required columns,
    return copies."""
    o, _ = with_primary(orbits)
    s = shares.rename(columns={k: v for k, v in ALIASES["shares"].items() if k in shares.columns and v not in shares.columns}).copy()
    if "rho" not in s.columns and "rung" in s.columns:
        s = s.rename(columns={"rung": "rho"})          # a share table whose rung column is the distance
    if "linearly_stable" not in o.columns and "verdict" in o.columns:
        o["linearly_stable"] = o["verdict"].astype(str).isin(["linearly stable", "stable"])
    for c in ["orbit", "linearly_stable", "in_scope", PRIMARY, COMPARATOR, UNCAPPED]:
        if c not in o.columns:
            raise KeyError(f"orbit table: column '{c}' is missing")
    for c in ["orbit", "rho", "n", "n_regular"]:
        if c not in s.columns:
            raise KeyError(f"share table: column '{c}' is missing")
    if o["orbit"].duplicated().any():
        raise ValueError("orbit table: an orbit occurs twice")
    if "short_horizon_only" not in o.columns:
        o["short_horizon_only"] = False
    for c in ["linearly_stable", "in_scope", "short_horizon_only"]:
        o[c] = o[c].astype(bool)
    if (o["in_scope"] & ~o["linearly_stable"]).any():
        raise ValueError("orbit table: an orbit is in scope and not linearly stable")
    if "verdict" not in o.columns:
        o["verdict"] = np.where(o["linearly_stable"], "linearly stable", "linearly unstable")
    unknown = set(s["orbit"]) - set(o["orbit"])
    if unknown:
        raise ValueError(f"share table: {len(unknown)} orbits are not in the orbit table")
    if ((s["n_regular"] > s["n"]) | (s["n"] <= 0) | (s["n_regular"] < 0)).any():
        raise ValueError("share table: counts out of range")
    return o.reset_index(drop=True), s.reset_index(drop=True)


def share_matrix(orbit_ids, shares: pd.DataFrame):
    """(rungs, share (O, R), n (O, R)) from the long table; NaN / 0 where an orbit has no row.
    Rungs that differ by less than 1e-9 (relative) are one rung."""
    rho = shares["rho"].to_numpy(float)
    key = np.round(np.log10(rho), 9)
    levels = np.unique(key)
    rungs = np.array([rho[key == lv][0] for lv in levels])
    pos = {o: i for i, o in enumerate(orbit_ids)}
    S = np.full((len(orbit_ids), len(rungs)), np.nan)
    N = np.zeros((len(orbit_ids), len(rungs)))
    oi = shares["orbit"].map(pos).to_numpy()
    ri = np.searchsorted(levels, key)
    if len(set(zip(oi.tolist(), ri.tolist()))) != len(oi):
        raise ValueError("share table: an (orbit, rung) pair occurs twice")
    S[oi, ri] = shares["n_regular"].to_numpy(float) / shares["n"].to_numpy(float)
    N[oi, ri] = shares["n"].to_numpy(float)
    return rungs, S, N


def _f(v, nd=3, sign=False):
    if v is None or (isinstance(v, float) and (math.isnan(v) or math.isinf(v))):
        return "-"
    return f"{v:+.{nd}f}" if sign else f"{v:.{nd}f}"


def _ci(v, nd=3, sign=False):
    if v is None or v[0] is None:
        return "-"
    return f"[{_f(v[0], nd, sign)}, {_f(v[1], nd, sign)}]"


def _met(value, op, bar):
    if value is None or (isinstance(value, float) and math.isnan(value)):
        return None
    return bool(value >= bar) if op == ">=" else bool(value > bar) if op == ">" else bool(value <= bar) if op == "<=" else bool(value < bar)


# --------------------------------------------------------------------------------------------
# sentences of the conclusion (notes/13_round3_statistics.md, section 8)
# --------------------------------------------------------------------------------------------
RULE_TEXT = ("'at least half of a cloud of neighbours at distance rho is regular over {N} periods exactly when the orbit is linearly stable and rho <= P', "
             "with P = min(rho_geo, 1.41 / E_perp)")
# What set A does not hold (review finding leakage-4): said in every sentence that names set A.
A_BANDS = ("The sample holds no orbit of the margin bands next to the change of linear stability (linearly stable with a stored margin of at most 1e-4, "
           "linearly unstable with a stored margin above -1e-3): those bands were used up in development.")
SENTENCES = {
    ("A", "met"): "In-family: on {n} fresh in-scope orbits of the opened family, measured after the freeze, the rule " + RULE_TEXT + ", met both registered bars ({bars}). The line fractions of rho_geo (f_1 = f_2 and f_3) were tuned on this family, so this is a statement inside one family. " + A_BANDS,
    ("A", "not met"): "In-family: on {n} fresh in-scope orbits of the opened family the rule with P did not meet its registered bars over {N} periods ({bars}). " + A_BANDS,
    ("A", "uninformative"): "In-family: set A is uninformative ({why}); no statement about the rule inside the opened family is made.",
    ("A-orbit", "met"): "In-family, orbit-level: at distance {ref:g} the rule separated, over {N} periods, the orbits with at least half of their neighbours regular from the others with a balanced accuracy of {ba} (bar {bar}), linearly unstable orbits counted as predicted 'not regular'; on the in-scope orbits alone the balanced accuracy was {ba_in}. " + A_BANDS + " On the development stand-in that holds those bands the balanced accuracy was 0.879.",
    ("A-orbit", "not met"): "In-family, orbit-level: at distance {ref:g} the rule did not meet its bar over {N} periods (balanced accuracy {ba}, bar {bar}; on the in-scope orbits alone {ba_in}). " + A_BANDS,
    ("A-orbit", "uninformative"): "In-family, orbit-level: the outcome at distance {ref:g} is uninformative ({why}).",
    ("D", "met"): "Transfer of the numbers to a catalogue family seen in development: on {n} fresh in-scope orbits of roadmap_case1 the radius P, with no number refitted, met its three registered bars over {N} periods ({bars}). The bars test the size of the predicted radius (median of x), its precision (spread of x), and that the spread of x is smaller than the spread that any single radius has on the same orbits. The share of near pairs right carries no bar in this set, because in development one radius for every orbit did nearly as well on it.",
    ("D", "not met"): "Transfer of the numbers to a catalogue family seen in development: on {n} fresh in-scope orbits of roadmap_case1 the radius P, with no number refitted, did not meet its registered bars over {N} periods ({bars}).",
    ("D", "uninformative"): "Set D is uninformative ({why}); no statement about transfer to roadmap_case1 is made.",
    ("C2", "met"): "Transfer of the numbers to a catalogue family seen in development: on {n} fresh in-scope orbits of roadmap_case2 the rule with P, with no number refitted, met both registered bars over {N} periods ({bars}).",
    ("C2", "not met"): "Transfer of the numbers to a catalogue family seen in development: on {n} fresh in-scope orbits of roadmap_case2 the rule with P, with no number refitted, did not meet its registered bars over {N} periods ({bars}).",
    ("C2", "uninformative"): "Set C2 is uninformative ({why}); no statement about transfer to roadmap_case2 is made.",
    ("L", "met"): "Generated family seen in development: on {n} fresh in-scope elliptic Lagrange solutions the rule with P, with no number refitted, met both registered bars over {N} periods ({bars}). The cap constant 1.41 was tuned on 24 development orbits of this family and the form of the cap was chosen with this family in view, so this is not a statement about transfer.",
    ("L", "not met"): "Generated family seen in development: on {n} fresh in-scope elliptic Lagrange solutions the rule with P, with no number refitted, did not meet its registered bars over {N} periods ({bars}).",
    ("L", "uninformative"): "Set L is uninformative ({why}); no statement about the elliptic Lagrange family is made.",
    ("H", "met"): "Generated family seen in development (retrograde hierarchical; it contains roadmap_case1): on {n} fresh in-scope orbits the predicted radius P had the registered size (within a factor 1.78 at the median) over {N} periods ({bars}). This set tests the size of the radius along the period ratio X only. In development one radius for every orbit was right as often as the rule, so no statement that the rule tells the orbits of this family apart is made.",
    ("H", "not met"): "Generated family seen in development (retrograde hierarchical; it contains roadmap_case1): on {n} fresh in-scope orbits the predicted radius P did not have the registered size (within a factor 1.78 at the median) over {N} periods ({bars}).",
    ("H", "uninformative"): "Set H is uninformative ({why}); no statement about the retrograde hierarchical family is made.",
    ("U", "met"): "Family not seen in development (prograde hierarchical, hpro114): on {n} in-scope orbits the rule with P, unchanged, met both registered bars over {N} periods ({bars}). The size of the predicted radius was right within a factor 2 at the median, and the rule was right on more near pairs than the best single radius fitted to these outcomes. {size} {c3} The prograde and the retrograde family are two branches of one construction, and the retrograde branch was seen in development. The region of this set, its ladder and the conditions under which it is uninformative were set with a grid and six pilot orbits of the family in view; no predicted radius existed for any orbit of the family before the freeze.",
    ("U", "level only"): "Family not seen in development (prograde hierarchical, hpro114): on {n} in-scope orbits the predicted radius P, unchanged, had the registered size over {N} periods ({level}); the second bar was not met ({second}). The size of the radius transferred within a factor 2 at the median. That the rule tells the orbits of this family apart better than one radius was not shown. {size} {c3}",
    ("U", "not met"): "Family not seen in development (prograde hierarchical, hpro114): on {n} in-scope orbits the predicted radius P, unchanged, did not have the registered size over {N} periods ({level}; second bar: {second}). As a radius the rule did not transfer to this family over {N} periods. {size} {c3}",
    ("U", "uninformative"): "Set U is uninformative ({why}); no statement about the family not seen in development is made.",
    ("HZ", "closer"): "Horizon (secondary; no deciding bar): the median x of the {n} short-horizon orbits of set D with both radii inside the ladder was {xs_main} at {main} periods and {xs_long} at {long} periods; the median x of the in-scope orbits at {main} periods was {x_in}. The distance between the two medians fell from {d_main} to {d_long} (difference {diff}, 95 % interval {ci}; share of the distance at {main} periods that closed: {closed}), so the median x of the short-horizon orbits is closer to the in-scope median x at {long} periods than at {main}.",
    ("HZ", "not closer"): "Horizon (secondary; no deciding bar): the median x of the {n} short-horizon orbits of set D with both radii inside the ladder was {xs_main} at {main} periods and {xs_long} at {long} periods; the median x of the in-scope orbits at {main} periods was {x_in}. The distance between the two medians went from {d_main} to {d_long} (difference {diff}, 95 % interval {ci}; share of the distance at {main} periods that closed: {closed}), so the median x of the short-horizon orbits is not closer to the in-scope median x at {long} periods than at {main}.",
    ("HZ", "uninformative"): "Horizon (secondary; no deciding bar): uninformative ({why}).",
}
QUALIFIER_LARGE_DISPLACEMENT = (" Qualification, registered in advance: for {k} of the {n} orbits the predicted radius lies where the median level shift of a draw exceeds 0.05, "
                                "so that the neighbours are not small displacements of the orbit; there the measurement describes the cloud as sampled. "
                                "On the other {m} orbits the median x of P is {x_small}; on the {k} it is {x_large}.")
# Clauses appended to the sentence of a set whose verdict is "met", "level only" or "not met"
# (never to "uninformative"), in this order, each only where its numbers exist. They carry
# reported numbers with no bar, so that a sentence quoted alone cannot be read more strongly
# than the evidence (review findings leakage-3, leakage-4, leakage-14, statistics-1, -2, -7, -15).
CLAUSES = {
    "scope": " Of the {w} linearly stable candidates examined, {k} were out of scope; the rule makes no statement about them.",
    "censored": " Of the {n} in-scope radii, {c} lay outside the ladder; with those entered at their coded values the median x of P was {xc}.",
    "without_stratum": " Without the {m} in-scope orbits of the band {level} (stored margin from 1e-4 to 1e-3; most of them lie within two grid steps of an orbit measured in development), reported with no bar: {bars}.",
    "c3_D": " One radius fixed from development data before the freeze ({c3}) gave abs(median x) {a} and a half width of x of {h} on the same orbits: it {verb} bars D1 and D2. No single radius can meet bar D3.",
    "nn": " Reported with no bar: the measured radius of the nearest development orbit of the reference table of comparator NN (linearly stable development orbits of the family with a measured radius inside their ladder; not every measured development orbit is in it), a prediction that uses the two masses of the orbit only, was right on {s_nn} of the near pairs (P: {s_p}) and had a half width of x of {h_nn} (P: {h_p}). {far} of the {n} orbits lay more than 10 grid steps from every orbit of that table; on those the median x of P was {x_far}.",
    "x_law": " Reported with no bar: refitted on these outcomes, a power law in the period ratio X (two numbers) was right on {s_x} of the near pairs, one radius per band of X on {s_b}, the best single radius on {s_0}, and P on {s_p}.",
    "L_power": " In simulations drawn from the 24 development orbits on which the cap constant was not tuned, a rule as good as the development scores met the second bar of this set with probability 0.71 (0.69 in an independent recomputation) when the uncertainty of the development estimate was carried along, so close to one case in three misses it by sampling alone. This figure was registered before the test; it says nothing about the cause of the miss that was observed.",
}

# The overall conclusion: one sentence per pattern of outcomes. conclude() picks the pattern by
# a fixed rule; the per-set sentences are always given beside it.
A_BANDS_SHORT = " Set A holds no orbit of the margin bands next to the change of linear stability."
CONCLUSIONS = {
    "all sets": "On fresh orbits of the five sets drawn from families seen in development (A, D, C2, L and H; the family of D is a slice of the family of H) and of the one set drawn from a family not seen (U), all measured after the freeze, the rule " + RULE_TEXT + ", met every registered bar. On every set the bars test that the predicted radius has the right size within a stated factor; on sets A, C2, L and U they also test that the rule is right on more near pairs than the best single radius, on set A that at one distance it separates the orbits with at least half of their neighbours regular from the others (linearly unstable orbits counted as predicted 'not regular'), on set D that the error of the radius has a small spread, smaller than that of any single radius, and on set H nothing beyond the size. The numbers of the rule were tuned on two of the seen families (the line fractions f_1 = f_2 and f_3 on the family of set A, the cap constant on the family of set L) and its form was chosen with all five in view. The statement is limited to in-scope orbits, to label v2, to {N} periods and to the sampled regions of these six families; the family not seen is a second branch of a construction whose other branch was seen." + A_BANDS_SHORT,
    "seen families only": "On fresh orbits of the five sets drawn from families seen in development (A, D, C2, L and H; the family of D is a slice of the family of H), measured after the freeze, the rule " + RULE_TEXT + ", met every registered bar. On the family not seen in development (set U) {U}. The numbers of the rule were tuned on two of the seen families and its form was chosen with all of them in view, so the result shows that the fitted rule met its registered bars on fresh orbits of those families over {N} periods; on set H the bar tests the size of the radius at the median and nothing more, and on set D the size and the spread of its error; it does not show that the rule transfers to a family that played no part in building it." + A_BANDS_SHORT,
    "catalogue families only": "On fresh orbits of the three catalogue families (sets A, D and C2), measured after the freeze, the rule " + RULE_TEXT + ", met every registered bar. It did not do so on any of the three generated families: {others}. The rule in its registered form therefore met its registered bars, over {N} periods, on fresh in-scope orbits of the three catalogue families, and on none of the three generated families." + A_BANDS_SHORT,
    "none": "On none of the six sets did the rule " + RULE_TEXT + ", meet its registered bars ({others}). The rule in its registered form is not supported by this test.",
    "mixed": "The outcomes differ from set to set and no summary is given: {others}. Each set is described by its own sentence.",
    "incomplete": "No overall conclusion is drawn: {others}.",
}
CONCLUSION_SETS = ["A", "A-orbit", "D", "C2", "L", "H", "U"]
U_WORDS = {"level only": "the predicted radius had the registered size and the second bar was not met, so that only the size of the radius transferred",
           "not met": "the predicted radius did not have the registered size, so that the rule did not transfer as a radius",
           "uninformative": "the set was uninformative, so that nothing is said about transfer"}


def conclude(verdicts: dict, horizon_periods: int = 2000) -> dict:
    """The pattern of outcomes and its sentence. verdicts: {"A", "A-orbit", "D", "C2", "L", "H", "U"} ->
    "met", "not met", "uninformative" (and "level only" for U). The rule is fixed here so that the
    wording cannot be chosen after the outcomes are known. An uninformative set is never counted
    with the sets that missed their bars (review finding statistics-5):
      incomplete               a verdict is missing, or every set is uninformative
      all sets                 every one of the seven verdicts is "met"
      seen families only       A, A-orbit, D, C2, L, H are "met" and U is not
      catalogue families only  A, A-orbit, D, C2 are "met" and L, H and U are all "not met"
                               (a generated set that met its bars, was "level only" or was
                               uninformative sends the pattern to "mixed": findings repairs-R1 and
                               coldread-H1 of the last check before the freeze)
      none                     every one of the seven verdicts is "not met"
      mixed                    anything else (no summary is given)"""
    v = {k: verdicts.get(k) for k in CONCLUSION_SETS}
    listing = "; ".join(f"{k}: {v[k] if v[k] else 'not analysed'}" for k in CONCLUSION_SETS)
    cat = all(v[k] == "met" for k in ["A", "A-orbit", "D", "C2"])
    seen = cat and v["L"] == "met" and v["H"] == "met"
    if any(v[k] is None for k in CONCLUSION_SETS) or all(v[k] == "uninformative" for k in CONCLUSION_SETS):
        pattern = "incomplete"
    elif seen and v["U"] == "met":
        pattern = "all sets"
    elif seen:
        pattern = "seen families only"
    elif cat and all(v[k] == "not met" for k in ("L", "H", "U")):
        pattern = "catalogue families only"
    elif all(v[k] == "not met" for k in CONCLUSION_SETS):
        pattern = "none"
    else:
        pattern = "mixed"
    others = "; ".join(f"{k}: {v[k] if v[k] else 'not analysed'}" for k in (["L", "H", "U"] if pattern == "catalogue families only" else CONCLUSION_SETS))
    text = CONCLUSIONS[pattern].format(N=f"{horizon_periods:,}", U=U_WORDS.get(v["U"], str(v["U"])), others=others)
    return {"pattern": pattern, "sentence": text, "verdicts": v, "listing": listing}


# --------------------------------------------------------------------------------------------
# the analysis of one set
# --------------------------------------------------------------------------------------------
def _candidate_block(S: Scorer, W1, cand, boots, W1e, ref_rhos):
    """Point values and intervals of one candidate on the scored population."""
    E = S.E
    sc = S.scope
    if cand == SINGLE:
        near = float(S.near(W1, SINGLE)[0])
        cut = float(S.best_cut(W1)[0])
        p = np.full(E.n_orb, cut)
        med = float(S.x_single(W1, 50)[0])
        hw = float((S.x_single(W1, 84)[0] - S.x_single(W1, 16)[0]) / 2)
        ba_pairs = [float(v[0]) for v in S.ba_pairs_single(W1)]
        ba_pairs_x = [float(v[0]) for v in S.ba_pairs_single(W1, True, W1e)]
        n_scored = int(((E.code == 0) & sc).sum())
        out = {"cut": cut, "n_abstain": 0, "n_infinite": 0}
    else:
        p = S.preds[cand]
        near = float(S.near(W1, cand)[0])
        med = float(S.x_percentile(W1, cand, 50)[0])
        hw = float((S.x_percentile(W1, cand, 84)[0] - S.x_percentile(W1, cand, 16)[0]) / 2)
        ba_pairs = [float(v[0]) for v in S.ba_pairs(W1, cand)]
        ba_pairs_x = [float(v[0]) for v in S.ba_pairs(W1, cand, True, W1e)]
        n_scored = int((~np.isnan(S.xs[cand]) & sc).sum())
        out = {"n_abstain": int((np.isnan(p) & sc).sum()), "n_infinite": int((np.isinf(p) & sc).sum())}
    out.update(near_accuracy=near, near_right=int(round(near * float((E.n_near * sc).sum()))) if cand == SINGLE else int((S.k[cand] * sc).sum()),
               median_x=med, half_width_x=hw, n_x=n_scored,
               all_pairs={"sensitivity": ba_pairs[0], "specificity": ba_pairs[1], "balanced_accuracy": ba_pairs[2]},
               all_pairs_with_negative_controls={"sensitivity": ba_pairs_x[0], "specificity": ba_pairs_x[1], "balanced_accuracy": ba_pairs_x[2]})
    if cand != SINGLE:
        pr = np.where(np.isinf(p), 1e300, p)
        ok = sc & ~np.isnan(pr)
        out["spearman_all"] = spearman(pr[ok], E.rho50[ok])
        ins = ok & (E.code == 0)
        out["spearman_inside"] = spearman(pr[ins], E.rho50[ins])
        x = S.xs[cand][sc]
        x = x[~np.isnan(x)]
        out["n_off_factor_3"] = int((np.abs(x) > math.log10(3)).sum())
        out["n_within_factor_2"] = int((np.abs(x) <= math.log10(2)).sum())
        # the same median with a radius outside the ladder entered at its coded value (reported
        # only: it shows whether leaving those orbits out moves the level)
        okc = sc & np.isfinite(p) & (p > 0)
        out["median_x_with_coded_radii"] = float(np.median(np.log10(E.rho50[okc] / p[okc]))) if okc.any() else None
    for name, (W, We) in boots.items():
        if cand == SINGLE:
            out[f"near_accuracy_ci_{name}"] = interval(S.near(W, SINGLE))
            out[f"median_x_ci_{name}"] = interval(S.x_single(W, 50))
        else:
            out[f"near_accuracy_ci_{name}"] = interval(S.near(W, cand))
            out[f"median_x_ci_{name}"] = interval(S.x_percentile(W, cand, 50))
            out[f"half_width_x_ci_{name}"] = interval((S.x_percentile(W, cand, 84) - S.x_percentile(W, cand, 16)) / 2)
    out["orbit_level"] = {}
    for rho in ref_rhos:
        if cand == SINGLE:
            sens, spec, ba = (float(v[0]) for v in S.ba_ref_all_yes(W1, W1e, rho))
            cm = (W1 * S.scope) @ E.confusion_at(np.full(E.n_orb, np.inf), rho)
            # one radius at one distance says yes for every in-scope orbit or for none; the
            # better of the two is reported
            if not (ba >= 0.5):
                sens, spec, ba = 0.0, 1.0, 0.5
            # in scope alone: cm[0, 0] orbits are measured yes and cm[0, 1] measured no; one radius is right for the larger group
            e = {"sensitivity": sens, "specificity": spec, "balanced_accuracy": ba, "note": "best of 'every in-scope orbit yes' and 'none yes'",
                 "in_scope_only": {"right": int(max(cm[0, 0], cm[0, 1])), "orbits": int(cm[0].sum()),
                                   "share_right": float(max(cm[0, 0], cm[0, 1]) / cm[0].sum()) if cm[0].sum() else None}}
            for name, (W, We) in boots.items():
                e[f"balanced_accuracy_ci_{name}"] = interval(np.maximum(S.ba_ref_all_yes(W, We, rho)[2], 0.5))
        else:
            sens, spec, ba = (float(v[0]) for v in S.ba_ref(W1, cand, W1e, rho))
            cm = (W1 * S.scope) @ E.confusion_at(p, rho)
            e = {"sensitivity": sens, "specificity": spec, "balanced_accuracy": ba,
                 "in_scope_confusion_tp_fp_tn_fn": [int(v) for v in cm[0]]}
            ins_s, ins_p, ins_b = balanced(cm)
            e["in_scope_only"] = {"sensitivity": float(ins_s[0]), "specificity": float(ins_p[0]), "balanced_accuracy": float(ins_b[0]),
                                  "right": int(cm[0, 0] + cm[0, 2]), "orbits": int(cm[0].sum()),
                                  "share_right": float((cm[0, 0] + cm[0, 2]) / cm[0].sum()) if cm[0].sum() else None}
            for name, (W, We) in boots.items():
                e[f"balanced_accuracy_ci_{name}"] = interval(S.ba_ref(W, cand, We, rho)[2])
        out["orbit_level"][f"{rho:g}"] = e
    return out


def _x_law(E, X, scope, band_labels, near_P, near_C0):
    """Reported with no bar (review finding statistics-2; sets H and U). Two rules that know the
    family parameter X and the outcomes of the set, and nothing of the single orbit:
      power law    log10 rho_50 = a + b log10 X, least squares over the in-scope orbits with a
                   radius inside the ladder; scored on every near pair of the in-scope orbits;
      band radius  one radius per registered band of X, each the cut with the most near pairs
                   right inside its band (orbits outside every band form one more group).
    Both are fitted on the outcomes they are scored on, as C0 is. None when fewer than 3 orbits
    can be fitted."""
    X = np.asarray(X, float)
    okx = np.isfinite(X) & (X > 0)
    fit = scope & okx & (E.code == 0)
    tot = float((E.n_near * scope).sum())
    if fit.sum() < 3 or tot <= 0:
        return None
    b, a = np.polyfit(np.log10(X[fit]), np.log10(E.rho50[fit]), 1)
    with np.errstate(invalid="ignore", divide="ignore"):
        pred = np.where(okx, 10.0 ** (a + b * np.log10(np.where(okx, X, 1.0))), np.nan)
    right = float((E.near_right(pred) * scope).sum())
    lab = np.array(["no band" if k is None else str(k) for k in band_labels], dtype=object)
    band_right, bands = 0.0, {}
    for L_ in dict.fromkeys(lab[scope]):
        gm = scope & (lab == L_)
        k = E.kcut[gm].sum(axis=0)
        band_right += float(k.max())
        bands[L_] = {"orbits": int(gm.sum()), "radius": float(E.cuts[int(k.argmax())]), "near_pairs_right": int(k.max())}
    return {"what": "rules that know the period ratio X and the outcomes of the set; reported, no bar",
            "log10_rho50_equals_a_plus_b_log10_X": {"a": float(a), "b": float(b), "orbits_fitted": int(fit.sum())},
            "near_accuracy_power_law_in_X": right / tot, "near_accuracy_one_radius_per_band": band_right / tot, "bands": bands,
            "near_accuracy_P": near_P, "near_accuracy_C0": near_C0}


def _bars_without(E, preds, scope, extra, ref, D, W1, mask):
    """The statistics of the deciding bars with the orbits of `mask` left out (reported, no bar)."""
    m = np.asarray(mask, bool)
    if (scope & ~m).sum() < 3:
        return {}
    S2 = Scorer(E, preds, scope & ~m, extra & ~m, ref)
    st = {k: float(v[0]) for k, v in S2.bar_statistics(np.ones((1, E.n_orb)), np.ones((1, E.n_orb))).items()}
    out = {b["id"]: {"observed": st.get(b["statistic"]), "would_meet": _met(st.get(b["statistic"]), b["op"], b["value"])} for b in D["bars"]}
    ob = D.get("orbit_level_bar")
    if ob and ref is not None:
        out[ob["id"]] = {"observed": st.get(ob["statistic"]), "would_meet": _met(st.get(ob["statistic"]), ob["op"], ob["value"])}
    return out


#: columns of the pipeline that mark an orbit the protocol asks to be reported apart: (column,
#: value that marks it, what it means). "Reported apart" means listed and counted; the orbit
#: stays in every deciding statistic (PROTOCOL_ROUND3.md section 3.8; review finding statistics-4).
APART_FLAGS = (
    ("P_infinite", 1, "rho_geo found no limit; P is then the cap alone"),
    ("E_perp_report_apart", 1, "more than 8 turning points of the shape curve among the phases behind E_perp"),
    ("twist_shifted_start", 1, "the stored twist was taken from a shifted starting point"),
    ("twist_after_the_label_of_the_state_used", 1, "the twist was computed in a second pass, after the label of the state used"),
    ("verdict_equals_stored", 0, "the verdict computed after the freeze differs from the label stored by opening 1 (set A)"),
    ("km_agree", 0, "the three calculations of K and m disagree (P abstains)"),
    ("named_under_data", 1, "the candidate is named in a file under data/ that the exclusion search did not read (set C2)"),
)


def _flag_blocks(o, rows, ids, E, preds, scope, extra, ref, D, W1):
    out = {}
    for col, mark, what in APART_FLAGS:
        if col not in o.columns:
            out[col] = {"what": what, "column_in_the_table": False}
            continue
        v_all = pd.to_numeric(o[col], errors="coerce").to_numpy(float)
        m_all = v_all == mark
        m = m_all[rows]
        e = {"what": what, "column_in_the_table": True, "orbits_in_the_table": int(m_all.sum()), "in_scope_scored": int((m & scope).sum()),
             "negative_controls_scored": int((m & extra).sum()), "orbit_ids": [ids[i] for i in np.flatnonzero(m_all)]}
        if (m & (scope | extra)).any():
            e["bars_without_them"] = _bars_without(E, preds, scope, extra, ref, D, W1, m)
        out[col] = e
    if "smallest_mismatch_A_other_K" in o.columns:        # review finding code-12: how wide the margin of the K threshold was
        mm = pd.to_numeric(o["smallest_mismatch_A_other_K"], errors="coerce").to_numpy(float)[rows][scope]
        mm = mm[np.isfinite(mm)]
        out["K_threshold_margin"] = {"what": "smallest state mismatch at a rejected number of circuits over the in-scope orbits (threshold 1e-4)",
                                     "smallest": float(mm.min()) if len(mm) else None, "orbits": int(len(mm))}
    return out


def second_measurement_check(ids, s_main: pd.DataFrame, s_long: pd.DataFrame, cfg: dict) -> dict:
    """Set U: the registered second measurement of the rungs around the fall at the long horizon
    (same neighbours). For every in-scope orbit with rows in the long table, rho_50 is read on
    the rungs of its long curve, from the long table and from the main table restricted to the
    same rungs; change = log10(rho_50 long / rho_50 main) when both are inside those rungs.
    passed: at least cfg["min_scored"] orbits scored and abs(median change) at most
    cfg["max_abs_median_change"]."""
    ids = [i for i in ids if i in set(s_long["orbit"])]
    out = {"main_periods": cfg["main"], "long_periods": cfg["long"], "planned_orbits": cfg.get("planned_orbits"),
           "in_scope_orbits_with_a_long_curve": len(ids), "changes": {}}
    ch = []
    for i in ids:
        gl = s_long[s_long["orbit"] == i].sort_values("rho")
        gm = s_main[s_main["orbit"] == i].sort_values("rho")
        km = {round(math.log10(r), 9): (k, n) for r, k, n in zip(gm["rho"], gm["n_regular"], gm["n"])}
        rr, sl, sm = [], [], []
        for r, k, n in zip(gl["rho"], gl["n_regular"], gl["n"]):
            key = round(math.log10(r), 9)
            if key in km and n > 0:
                rr.append(float(r))
                sl.append(k / n)
                sm.append(km[key][0] / km[key][1])
        if len(rr) < 2:
            out["changes"][str(i)] = None
            continue
        (vl, cl), (vm, cm) = read_rho50(rr, sl), read_rho50(rr, sm)
        if cl == 0 and cm == 0:
            d = math.log10(vl / vm)
            ch.append(d)
            out["changes"][str(i)] = d
        else:
            out["changes"][str(i)] = None
    out["orbits_scored"] = len(ch)
    out["median_change_log10_rho50"] = float(np.median(ch)) if ch else None
    out["largest_abs_change"] = float(np.max(np.abs(ch))) if ch else None
    if len(ch) < cfg["min_scored"]:
        out["passed"] = False
        out["why"] = f"the second measurement at {cfg['long']} periods gives a change of the radius for {len(ch)} orbits, fewer than {cfg['min_scored']}"
    elif abs(out["median_change_log10_rho50"]) > cfg["max_abs_median_change"]:
        out["passed"] = False
        out["why"] = (f"between {cfg['main']} and {cfg['long']} periods the median change of log10 rho_50 is {out['median_change_log10_rho50']:+.3f} decades on {len(ch)} orbits, "
                      f"more than {cfg['max_abs_median_change']} in size")
    else:
        out["passed"] = True
    return out


def analyse(orbits: pd.DataFrame, shares: pd.DataFrame, set_name: str, shares_long: pd.DataFrame | None = None,
            n_boot: int = N_BOOT, n_perm: int = N_PERM, design: dict | None = None, horizon_periods: int | None = None,
            planned_neighbours: int | None = None, selection_counts: dict | None = None) -> dict:
    """Every registered statistic of one set. `design` replaces REGISTERED[set_name] (used by the
    tests and by the development stand-ins); the frozen run passes none.
    planned_neighbours: the registered number of neighbours per rung (from the config; a test run
    passes 32). Without it the largest count seen at a rung stands in (tables without a config).
    selection_counts: the counts that stage 1 wrote for the set (tables_meta.json, key
    selection_counts): how many linearly stable candidates were examined and how many of them
    were out of scope, and how many predictions failed on a candidate that the labeller did not
    find linearly unstable. They enter the sentence and the 5 % rule of section 7.7."""
    D = dict(REGISTERED[set_name]) if design is None else dict(design)
    _, pinfo = with_primary(orbits)
    o, s = normalise_tables(orbits, shares)
    ids = o["orbit"].tolist()
    rungs, share, ncount = share_matrix(ids, s)
    measured_any = ~np.isnan(share).all(axis=1)
    res = {"version": VERSION, "set": set_name, "title": D.get("title"), "kind": D.get("kind"),
           "label": "v2", "horizon_periods": horizon_periods, "seed": SEED, "n_boot": n_boot, "n_perm": n_perm,
           "interval_level_percent": INTERVAL[1] - INTERVAL[0],
           "rungs": rungs.tolist(), "design": {k: v for k, v in D.items() if k not in ("title", "kind")}, "primary": pinfo}

    # ---- groups --------------------------------------------------------------------------------
    stable = o["linearly_stable"].to_numpy()
    verdict = o["verdict"].astype(str).to_numpy()
    undecided = verdict == "undecided"
    scope_flag = o["in_scope"].to_numpy()
    short = o["short_horizon_only"].to_numpy() & stable & ~scope_flag
    other_out = stable & ~scope_flag & ~short
    unstable = ~stable & ~undecided

    # ---- technical failures: an orbit for which a planned neighbour has no result -------------
    # (the pipeline writes no share at all for such an orbit; a table from elsewhere is held to
    # the same rule through the count of each rung)
    planned = np.where(ncount > 0, ncount, np.nan)
    planned = np.nanmax(np.where(measured_any[:, None], planned, np.nan), axis=0) if measured_any.any() else np.zeros(len(rungs))
    if planned_neighbours is not None:
        planned = np.full(len(rungs), float(planned_neighbours))
    # (a development stand-in whose orbits were measured on ladders of different length passes
    # require_full_ladder = False; the registered designs require every rung)
    short_rung = (ncount > 0) & (ncount < D.get("min_neighbours_share", MIN_NEIGHBOURS_SHARE) * planned[None, :])
    if D.get("require_full_ladder", True):
        short_rung |= (ncount == 0)                  # a rung of the set's ladder without a row
    tech_fail = short_rung.any(axis=1) | ~measured_any
    # a linearly stable orbit out of scope that the design does not measure is counted, not failed
    not_measured_by_design = ~measured_any & stable & ~scope_flag & ~short
    tech_fail &= ~not_measured_by_design
    res["planned_neighbours_per_rung"] = [None if np.isnan(v) else int(v) for v in planned]

    # the engine holds the measured orbits only; failed orbits are left out of every statistic
    keep = measured_any & ~tech_fail
    rows = np.flatnonzero(keep)
    if len(rows) == 0:
        why = ["no orbit has a complete share curve"]
        res["counts"] = {"orbits_in_table": int(len(o)), "in_scope": int(scope_flag.sum()), "in_scope_scored": 0,
                         "technical_failures_all": int(tech_fail.sum())}
        res["informative"] = {"set": False, "why_not": why, "share_radii_outside_ladder": 1.0, "share_technical_failures": 1.0}
        res["verdict"] = {"set": "uninformative", "sentence": SENTENCES.get((set_name, "uninformative"), "{why}").format(why=why[0])}
        return res
    E = Engine(rungs, share[rows])
    scope = (scope_flag & keep)[rows]
    extra = (unstable & keep)[rows]
    preds = {}
    cands = [PRIMARY, COMPARATOR, UNCAPPED] + [c for c in REPORTED if c in o.columns]
    for c in cands:
        p = pd.to_numeric(o[c], errors="coerce").to_numpy(float)[rows].copy()
        p[~stable[rows]] = 0.0                       # linearly unstable: "not regular at any rung"
        p[undecided[rows]] = np.nan
        preds[c] = p
    c3_value = None if D.get("c3") is None else float(D["c3"])
    if FIXED in o.columns:
        # the pipeline writes C3 with the predictions (one number for the set, hashed before any neighbour run)
        col = pd.to_numeric(o[FIXED], errors="coerce").to_numpy(float)
        vals = np.unique(col[stable & np.isfinite(col) & (col > 0)])
        res["c3"] = {"registered_here": c3_value, "values_in_the_column": [float(v) for v in vals[:5]], "distinct_values_in_the_column": int(len(vals))}
        if len(vals) == 1:
            res["c3"]["column_equals_registered"] = bool(c3_value is not None and abs(vals[0] - c3_value) <= 1e-9 * c3_value)
            c3_value = float(vals[0])
        res["c3"]["used"] = c3_value
    else:
        res["c3"] = {"registered_here": c3_value, "used": c3_value, "note": "the orbit table has no column C3"}
    D["c3"] = c3_value
    if c3_value is not None:
        p = np.full(len(rows), c3_value)
        p[~stable[rows]] = 0.0
        preds[FIXED] = p
    n_scope = int(scope.sum())
    ref = D.get("reference_rho")
    ref_from_outcomes = isinstance(ref, str)
    if ref_from_outcomes:                            # set U: the rung nearest the median measured radius (reported reading only)
        ins = scope & (E.code == 0)
        ref = float(E.rungs[int(np.argmin(np.abs(np.log10(E.rungs / np.median(E.rho50[ins])))))]) if ins.any() else None
    ref_not_a_rung = None
    if ref is not None and abs(math.log10(E.rungs[int(np.argmin(np.abs(np.log10(E.rungs / ref))))] / ref)) > REF_TOLERANCE_DEX:
        # never a crash after the runs: the orbit-level reading is then not made, and a bar on it is uninformative
        ref_not_a_rung, ref = ref, None
    S = Scorer(E, preds, scope, extra, ref)

    res["counts"] = {
        "orbits_in_table": int(len(o)), "linearly_stable": int(stable.sum()), "linearly_unstable": int(unstable.sum()),
        "undecided": int(undecided.sum()), "in_scope": int(scope_flag.sum()), "short_horizon_only": int(short.sum()),
        "other_out_of_scope_linearly_stable": int(other_out.sum()),
        "out_of_scope_linearly_stable_not_measured": int(not_measured_by_design.sum()),
        "technical_failures_in_scope": int((tech_fail & scope_flag).sum()),
        "technical_failures_all": int(tech_fail.sum()),
        "technical_failure_ids": [ids[i] for i in np.flatnonzero(tech_fail)],
        "in_scope_scored": n_scope, "negative_controls_scored": int(extra.sum()),
        "in_scope_radius_below_ladder": int(((E.code == -1) & scope).sum()),
        "in_scope_radius_inside_ladder": int(((E.code == 0) & scope).sum()),
        "in_scope_radius_above_ladder": int(((E.code == 1) & scope).sum()),
        "near_pairs_in_scope": int((E.n_near * scope).sum()),
        "near_pairs_in_scope_measured_yes": int(((E.near & E.z).sum(axis=1) * scope).sum()),
    }
    if "n_technical" in s.columns:
        in_sc = s["orbit"].isin([ids[rows[i]] for i in np.flatnonzero(scope)])
        res["counts"]["neighbours_in_scope"] = int(s.loc[in_sc, "n"].sum())
        res["counts"]["neighbours_in_scope_with_a_technical_label"] = int(s.loc[in_sc, "n_technical"].sum())
    for c in cands:
        res["counts"][f"abstentions_{c}"] = int((np.isnan(preds[c]) & scope).sum())
        res["counts"][f"infinite_{c}"] = int((np.isinf(preds[c]) & scope).sum())
    with np.errstate(invalid="ignore"):
        res["counts"]["cap_binds_in_scope"] = int((scope & (preds[PRIMARY] < preds[UNCAPPED])).sum())
    for col in ("km_agree", "P_abstains"):           # reported when the pipeline supplies them
        if col in o.columns:
            v = pd.to_numeric(o[col], errors="coerce").to_numpy(float)[rows]
            res["counts"][f"in_scope_with_{col}_equal_to_0" if col == "km_agree" else f"in_scope_with_{col}_equal_to_1"] = int((scope & (v == (0 if col == "km_agree" else 1))).sum())

    # ---- cross-check of rho_50 against the table's own column ------------------------------------
    if "rho50" in o.columns:
        t = pd.to_numeric(o["rho50"], errors="coerce").to_numpy(float)[rows]
        has = ~np.isnan(t)
        rel = np.abs(t[has] - E.rho50[has]) / E.rho50[has]
        chk = {"largest_relative_difference": float(rel.max()) if len(rel) else None, "n_compared": int(has.sum())}
        if "rho50_code" in o.columns:
            tc = pd.to_numeric(o["rho50_code"], errors="coerce").to_numpy(float)[rows]
            chk["codes_that_differ"] = int((tc[has] != E.code[has]).sum())
        chk["consistent"] = bool((chk["largest_relative_difference"] or 0) < 1e-9 and chk.get("codes_that_differ", 0) == 0)
        res["rho50_check_against_table"] = chk

    # ---- is the set informative? ------------------------------------------------------------------
    why = []
    if n_scope < D["min_in_scope"]:
        why.append(f"{n_scope} in-scope orbits scored, fewer than {D['min_in_scope']}")
    share_out = float(((E.code != 0) & scope).sum() / n_scope) if n_scope else 1.0
    if share_out > MAX_SHARE_OUTSIDE_LADDER:
        why.append(f"{share_out:.2f} of the in-scope radii lie outside the ladder, more than one third")
    n_sc_all = int(scope_flag.sum())
    share_tech = float((tech_fail & scope_flag).sum() / n_sc_all) if n_sc_all else 0.0
    if share_tech > MAX_SHARE_TECHNICAL:
        why.append(f"{share_tech:.2f} of the in-scope orbits failed technically, more than {MAX_SHARE_TECHNICAL:.2f}")
    res["informative"] = {"set": True, "why_not": why, "share_radii_outside_ladder": share_out, "share_technical_failures": share_tech}
    n_inside = int(((E.code == 0) & scope).sum())
    if D.get("min_inside_ladder") is not None and n_inside < D["min_inside_ladder"]:
        why.append(f"{n_inside} in-scope orbits have a radius inside the ladder, fewer than {D['min_inside_ladder']}")
    if D.get("top_rung_rule") and n_scope:
        tr = D["top_rung_rule"]
        top = E.share[:, -1]
        k_top = int((scope & E.meas[:, -1] & (top > tr["share_above"])).sum())
        res["informative"]["top_rung"] = {"rung": float(E.rungs[-1]), "in_scope_orbits_with_share_above": k_top, "share_above": tr["share_above"],
                                          "share_of_orbits": k_top / n_scope}
        if k_top / n_scope > tr["max_share_of_orbits"]:
            why.append(f"for {k_top} of {n_scope} in-scope orbits the share at the top rung ({E.rungs[-1]:g}) is above {tr['share_above']}, more than {tr['max_share_of_orbits']:.2f} of the orbits")
    if D.get("second_measurement"):
        if shares_long is None:
            res["second_measurement"] = {"passed": False, "why": f"the registered second measurement at {D['second_measurement']['long']} periods is missing"}
        else:
            _, sl = normalise_tables(orbits, shares_long)
            res["second_measurement"] = second_measurement_check([ids[rows[i]] for i in np.flatnonzero(scope)], s, sl, D["second_measurement"])
        if not res["second_measurement"]["passed"]:
            why.append(res["second_measurement"]["why"])
    res["informative"]["set"] = not why
    if n_scope < 3:
        res["verdict"] = {"set": "uninformative", "sentence": SENTENCES[(set_name, "uninformative")].format(why="; ".join(why))} if (set_name, "uninformative") in SENTENCES else {"set": "uninformative"}
        return res

    # ---- weights: point, bootstrap over orbits, bootstrap over mass cells ------------------------
    n = E.n_orb
    W1 = np.ones((1, n))
    mem_s, mem_x = np.flatnonzero(scope), np.flatnonzero(extra)
    rng = np.random.default_rng([SEED, 1])
    Wo = weights_orbits(rng, mem_s, n, n_boot)
    Wx = weights_orbits(rng, mem_x, n, n_boot)
    boots = {"orbits": (Wo, Wx)}
    cc = D.get("cell_coords") or []
    if cc and isinstance(cc[0], (list, tuple)):       # alternatives: the earliest pair in the list that the table holds
        cc = next((list(pair) for pair in cc if all(c in o.columns for c in pair)), list(cc[0]))
    if len(cc) == 2 and all(c in o.columns for c in cc) and n_scope >= 2 * CELLS_PER_SIDE ** 2:
        cell_s = mass_cells(o[cc[0]].to_numpy(float)[rows][mem_s], o[cc[1]].to_numpy(float)[rows][mem_s], [ids[rows[i]] for i in mem_s])
        cells = np.full(n, -1)
        cells[mem_s] = cell_s
        rng = np.random.default_rng([SEED, 2])
        Wc = weights_cells(rng, mem_s, cells, n, n_boot)
        boots["mass_cells"] = (Wc, weights_orbits(rng, mem_x, n, n_boot))
        res["mass_cells"] = {"coordinates": cc, "cells": int(len(np.unique(cell_s))),
                             "orbits_per_cell_min_max": [int(np.bincount(cell_s).min()), int(np.bincount(cell_s).max())]}
    else:
        res["mass_cells"] = {"coordinates": cc, "cells": 0, "note": "block bootstrap not computed (coordinates missing or too few orbits)"}

    ref_rhos = ([ref] if ref is not None else []) + list(D.get("reported_rhos") or [])
    ref_rhos = [r for r in ref_rhos if abs(math.log10(E.rungs[int(np.argmin(np.abs(np.log10(E.rungs / r))))] / r)) <= REF_TOLERANCE_DEX]

    # ---- candidates ------------------------------------------------------------------------------
    res["candidates"] = {}
    for c in list(preds) + [SINGLE]:
        res["candidates"][c] = _candidate_block(S, W1, c, boots, W1, ref_rhos)
        res["candidates"][c]["label"] = LABELS.get(c, c)
    res["candidates_not_supplied"] = [c for c in REPORTED if c not in o.columns]

    # ---- paired differences in the share of near pairs right, P minus each -----------------------
    res["paired"] = {}
    for c in [COMPARATOR, UNCAPPED, SINGLE] + [k for k in preds if k not in (PRIMARY, COMPARATOR, UNCAPPED)]:
        e = {"difference": float(S.near(W1, PRIMARY)[0] - S.near(W1, c)[0])}
        for name, (W, _) in boots.items():
            d = S.near(W, PRIMARY) - S.near(W, c)
            e[f"ci_{name}"] = interval(d)
            e[f"share_of_resamples_above_0_{name}"] = float(np.mean(d > 0))
        res["paired"][f"P_minus_{c}"] = e
    # differences of abs(median x) and of the half width, P minus C1 (reported, no bar)
    e = {}
    for name, (W, _) in boots.items():
        dm = np.abs(S.x_percentile(W, PRIMARY, 50)) - np.abs(S.x_percentile(W, COMPARATOR, 50))
        dh = ((S.x_percentile(W, PRIMARY, 84) - S.x_percentile(W, PRIMARY, 16)) - (S.x_percentile(W, COMPARATOR, 84) - S.x_percentile(W, COMPARATOR, 16))) / 2
        e[f"abs_median_x_ci_{name}"] = interval(dm)
        e[f"half_width_x_ci_{name}"] = interval(dh)
    e["abs_median_x"] = abs(res["candidates"][PRIMARY]["median_x"]) - abs(res["candidates"][COMPARATOR]["median_x"])
    e["half_width_x"] = res["candidates"][PRIMARY]["half_width_x"] - res["candidates"][COMPARATOR]["half_width_x"]
    res["paired"]["level_P_minus_C1"] = e
    if "mass_cells" in boots:
        wd = {}
        for key in ["P_minus_" + COMPARATOR, "P_minus_" + SINGLE]:
            a, b = res["paired"][key]["ci_orbits"], res["paired"][key]["ci_mass_cells"]
            wd[key] = float((b[1] - b[0]) / (a[1] - a[0])) if a[1] > a[0] else None
        a, b = res["candidates"][PRIMARY]["median_x_ci_orbits"], res["candidates"][PRIMARY]["median_x_ci_mass_cells"]
        wd["median_x_P"] = float((b[1] - b[0]) / (a[1] - a[0])) if a[1] > a[0] else None
        a, b = res["candidates"][PRIMARY]["near_accuracy_ci_orbits"], res["candidates"][PRIMARY]["near_accuracy_ci_mass_cells"]
        wd["near_P"] = float((b[1] - b[0]) / (a[1] - a[0])) if a[1] > a[0] else None
        res["interval_width_mass_cells_over_orbits"] = wd

    # ---- predictions shuffled among the in-scope orbits (reported, no bar) -----------------------
    rng = np.random.default_rng([SEED, 3])
    obs = float(S.near(W1, PRIMARY)[0])
    tot = float((E.n_near * scope).sum())
    acc = np.empty(n_perm)
    for b in range(n_perm):
        p = preds[PRIMARY].copy()
        p[mem_s] = p[mem_s][rng.permutation(len(mem_s))]
        acc[b] = (E.near_right(p) * scope).sum() / tot
    res["shuffled_predictions"] = {"near_accuracy_mean": float(acc.mean()), "near_accuracy_p95": float(np.percentile(acc, 95)),
                                   "share_of_shuffles_at_least_as_good": float((np.sum(acc >= obs - 1e-12) + 1) / (n_perm + 1)),
                                   "note": "the level of the predictions is kept; only their assignment to orbits is destroyed"}

    # ---- bars -------------------------------------------------------------------------------------
    stats = {k: float(v[0]) for k, v in S.bar_statistics(W1, W1).items()}
    stats["spread_log10_rho50"] = float(S.radius_spread(W1)[0])
    res["bar_statistics"] = stats
    bars = []
    no_radius = int(((np.isnan(preds[PRIMARY]) | np.isinf(preds[PRIMARY])) & scope).sum())
    # a candidate whose prediction failed in stage 1 and that the labeller did not find linearly
    # unstable was never measured; it counts here as an orbit without a finite radius of P
    sel_s = (selection_counts or {}).get("for_the_sentences") or {}
    n_failed = int(sel_s.get("predictions_failed_on_a_candidate_not_found_linearly_unstable") or 0)
    share_no_radius = (no_radius + n_failed) / (n_scope + n_failed)
    res["informative"]["share_in_scope_without_a_finite_radius_of_P"] = share_no_radius
    res["informative"]["predictions_failed_in_stage_1_counted_with_them"] = n_failed
    for b in D["bars"]:
        v = stats.get(b["statistic"])
        e = {**b, "observed": v, "met": _met(v, b["op"], b["value"])}
        if b["statistic"] in X_STATISTICS and share_no_radius > MAX_SHARE_NO_RADIUS:
            # x leaves out an orbit for which P gives no finite radius; a bar on x cannot be met
            # by leaving out more than this share
            e["met"] = False
            e["note"] = f"P gives no finite radius for {share_no_radius:.3f} of the in-scope orbits, more than {MAX_SHARE_NO_RADIUS}: the bar counts as not met"
        if b.get("role") == "second" and D.get("min_spread_for_second_bar") is not None and not (stats["spread_log10_rho50"] >= D["min_spread_for_second_bar"]):
            # where the measured radii hardly differ, no rule can be right more often than one radius
            e["met"] = False
            e["testable"] = False
            e["note"] = (f"the measured radii of the set span {_f(stats['spread_log10_rho50'], 2)} decades (16 % to 84 %), fewer than {D['min_spread_for_second_bar']}: "
                         "a bar on telling orbits apart cannot be tested and counts as not met")
        bars.append(e)
    res["bars"] = bars
    informative = res["informative"]["set"]
    all_met = all(b["met"] is True for b in bars)
    level_met = all(b["met"] is True for b in bars if b.get("role") == "level")
    if not informative:
        set_verdict = "uninformative"
    elif all_met:
        set_verdict = "met"
    elif D.get("level_only_outcome") and level_met:
        set_verdict = "level only"
    else:
        set_verdict = "not met"

    def _bar_text(sel):
        return "; ".join(f"{b['words']}: observed {_f(b['observed'], 3, b['statistic'].startswith('diff'))}" + (f" [{b['note']}]" if b.get("note") else "") for b in sel) or "-"
    sent = SENTENCES.get((set_name, set_verdict), "")
    N_txt = f"{horizon_periods:,}" if horizon_periods else "the registered number of"
    mx = stats.get("median_x_P")
    size_txt = "" if mx is None or math.isnan(mx) else (f"The median x was {mx:+.3f}: at the median P was too {'generous' if mx < 0 else 'strict'} by a factor {10 ** abs(mx):.2f}.")
    c3_txt = ""
    if FIXED in preds:
        c3x = float(S.x_percentile(W1, FIXED, 50)[0])
        c3_txt = f"One radius fixed from development data before the freeze ({float(D['c3']):g}) gave a median x of {_f(c3x, 3, True)}."
    sentence = sent.format(n=n_scope, N=N_txt, bars=_bar_text(bars), why="; ".join(why), size=size_txt, c3=c3_txt,
                           level=_bar_text([b for b in bars if b.get("role") == "level"]), second=_bar_text([b for b in bars if b.get("role") == "second"]))

    # ---- reported with no bar: readings that keep the sentence from being read too strongly ------
    # every orbit weighted alike (the pooled share weights an orbit by its number of near pairs)
    ow = {c: float(S.near_orbit_weighted(W1, c)[0]) for c in [PRIMARY, COMPARATOR, UNCAPPED, SINGLE] + ([FIXED] if FIXED in preds else [])}
    res["orbit_weighted_near_pairs"] = {"what": "mean over the in-scope orbits of (near pairs right / near pairs of the orbit); C0 with the cut that is best by this measure",
                                        "share": ow, "P_minus_C0": ow[PRIMARY] - ow[SINGLE], "pooled_P_minus_C0": stats["diff_P_C0"],
                                        "near_pairs_per_orbit_min_max": [int(E.n_near[scope].min()), int(E.n_near[scope].max())]}
    res["counts"]["in_scope_radii_outside_the_ladder"] = int(((E.code != 0) & scope).sum())
    if selection_counts:
        res["selection_counts"] = selection_counts
    # a law in the family parameter X, refitted on the outcomes (sets H and U)
    if D.get("x_law") and D["x_law"]["column"] in o.columns:
        band_lab = np.array(stratum_labels(o, D["x_law"].get("band_column", "X_band"), (D.get("strata") or {}).get(D["x_law"].get("band_column", "X_band"), {})), dtype=object)[rows]
        res["x_law"] = _x_law(E, pd.to_numeric(o[D["x_law"]["column"]], errors="coerce").to_numpy(float)[rows], scope, band_lab,
                              float(S.near(W1, PRIMARY)[0]), float(S.near(W1, SINGLE)[0]))
    # the nearest measured development orbit (sets A, D, C2)
    if NEAREST in preds:
        far = np.zeros(len(rows), bool)
        if "NN_band" in o.columns:
            far = scope & np.array([band_key(v) == NN_FAR for v in o["NN_band"].to_numpy(object)[rows]])
        xf = S.xs[PRIMARY][far]
        xf = xf[~np.isnan(xf)]
        steps = pd.to_numeric(o["NN_grid_steps"], errors="coerce").to_numpy(float)[rows][scope] if "NN_grid_steps" in o.columns else np.array([])
        res["nearest_development_orbit"] = {
            "near_accuracy_NN": float(S.near(W1, NEAREST)[0]), "near_accuracy_P": float(S.near(W1, PRIMARY)[0]),
            "median_x_NN": float(S.x_percentile(W1, NEAREST, 50)[0]), "half_width_x_NN": float((S.x_percentile(W1, NEAREST, 84)[0] - S.x_percentile(W1, NEAREST, 16)[0]) / 2),
            "half_width_x_P": stats["half_width_x_P"], "in_scope_orbits_more_than_10_grid_steps_away": int(far.sum()),
            "median_x_P_on_them": float(np.median(xf)) if len(xf) else None, "n_x_on_them": int(len(xf)),
            "grid_steps_p16_p50_p84": [float(v) for v in np.percentile(steps[np.isfinite(steps)], [16, 50, 84])] if np.isfinite(steps).any() else None}
    # orbits that the protocol asks to be listed apart: listed and counted here; they stay in every
    # deciding statistic, and the bar statistics are shown beside with those orbits left out
    res["reported_apart_flags"] = _flag_blocks(o, rows, ids, E, preds, scope, extra, ref, D, W1)
    ws = D.get("without_stratum")
    if ws and ws["column"] in o.columns:
        lab_ws = np.array([band_key(v) for v in o[ws["column"]].to_numpy(object)[rows]], dtype=object)
        m_ws = scope & (lab_ws == ws["level"])
        res["without_stratum"] = {"column": ws["column"], "level": ws["level"], "in_scope_orbits_of_the_level": int(m_ws.sum()),
                                  "bars_without_them": _bars_without(E, preds, scope, extra, ref, D, W1, m_ws)}
    if set_verdict != "uninformative":
        sel_c = (selection_counts or {}).get("for_the_sentences") or {}
        if sel_c.get("linearly_stable_candidates_examined") is not None:
            sentence += CLAUSES["scope"].format(w=sel_c["linearly_stable_candidates_examined"], k=sel_c.get("of_them_out_of_scope"))
        sentence += CLAUSES["censored"].format(n=n_scope, c=res["counts"]["in_scope_radii_outside_the_ladder"],
                                               xc=_f(res["candidates"][PRIMARY].get("median_x_with_coded_radii"), 3, True))
        if "without_stratum" in res and res["without_stratum"]["in_scope_orbits_of_the_level"]:
            bw = res["without_stratum"]["bars_without_them"]
            stat_of = {b["id"]: b["statistic"] for b in D["bars"]}
            sentence += CLAUSES["without_stratum"].format(m=res["without_stratum"]["in_scope_orbits_of_the_level"], level=ws["level"],
                                                          bars="; ".join(f"bar {k}: observed {_f(v['observed'], 3, stat_of.get(k, '').startswith('diff'))}"
                                                                         for k, v in bw.items()))
        if set_name == "D" and FIXED in preds:
            a3 = abs(float(S.x_percentile(W1, FIXED, 50)[0]))
            h3 = float((S.x_percentile(W1, FIXED, 84)[0] - S.x_percentile(W1, FIXED, 16)[0]) / 2)
            lim = {b["statistic"]: b["value"] for b in D["bars"]}
            ok3 = bool(a3 <= lim.get("abs_median_x_P", math.inf) and h3 <= lim.get("half_width_x_P", math.inf))
            res["c3_against_the_bars_on_x"] = {"abs_median_x": a3, "half_width_x": h3, "would_meet_the_bars_on_the_median_and_the_half_width": ok3}
            sentence += CLAUSES["c3_D"].format(c3=f"{float(D['c3']):g}", a=_f(a3), h=_f(h3), verb="would have met" if ok3 else "would not have met")
        if "nearest_development_orbit" in res:
            nd = res["nearest_development_orbit"]
            sentence += CLAUSES["nn"].format(s_nn=_f(nd["near_accuracy_NN"]), s_p=_f(nd["near_accuracy_P"]), h_nn=_f(nd["half_width_x_NN"]), h_p=_f(nd["half_width_x_P"]),
                                             far=nd["in_scope_orbits_more_than_10_grid_steps_away"], n=n_scope, x_far=_f(nd["median_x_P_on_them"], 3, True))
        if res.get("x_law"):
            xl = res["x_law"]
            sentence += CLAUSES["x_law"].format(s_x=_f(xl["near_accuracy_power_law_in_X"]), s_b=_f(xl["near_accuracy_one_radius_per_band"]),
                                                s_0=_f(xl["near_accuracy_C0"]), s_p=_f(xl["near_accuracy_P"]))
        if set_name == "L" and set_verdict == "not met" and level_met and not all(b["met"] is True for b in bars if b.get("role") == "second"):
            # only where the size bar was met and the second bar was not (finding coldread-H4)
            sentence += CLAUSES["L_power"]

    # ---- strata (defined before any neighbour run; reported beside the deciding statistics) ------
    res["strata"] = {}
    for col, spec in (D.get("strata") or {}).items():
        lab = np.array(stratum_labels(o, col, spec), dtype=object)[rows]
        levels = [k for k in dict.fromkeys(list((spec.get("expected") or {}).keys()) + sorted({k for k, m in zip(lab, scope) if m and k is not None}))]
        block = {"what": spec.get("what"), "in_scope_orbits_without_a_label": int(sum(1 for k, m in zip(lab, scope) if m and k is None)), "levels": {}}
        for li, lev in enumerate(levels):
            gm = scope & np.array([k == lev for k in lab])
            e = {"n": int(gm.sum()), "expected_in_advance": (spec.get("expected") or {}).get(lev)}
            if gm.sum() >= MIN_STRATUM:
                Sg = Scorer(E, preds, gm, None, None)
                e["radius_below_inside_above"] = [int(((E.code == k) & gm).sum()) for k in (-1, 0, 1)]
                e["candidates"] = {}
                for c in [PRIMARY, COMPARATOR, UNCAPPED] + ([FIXED] if FIXED in preds else []):
                    e["candidates"][c] = {"near_accuracy": float(Sg.near(W1, c)[0]), "median_x": float(Sg.x_percentile(W1, c, 50)[0]),
                                          "half_width_x": float((Sg.x_percentile(W1, c, 84)[0] - Sg.x_percentile(W1, c, 16)[0]) / 2),
                                          "n_x": int((~np.isnan(Sg.xs[c]) & gm).sum())}
                e["candidates"][SINGLE] = {"near_accuracy": float(Sg.near(W1, SINGLE)[0]), "cut": float(Sg.best_cut(W1)[0]),
                                           "note": "one radius refitted inside the stratum"}
                rng = np.random.default_rng([SEED, 10, list(D.get("strata")).index(col), li])
                Wg = weights_orbits(rng, np.flatnonzero(gm), n, min(n_boot, 2000))
                e["median_x_P_ci_orbits"] = interval(Sg.x_percentile(Wg, PRIMARY, 50))
            block["levels"][lev] = e
        res["strata"][col] = block
    q = D.get("large_displacement_qualifier")
    if q is not None and "large_displacement" in res["strata"]:
        lv = res["strata"]["large_displacement"]["levels"]
        k_large = (lv.get("yes") or {}).get("n", 0)
        res["large_displacement"] = {"in_scope_flagged": k_large, "share": k_large / n_scope, "qualifier_applies_above": q,
                                     "qualifier_applies": bool(k_large / n_scope > q)}
        if res["large_displacement"]["qualifier_applies"] and set_verdict != "uninformative":
            xs = ((lv.get("no") or {}).get("candidates") or {}).get(PRIMARY, {}).get("median_x")
            xl = ((lv.get("yes") or {}).get("candidates") or {}).get(PRIMARY, {}).get("median_x")
            sentence += QUALIFIER_LARGE_DISPLACEMENT.format(k=k_large, n=n_scope, m=n_scope - k_large, x_small=_f(xs, 3, True), x_large=_f(xl, 3, True))
    if "level_shift_median" in s.columns:
        # reported only: the median level shift of the draws at the rung nearest the measured radius
        lsm = {(a, round(math.log10(r), 9)): v for a, r, v in zip(s["orbit"], s["rho"], pd.to_numeric(s["level_shift_median"], errors="coerce"))}
        vals = []
        for i in np.flatnonzero(scope & (E.code == 0)):
            j = int(np.argmin(np.abs(np.log10(E.rungs / E.rho50[i]))))
            v = lsm.get((ids[rows[i]], round(math.log10(E.rungs[j]), 9)))
            if v is not None and np.isfinite(v):
                vals.append(float(v))
        if vals:
            res["level_shift_at_the_rung_nearest_the_measured_radius"] = {
                "orbits": len(vals), "p16_p50_p84_max": [float(np.percentile(vals, 16)), float(np.median(vals)), float(np.percentile(vals, 84)), float(np.max(vals))],
                "orbits_above_0.05": int(np.sum(np.array(vals) > 0.05)), "orbits_above_0.1": int(np.sum(np.array(vals) > 0.1)),
                "share_above_0.1": float(np.mean(np.array(vals) > 0.1))}
    res["verdict"] = {"set": set_verdict, "sentence": sentence}

    # what every other candidate would score against the same bars (reported, carries no verdict)
    alt = {}
    for c in [k for k in preds if k != PRIMARY]:
        S2 = Scorer(E, {PRIMARY: preds[c], COMPARATOR: preds[COMPARATOR]}, scope, extra, ref)
        st = {k: float(v[0]) for k, v in S2.bar_statistics(W1, W1).items()}
        alt[c] = {b["id"]: {"observed": st.get(b["statistic"]), "would_meet": _met(st.get(b["statistic"]), b["op"], b["value"])} for b in D["bars"]}
        if D.get("orbit_level_bar"):
            ob = D["orbit_level_bar"]
            alt[c][ob["id"]] = {"observed": st.get(ob["statistic"]), "would_meet": _met(st.get(ob["statistic"]), ob["op"], ob["value"])}
    res["other_candidates_against_the_same_bars"] = alt

    # ---- orbit-level outcome ----------------------------------------------------------------------
    if ref is not None:
        j = E.rung_index(ref)
        zs = E.z[:, j] & E.meas[:, j]
        n_yes_s, n_no_s = int((zs & scope).sum()), int((~zs & scope & E.meas[:, j]).sum())
        ol = {"reference_rho": ref, "rung_used": float(E.rungs[j]), "reference_chosen_from_the_outcomes": bool(ref_from_outcomes),
              "in_scope_measured_yes": n_yes_s, "in_scope_measured_no": n_no_s,
              "negative_controls_measured_yes": int((zs & extra).sum()), "negative_controls_measured_no": int((~zs & extra & E.meas[:, j]).sum()),
              "linear_stability_alone": dict(zip(["sensitivity", "specificity", "balanced_accuracy"], (float(v[0]) for v in S.ba_ref_all_yes(W1, W1))))}
        ol_why = []
        if min(n_yes_s, n_no_s) < D["min_class"]:
            ol_why.append(f"{min(n_yes_s, n_no_s)} in-scope orbits in the smaller outcome class, fewer than {D['min_class']}")
        ol["informative"] = not ol_why and informative
        ol["why_not"] = ol_why + ([] if informative else why)
        ob = D.get("orbit_level_bar")
        if ob:
            v = stats.get(ob["statistic"])
            ol["bar"] = {**ob, "observed": v, "met": _met(v, ob["op"], ob["value"])}
            vd = "uninformative" if not ol["informative"] else ("met" if ol["bar"]["met"] else "not met")
            ol["verdict"] = vd
            ba_in = (((res["candidates"][PRIMARY].get("orbit_level") or {}).get(f"{ref:g}") or {}).get("in_scope_only") or {}).get("balanced_accuracy")
            ol["in_scope_only_balanced_accuracy_P"] = ba_in
            ol["sentence"] = SENTENCES[(set_name + "-orbit", vd)].format(ref=ref, ba=_f(v), bar=ob["value"], why="; ".join(ol["why_not"]),
                                                                           N=N_txt, ba_in=_f(ba_in))
        res["orbit_level"] = ol

    elif ref_not_a_rung is not None:
        why_ref = f"the reference distance {ref_not_a_rung:g} is not a rung of the measured ladder"
        res["orbit_level_not_made"] = why_ref
        ob = D.get("orbit_level_bar")
        if ob:
            res["orbit_level_not_made_verdict"] = {"bar": {**ob, "observed": None, "met": None}, "verdict": "uninformative", "why_not": [why_ref],
                                                   "sentence": SENTENCES[(set_name + "-orbit", "uninformative")].format(ref=ref_not_a_rung, why=why_ref)}

    # ---- groups reported apart --------------------------------------------------------------------
    res["reported_apart"] = {}
    for gname, gmask in [("short_horizon_only", short), ("other_out_of_scope_linearly_stable", other_out)]:
        gm = (gmask & keep)[rows]
        if gm.sum() == 0:
            res["reported_apart"][gname] = {"n": 0}
            continue
        Sg = Scorer(E, preds, gm, None, None)
        e = {"n": int(gm.sum()), "radius_below_inside_above": [int(((E.code == k) & gm).sum()) for k in (-1, 0, 1)], "candidates": {}}
        for c in preds:
            e["candidates"][c] = {"near_accuracy": float(Sg.near(W1, c)[0]), "median_x": float(Sg.x_percentile(W1, c, 50)[0]),
                                  "half_width_x": float((Sg.x_percentile(W1, c, 84)[0] - Sg.x_percentile(W1, c, 16)[0]) / 2),
                                  "n_x": int((~np.isnan(Sg.xs[c]) & gm).sum())}
        e["candidates"][SINGLE] = {"near_accuracy": float(Sg.near(W1, SINGLE)[0])}
        res["reported_apart"][gname] = e
    if extra.sum():
        zz = (E.z & E.meas)[extra]
        res["reported_apart"]["negative_controls"] = {
            "n": int(extra.sum()), "orbits_with_a_rung_at_least_half_regular": int(zz.any(axis=1).sum()),
            "pairs": int(E.meas[extra].sum()), "pairs_at_least_half_regular": int(zz.sum()),
            "by_rung_orbits_at_least_half_regular": {f"{r:g}": int(v) for r, v in zip(E.rungs, zz.sum(axis=0))}}

    # ---- horizon hypothesis (set D; secondary) -----------------------------------------------------
    if D.get("horizon") and shares_long is not None:
        x_in = {c: S.xs[c][scope & ~np.isnan(S.xs[c])] for c in (PRIMARY, COMPARATOR, UNCAPPED)}
        res["horizon"] = horizon_hypothesis(o, s, shares_long, D["horizon"], short, x_in, min(n_boot, N_BOOT))
    elif D.get("horizon"):
        res["horizon"] = {"verdict": "uninformative", "why": "no share table of the long horizon was supplied",
                          "sentence": SENTENCES[("HZ", "uninformative")].format(why="no share table of the long horizon was supplied")}
    return res


def horizon_hypothesis(o, s_main, s_long, H, short_mask, x_in_scope: dict, n_boot: int = N_BOOT) -> dict:
    """The secondary horizon hypothesis of set D (no deciding bar; its verdict enters no set verdict):
        "the median x of the short-horizon orbits is closer to the in-scope median x at the long
         horizon than at the main horizon".
    x = log10(rho_50 / P). m_in = median x of the in-scope orbits at the main horizon (they are
    measured at the main horizon only). Scored short-horizon orbits: both radii inside the ladder
    and a finite positive P; the same neighbours at both horizons.
        d_main = |median x_short(main) - m_in|,   d_long = |median x_short(long) - m_in|
    Verdict "closer" when d_long < d_main, "not closer" otherwise (a tie is "not closer"),
    "uninformative" below H["min_pairs"] scored orbits or without an in-scope median. Reported
    beside it: a bootstrap interval of d_main - d_long (short-horizon and in-scope orbits
    resampled separately), the numbers of orbits whose radius is smaller, equal or larger at the
    long horizon, and the same table for C1 and for comparator C2."""
    _, sl = normalise_tables(o, s_long)
    ids_long, ids_main = set(sl["orbit"]), set(s_main["orbit"])
    sel = [i for i in np.flatnonzero(short_mask) if o["orbit"][i] in ids_long and o["orbit"][i] in ids_main]
    out = {"main_periods": H["main"], "long_periods": H["long"], "n_short_horizon_orbits_with_both_runs": len(sel),
           "wording": "the median x of the short-horizon orbits is closer to the in-scope median x at the long horizon than at the main horizon"}
    if len(sel) == 0:
        out.update(verdict="uninformative", why="no short-horizon orbit has both runs")
        out["sentence"] = SENTENCES[("HZ", "uninformative")].format(why=out["why"])
        return out
    ids = [o["orbit"][i] for i in sel]
    r1, S1, _ = share_matrix(ids, s_main[s_main["orbit"].isin(ids)])
    r2, S2, _ = share_matrix(ids, sl[sl["orbit"].isin(ids)])
    E1, E2 = Engine(r1, S1), Engine(r2, S2)
    out["radius_main_below_inside_above"] = [int((E1.code == k).sum()) for k in (-1, 0, 1)]
    out["radius_long_below_inside_above"] = [int((E2.code == k).sum()) for k in (-1, 0, 1)]
    delta_all = np.log10(E2.rho50 / E1.rho50)
    out["orbits_smaller_equal_larger_coded_values"] = [int((delta_all < 0).sum()), int((delta_all == 0).sum()), int((delta_all > 0).sum())]
    stats = {}
    for ci, cand in enumerate([PRIMARY, COMPARATOR, UNCAPPED]):
        p = pd.to_numeric(o[cand], errors="coerce").to_numpy(float)[sel]
        ok = (E1.code == 0) & (E2.code == 0) & np.isfinite(p) & (p > 0)
        xin = np.asarray(x_in_scope.get(cand, []), float)
        m = int(ok.sum())
        if m == 0 or len(xin) == 0:
            stats[cand] = {"n_scored": m, "n_in_scope": int(len(xin))}
            continue
        d = delta_all[ok]
        x1, x2 = np.log10(E1.rho50[ok] / p[ok]), np.log10(E2.rho50[ok] / p[ok])
        m_in = float(np.median(xin))
        d_main, d_long = abs(float(np.median(x1)) - m_in), abs(float(np.median(x2)) - m_in)
        e = {"n_scored": m, "n_in_scope": int(len(xin)), "median_x_in_scope_main": m_in,
             "median_x_short_main": float(np.median(x1)), "median_x_short_long": float(np.median(x2)),
             "distance_main": d_main, "distance_long": d_long, "distance_main_minus_long": d_main - d_long,
             "share_of_the_distance_closed": ((d_main - d_long) / d_main) if d_main > 0 else None,
             "orbits_smaller_equal_larger": [int((d < 0).sum()), int((d == 0).sum()), int((d > 0).sum())],
             "median_delta": float(np.median(d)), "mean_delta": float(d.mean()),
             "p_smaller_sign_test_reported_only": binom_tail(int((d < 0).sum()), m)}
        if m >= 3 and len(xin) >= 3:
            rng = np.random.default_rng([SEED, 4, ci])
            bi = rng.integers(0, m, size=(n_boot, m))
            bj = rng.integers(0, len(xin), size=(n_boot, len(xin)))
            mi = np.median(xin[bj], axis=1)
            diff = np.abs(np.median(x1[bi], axis=1) - mi) - np.abs(np.median(x2[bi], axis=1) - mi)
            e["distance_main_minus_long_ci"] = interval(diff)
            e["share_of_resamples_closer"] = float(np.mean(diff > 0))
            e["median_delta_ci_orbits"] = interval(np.median(d[bi], axis=1))
        stats[cand] = e
    out["by_candidate"] = stats
    e = stats[PRIMARY]
    out["n_scored"] = e["n_scored"]
    if e["n_scored"] < H["min_pairs"] or "distance_main" not in e:
        out["verdict"] = "uninformative"
        out["why"] = (f"{e['n_scored']} short-horizon orbits with both radii inside the ladder, fewer than {H['min_pairs']}" if e["n_scored"] < H["min_pairs"]
                      else "no in-scope orbit has an x at the main horizon")
        out["sentence"] = SENTENCES[("HZ", "uninformative")].format(why=out["why"])
    else:
        out["verdict"] = "closer" if e["distance_long"] < e["distance_main"] else "not closer"
        out["sentence"] = SENTENCES[("HZ", out["verdict"])].format(
            n=e["n_scored"], long=f"{H['long']:,}", main=f"{H['main']:,}", xs_main=_f(e["median_x_short_main"], 3, True), xs_long=_f(e["median_x_short_long"], 3, True),
            x_in=_f(e["median_x_in_scope_main"], 3, True), d_main=_f(e["distance_main"]), d_long=_f(e["distance_long"]),
            diff=_f(e["distance_main_minus_long"], 3, True), ci=_ci(e.get("distance_main_minus_long_ci"), 3, True),
            closed=_f(e.get("share_of_the_distance_closed"), 2, True))
    return out


# --------------------------------------------------------------------------------------------
# report
# --------------------------------------------------------------------------------------------
def to_markdown(res: dict, development: bool = False) -> str:
    L = []
    head = f"# Round 3, set {res['set']}: registered statistics"
    if development:
        head += " (DEVELOPMENT PHASE: development orbits standing in for the test set; not a test)"
    L += [head, "", f"Written by `experiments/110_round3_test/r3_analyse.py` ({res['version']}). Set: {res.get('title')}. Kind of statement: {res.get('kind')}.",
          f"Label v2. Bootstrap: {res['n_boot']} resamples, seed sequence [{res['seed']}, stream]; intervals are 95 % percentile intervals. Terms and rules: `PROTOCOL_ROUND3.md`, section 7 (reasons: `notes/13_round3_statistics.md`).",
          "x = log10(measured rho_50 / predicted radius); x below 0: the prediction is too generous. P = min(rho_geo, 1.41 / E_perp); "
          f"source of its column: {res.get('primary', {}).get('source', '-')}.", ""]
    if res.get("design_notes"):
        L += ["**This run does not use the registered design unchanged:** " + "; ".join(res["design_notes"]) + ".", ""]
    inp = res.get("inputs") or {}
    if inp.get("seal"):
        L += [f"Fixed predictions, verified before this analysis: SHA-256 of `predictions.csv` `{inp['predictions_sha256']}`; of `selection.json` `{inp['selection_sha256']}`; "
              f"of the preparation rows of the selected orbits `{inp['prep_rows_of_selected_orbits_sha256']}`; seal `{inp['seal']}` (to be compared with the value logged after stage 1). "
              f"The orbit table equals `predictions.csv` in the columns {', '.join(inp['orbit_table_against_predictions']['columns_compared'])} for all {inp['orbit_table_against_predictions']['orbits']} orbits. "
              f"SHA-256 of the freeze manifest: `{(inp.get('freeze') or {}).get('manifest_sha256')}`.", ""]
    elif inp.get("fixed_predictions"):
        L += [f"Fixed predictions: {inp['fixed_predictions']}.", ""]
    pc = res.get("primary", {}).get("check_against_min_of_rho_geo_and_cap")
    if pc:
        L += [f"Column PE against min(rho_geo, 1.41 / E_perp) computed here: {pc['orbits_compared']} orbits compared, {pc['orbits_that_differ_by_more_than_1e-9']} differ by more than 1e-9 (relative)" +
              ("." if not pc["orbits_that_differ_by_more_than_1e-9"] else ". **WARNING: the column and the rule disagree.**"), ""]
    pp = res.get("primary", {}).get("column_P_against_column_PE")
    if pp:
        L += [f"Column P of the pipeline against column PE: {pp['orbits']} orbits, {pp['orbits_that_differ']} differ" + ("." if not pp["orbits_that_differ"] else ". **WARNING: the two columns of the primary disagree; PE is used.**"), ""]
    if res.get("primary", {}).get("orbits_with_P_abstains_equal_to_1"):
        L += [f"Orbits on which the pipeline marks an abstention of P: {res['primary']['orbits_with_P_abstains_equal_to_1']} (of these with a number in the column, set aside here: {res['primary']['of_these_with_a_number_in_the_column_set_aside_here']}).", ""]
    c = res["counts"]
    L += ["## Counts", "", "| item | number |", "|---|---|"]
    for k in ["orbits_in_table", "linearly_stable", "linearly_unstable", "undecided", "in_scope", "short_horizon_only", "other_out_of_scope_linearly_stable",
              "out_of_scope_linearly_stable_not_measured", "technical_failures_in_scope", "in_scope_scored", "negative_controls_scored", "in_scope_radius_below_ladder",
              "in_scope_radius_inside_ladder", "in_scope_radius_above_ladder", "near_pairs_in_scope", "cap_binds_in_scope", f"abstentions_{PRIMARY}", f"infinite_{PRIMARY}",
              f"abstentions_{COMPARATOR}", f"abstentions_{UNCAPPED}", "in_scope_with_km_agree_equal_to_0", "in_scope_with_P_abstains_equal_to_1"]:
        if k in c:
            L.append(f"| {k.replace('_', ' ')} | {c.get(k)} |")
    if "neighbours_in_scope" in c:
        L += ["", f"Neighbours of in-scope orbits: {c['neighbours_in_scope']}; of these with a technical label (unreliable, step limit, failed; counted as not regular): {c['neighbours_in_scope_with_a_technical_label']}."]
    L += ["", f"Rungs: {', '.join(f'{r:g}' for r in res['rungs'])}.", ""]
    if "rho50_check_against_table" in res:
        k = res["rho50_check_against_table"]
        if k["largest_relative_difference"] is not None:
            L += [f"rho_50 read here from the share table against the column of the orbit table: largest relative difference {k['largest_relative_difference']:.2e}, codes that differ {k.get('codes_that_differ', '-')}" + ("." if k["consistent"] else ". **WARNING: the two disagree.**"), ""]
    inf = res["informative"]
    L += ["## Is the set informative?", "", ("Yes." if inf["set"] else "**No: " + "; ".join(inf["why_not"]) + ".**") +
          f" Share of in-scope radii outside the ladder {inf['share_radii_outside_ladder']:.3f}; share of in-scope orbits with a technical failure {inf['share_technical_failures']:.3f}.", ""]
    if "top_rung" in inf:
        t = inf["top_rung"]
        L += [f"Top rung {t['rung']:g}: {t['in_scope_orbits_with_share_above']} in-scope orbits with a share above {t['share_above']} ({t['share_of_orbits']:.3f} of them).", ""]
    if "second_measurement" in res:
        m = res["second_measurement"]
        if "orbits_scored" in m:
            L += [f"Second measurement at {m['long_periods']} periods (rungs around the fall, same neighbours): {m['in_scope_orbits_with_a_long_curve']} in-scope orbits with a long curve, {m['orbits_scored']} with both radii inside those rungs; "
                  f"median change of log10 rho_50 {_f(m['median_change_log10_rho50'], 3, True)}, largest in size {_f(m['largest_abs_change'])}. " + ("Passed." if m["passed"] else "**Not passed: " + m["why"] + ".**"), ""]
        else:
            L += [f"Second measurement: **{m['why']}.**", ""]
    if "candidates" not in res:
        L += ["## Verdict", ""] + (["**Development run.** The orbits are development orbits, not fresh ones; no verdict here is a test result.", ""] if development else []) + [res["verdict"].get("sentence", ""), ""]
        return "\n".join(L) + "\n"
    L += ["## Deciding bars", "", "| bar | role | statistic | bar value | observed | met |", "|---|---|---|---|---|---|"]
    for b in res["bars"]:
        L.append(f"| {b['id']} | {b.get('role', '-')} | {b['words']} | {b['op']} {b['value']} | {_f(b['observed'], 3, b['statistic'].startswith('diff'))} | {'-' if b['met'] is None else 'yes' if b['met'] else 'no'}" + (f" ({b['note']})" if b.get("note") else "") + " |")
    if res.get("orbit_level", {}).get("bar"):
        b = res["orbit_level"]["bar"]
        L.append(f"| {b['id']} | orbit-level | {b['words']} | {b['op']} {b['value']} | {_f(b['observed'])} | {'yes' if b['met'] else 'no'} |")
    L += ["", f"Spread of the measured radii of the in-scope orbits (16 % to 84 % range of log10 rho_50): {_f(res['bar_statistics'].get('spread_log10_rho50'), 2)} decades."]
    if development:
        L += ["", "**Development run.** The verdict lines below show what the script prints. The orbits are development orbits, not fresh ones, and no verdict here is a test result."]
    L += ["", f"**Verdict of the set: {res['verdict']['set']}.** {res['verdict']['sentence']}", ""]
    if res.get("orbit_level", {}).get("verdict"):
        L += [f"**Verdict of the orbit-level outcome: {res['orbit_level']['verdict']}.** {res['orbit_level']['sentence']}", ""]
    has_cells = any(k.endswith("ci_mass_cells") for k in res["candidates"][PRIMARY])
    L += ["## Candidates on the in-scope orbits (only P carries bars)", "",
          "| candidate | share of near pairs right [orbits]" + (" [cells]" if has_cells else "") + " | near pairs right | median x [orbits]" + (" [cells]" if has_cells else "") +
          " | half width of x | orbits in x | within a factor 2 | rank correlation (all / inside) | all-pairs balanced accuracy (in scope / with negative controls) | abstentions |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    npairs = c["near_pairs_in_scope"]
    for name, e in res["candidates"].items():
        L.append(f"| {e['label']} | {_f(e['near_accuracy'])} {_ci(e.get('near_accuracy_ci_orbits'))}" + (f" {_ci(e.get('near_accuracy_ci_mass_cells'))}" if has_cells else "") +
                 f" | {e.get('near_right', '-')} of {npairs}" +
                 f" | {_f(e['median_x'], 3, True)} {_ci(e.get('median_x_ci_orbits'), 3, True)}" + (f" {_ci(e.get('median_x_ci_mass_cells'), 3, True)}" if has_cells else "") +
                 f" | {_f(e['half_width_x'])} | {e['n_x']} | {e.get('n_within_factor_2', '-')} | {_f(e.get('spearman_all'), 2)} / {_f(e.get('spearman_inside'), 2)} | "
                 f"{_f(e['all_pairs']['balanced_accuracy'])} / {_f(e['all_pairs_with_negative_controls']['balanced_accuracy'])} | {e['n_abstain']} |")
    if "cut" in res["candidates"][SINGLE]:
        c3i = res.get("c3") or {}
        L += ["", f"Radius of C0 (the cut with the most near pairs right): {res['candidates'][SINGLE]['cut']:.3g}." +
              (f" Radius of C3: {c3i['used']:.4g}" + (" (column C3 of the orbit table" + ("; equal to the number registered in the script)." if c3i.get("column_equals_registered") else
                                                     f"; **WARNING: the number registered in the script is {c3i.get('registered_here')}**).") if "values_in_the_column" in c3i and c3i.get("distinct_values_in_the_column") == 1 else
                                                   (" (**WARNING: the column C3 holds more than one value; the registered number is used**)." if c3i.get("distinct_values_in_the_column", 0) > 1 else " (registered in the script).")) if c3i.get("used") is not None else " C3: none registered in this design.")]
    L += ["", "Median x with a radius outside the ladder entered at its coded value (reported only): " +
          "; ".join(f"{e['label']} {_f(e.get('median_x_with_coded_radii'), 3, True)}" for e in res["candidates"].values() if "median_x_with_coded_radii" in e) + "."]
    if res.get("candidates_not_supplied"):
        L += ["", "Not supplied in the orbit table: " + ", ".join(res["candidates_not_supplied"]) + "."]
    L += ["", "## Paired differences in the share of near pairs right (P minus the other; C0 refitted inside every resample)", "",
          "| comparison | difference | 95 % interval, orbits resampled | 95 % interval, cells of neighbouring parameters resampled | share of orbit resamples above 0 |", "|---|---|---|---|---|"]
    for k, e in res["paired"].items():
        if k.startswith("P_minus_"):
            L.append(f"| P minus {LABELS.get(k[8:], k[8:])} | {_f(e['difference'], 3, True)} | {_ci(e.get('ci_orbits'), 3, True)} | {_ci(e.get('ci_mass_cells'), 3, True)} | {_f(e.get('share_of_resamples_above_0_orbits'))} |")
    e = res["paired"]["level_P_minus_C1"]
    L += ["", f"abs(median x) of P minus that of C1: {_f(e['abs_median_x'], 3, True)} {_ci(e.get('abs_median_x_ci_orbits'), 3, True)}; half width of P minus that of C1: {_f(e['half_width_x'], 3, True)} {_ci(e.get('half_width_x_ci_orbits'), 3, True)}.", ""]
    if "interval_width_mass_cells_over_orbits" in res:
        w = res["interval_width_mass_cells_over_orbits"]
        L += [f"Cells: {res['mass_cells']['cells']} cells in ({', '.join(res['mass_cells']['coordinates'])}), {res['mass_cells']['orbits_per_cell_min_max'][0]} to {res['mass_cells']['orbits_per_cell_min_max'][1]} orbits each. "
              "Width of the interval with cells resampled over the width with orbits resampled: " + "; ".join(f"{k}: {_f(v, 2)}" for k, v in w.items()) + ".", ""]
    sh = res["shuffled_predictions"]
    L += [f"Predictions of P shuffled among the in-scope orbits ({res['n_perm']} shuffles): mean share of near pairs right {_f(sh['near_accuracy_mean'])}, 95 % point {_f(sh['near_accuracy_p95'])}; "
          f"share of shuffles at least as good as P: {sh['share_of_shuffles_at_least_as_good']:.4f}.", ""]
    alt = res["other_candidates_against_the_same_bars"]
    if alt:
        L += ["## The other candidates against the bars of the primary (reported; no verdict attaches)", "", "| candidate | " + " | ".join(next(iter(alt.values())).keys()) + " |",
              "|---|" + "---|" * len(next(iter(alt.values())))]
        for cnd, e in alt.items():
            L.append(f"| {LABELS.get(cnd, cnd)} | " + " | ".join(f"{_f(v['observed'], 3)} ({'would meet' if v['would_meet'] else 'would not meet'})" for v in e.values()) + " |")
        L.append("")
    for col, blk in (res.get("strata") or {}).items():
        L += [f"## Stratum: {blk.get('what') or col} (column `{col}`; defined before any neighbour run; reported, never deciding)", "",
              "| level | in-scope orbits | median x of P [95 % interval] | half width | share of near pairs right: P / C1 / comparator C2 / one radius refitted inside the stratum | expected in advance |", "|---|---|---|---|---|---|"]
        for lev, e in blk["levels"].items():
            ex = e.get("expected_in_advance")
            ext = "-" if not ex else "; ".join(f"{k.replace('_', ' ')} {v:+.2f}" if k.startswith("median") else f"{k.replace('_', ' ')} {v}" for k, v in ex.items())
            if "candidates" in e:
                cd = e["candidates"]
                L.append(f"| {lev} | {e['n']} | {_f(cd[PRIMARY]['median_x'], 3, True)} {_ci(e.get('median_x_P_ci_orbits'), 3, True)} | {_f(cd[PRIMARY]['half_width_x'])} | "
                         f"{_f(cd[PRIMARY]['near_accuracy'])} / {_f(cd[COMPARATOR]['near_accuracy'])} / {_f(cd[UNCAPPED]['near_accuracy'])} / {_f(cd[SINGLE]['near_accuracy'])} | {ext} |")
            else:
                L.append(f"| {lev} | {e['n']} | - | - | - | {ext} |")
        if blk.get("in_scope_orbits_without_a_label"):
            L += ["", f"In-scope orbits without a label in this column: {blk['in_scope_orbits_without_a_label']}."]
        L.append("")
    if "large_displacement" in res:
        d = res["large_displacement"]
        L += [f"Large displacements: {d['in_scope_flagged']} of the in-scope orbits are flagged ({d['share']:.3f}); the registered qualification of the verdict sentence applies above {d['qualifier_applies_above']}: {'yes' if d['qualifier_applies'] else 'no'}.", ""]
    if "level_shift_at_the_rung_nearest_the_measured_radius" in res:
        d = res["level_shift_at_the_rung_nearest_the_measured_radius"]
        L += [f"Median level shift of the draws at the rung nearest the measured radius ({d['orbits']} in-scope orbits; reported only): 16 % / 50 % / 84 % / largest = " +
              " / ".join(f"{v:.3f}" for v in d["p16_p50_p84_max"]) + f"; above 0.05: {d['orbits_above_0.05']}; above 0.1: {d['orbits_above_0.1']} ({d['share_above_0.1']:.3f}).", ""]
    if "orbit_level" in res:
        ol = res["orbit_level"]
        L += ["## Orbit-level outcome (measured yes: at least half of the neighbours regular at the rung)", "",
              f"Reference distance {ol['reference_rho']:g} (rung {ol['rung_used']:g}" + ("; chosen from the outcomes as the rung nearest the median measured radius, so this reading is descriptive" if ol.get("reference_chosen_from_the_outcomes") else "") +
              f"): in-scope orbits measured yes / no: {ol['in_scope_measured_yes']} / {ol['in_scope_measured_no']}; "
              f"negative controls measured yes / no: {ol['negative_controls_measured_yes']} / {ol['negative_controls_measured_no']}. "
              f"'Regular exactly when linearly stable': balanced accuracy {_f(ol['linear_stability_alone']['balanced_accuracy'])}.", "",
              "| candidate | distance | sensitivity | specificity | balanced accuracy [orbits resampled] | in scope only: orbits right | share right |", "|---|---|---|---|---|---|---|"]
        for name, e in res["candidates"].items():
            for rho, v in e["orbit_level"].items():
                io = v.get("in_scope_only", {})
                L.append(f"| {e['label']} | {rho} | {_f(v['sensitivity'])} | {_f(v['specificity'])} | {_f(v['balanced_accuracy'])} {_ci(v.get('balanced_accuracy_ci_orbits'))} | "
                         f"{str(io.get('right')) + ' of ' + str(io.get('orbits')) if io.get('orbits') else '-'} | {_f(io.get('share_right'))} |")
        L.append("")
    if res.get("orbit_level_not_made"):
        L += ["## Orbit-level outcome", "", f"Not made: {res['orbit_level_not_made']}." + (f" **Verdict of the orbit-level outcome: uninformative.** {res['orbit_level_not_made_verdict']['sentence']}" if res.get("orbit_level_not_made_verdict") else ""), ""]
    if "orbit_weighted_near_pairs" in res:
        w_ = res["orbit_weighted_near_pairs"]
        L += ["## Every orbit weighted alike (reported; no bar)", "",
              "The pooled share of near pairs right weights an orbit by its number of near pairs "
              f"({w_['near_pairs_per_orbit_min_max'][0]} to {w_['near_pairs_per_orbit_min_max'][1]} per in-scope orbit here). With every orbit weighted alike: " +
              "; ".join(f"{LABELS.get(k, k)} {_f(v)}" for k, v in w_["share"].items()) +
              f". P minus C0: {_f(w_['P_minus_C0'], 3, True)} (pooled: {_f(w_['pooled_P_minus_C0'], 3, True)}).", ""]
    if res.get("x_law"):
        x_ = res["x_law"]
        f_ = x_["log10_rho50_equals_a_plus_b_log10_X"]
        L += ["## Rules that know the period ratio X and the outcomes of the set (reported; no bar)", "",
              f"Power law log10 rho_50 = {f_['a']:+.3f} {f_['b']:+.3f} x log10 X, least squares on {f_['orbits_fitted']} in-scope orbits with a radius inside the ladder: "
              f"share of near pairs right {_f(x_['near_accuracy_power_law_in_X'])}. One radius refitted in each band of X ({len(x_['bands'])} groups): {_f(x_['near_accuracy_one_radius_per_band'])}. "
              f"P: {_f(x_['near_accuracy_P'])}. C0: {_f(x_['near_accuracy_C0'])}. Both rules are fitted on the outcomes they are scored on.", ""]
    if "nearest_development_orbit" in res:
        n_ = res["nearest_development_orbit"]
        L += ["## The nearest measured development orbit as a prediction (comparator NN; reported; no bar)", "",
              f"NN uses the two masses of the orbit and the radii measured in development, and nothing else. Share of near pairs right: NN {_f(n_['near_accuracy_NN'])}, P {_f(n_['near_accuracy_P'])}. "
              f"Half width of x: NN {_f(n_['half_width_x_NN'])}, P {_f(n_['half_width_x_P'])}; median x of NN {_f(n_['median_x_NN'], 3, True)}. "
              f"In-scope orbits more than 10 grid steps from every development orbit of the reference table of this comparator (not every measured development orbit is in it): {n_['in_scope_orbits_more_than_10_grid_steps_away']}; median x of P on them {_f(n_['median_x_P_on_them'], 3, True)} ({n_['n_x_on_them']} orbits with an x)." +
              (f" Grid steps to the nearest measured orbit, 16 % / 50 % / 84 %: {' / '.join(f'{v:g}' for v in n_['grid_steps_p16_p50_p84'])}." if n_.get("grid_steps_p16_p50_p84") else ""), ""]
    if res.get("without_stratum"):
        w_ = res["without_stratum"]
        L += [f"## Without the orbits of the band {w_['level']} (reported; no bar)", "",
              f"In-scope orbits of the band: {w_['in_scope_orbits_of_the_level']}. Bars with those orbits left out: " +
              ("; ".join(f"{k} observed {_f(v['observed'])} ({'would be met' if v['would_meet'] else 'would not be met'})" for k, v in w_["bars_without_them"].items()) or "not computed (fewer than 3 orbits left)") + ".", ""]
    if res.get("reported_apart_flags"):
        L += ["## Orbits listed apart (they stay in every deciding statistic)", "",
              "| flag | orbits in the table | in scope and scored | negative controls | bars with those orbits left out (reported; no bar) |", "|---|---|---|---|---|"]
        for col, e in res["reported_apart_flags"].items():
            if col == "K_threshold_margin":
                continue
            if not e.get("column_in_the_table"):
                L.append(f"| {e['what']} | column `{col}` not in the table | - | - | - |")
                continue
            bw = e.get("bars_without_them") or {}
            L.append(f"| {e['what']} | {e['orbits_in_the_table']} | {e['in_scope_scored']} | {e['negative_controls_scored']} | " +
                     ("; ".join(f"{k} {_f(v['observed'])} ({'met' if v['would_meet'] else 'not met'})" for k, v in bw.items()) or "-") + " |")
        listed = {col: e["orbit_ids"] for col, e in res["reported_apart_flags"].items() if e.get("orbit_ids")}
        for col, v in listed.items():
            L += ["", f"Orbits with the flag `{col}`: " + ", ".join(f"`{i}`" for i in v) + "."]
        km = res["reported_apart_flags"].get("K_threshold_margin")
        if km and km.get("smallest") is not None:
            L += ["", f"Number of circuits K: the smallest state mismatch at a rejected K over the {km['orbits']} in-scope orbits is {km['smallest']:.3g} (threshold 1e-4)."]
        L.append("")
    sc_ = (res.get("selection_counts") or {})
    if sc_.get("for_the_sentences"):
        f_ = sc_["for_the_sentences"]
        L += ["## Counts of stage 1", "",
              f"Candidates: {sc_.get('n_candidates')}; walked: {sc_.get('n_walked')}; by group: {sc_.get('walked_by_group')}. Linearly stable candidates examined: {f_.get('linearly_stable_candidates_examined')}; "
              f"of them out of scope: {f_.get('of_them_out_of_scope')} (measured: {f_.get('of_them_out_of_scope_and_measured')}). "
              f"Predictions that failed on a candidate not found linearly unstable (counted with the in-scope orbits without a finite radius of P): {f_.get('predictions_failed_on_a_candidate_not_found_linearly_unstable')}." +
              (f" Candidates named in a file under data/ at the registered draw positions {sc_['candidates_named_in_files_under_data']['draw_positions_registered']}: walked {sc_['candidates_named_in_files_under_data']['of_them_walked']}, selected {sc_['candidates_named_in_files_under_data']['of_them_selected']}."
               if sc_.get("candidates_named_in_files_under_data") else ""), ""]
    L += ["## Reported apart (no bar)", ""]
    for g, e in res["reported_apart"].items():
        if g == "negative_controls":
            L += [f"Negative controls (linearly unstable orbits, predicted 'not regular' at every rung): {e['n']} orbits, {e['pairs']} (orbit, rung) pairs, {e['pairs_at_least_half_regular']} pairs with at least half of the neighbours regular; "
                  f"{e['orbits_with_a_rung_at_least_half_regular']} orbits have such a rung. "
                  "By rung: " + ", ".join(f"{k}: {v}" for k, v in e["by_rung_orbits_at_least_half_regular"].items()) + ".", ""]
        elif e["n"] == 0:
            L += [f"{g.replace('_', ' ')}: no measured orbit.", ""]
        else:
            L += [f"{g.replace('_', ' ')}: {e['n']} orbits; radius below / inside / above the ladder: {e['radius_below_inside_above']}.", "",
                  "| candidate | share of near pairs right | median x | half width | orbits in x |", "|---|---|---|---|---|"]
            for cnd, v in e["candidates"].items():
                L.append(f"| {LABELS.get(cnd, cnd)} | {_f(v['near_accuracy'])} | {_f(v.get('median_x'), 3, True)} | {_f(v.get('half_width_x'))} | {v.get('n_x', '-')} |")
            L.append("")
    if "horizon" in res:
        h = res["horizon"]
        L += ["## Horizon hypothesis (secondary; no deciding bar; its verdict enters no set verdict)", "", f"**{h['verdict']}.** {h.get('sentence', '')}", ""]
        if "by_candidate" in h:
            L += [f"Short-horizon orbits with both runs: {h['n_short_horizon_orbits_with_both_runs']}. Radius below / inside / above the ladder at {h['main_periods']} periods: {h['radius_main_below_inside_above']}; at {h['long_periods']}: {h['radius_long_below_inside_above']}.", "",
                  "| radius compared with | short-horizon orbits scored | median x, short, main / long | median x, in scope, main | distance main / long | main minus long [95 % interval] | radius smaller / equal / larger at the long horizon | median change (dex) |", "|---|---|---|---|---|---|---|---|"]
            for cnd, e in h["by_candidate"].items():
                if "distance_main" in e:
                    L.append(f"| {LABELS.get(cnd, cnd)} | {e['n_scored']} | {_f(e['median_x_short_main'], 3, True)} / {_f(e['median_x_short_long'], 3, True)} | {_f(e['median_x_in_scope_main'], 3, True)} | "
                             f"{_f(e['distance_main'])} / {_f(e['distance_long'])} | {_f(e['distance_main_minus_long'], 3, True)} {_ci(e.get('distance_main_minus_long_ci'), 3, True)} | "
                             f"{' / '.join(str(v) for v in e['orbits_smaller_equal_larger'])} | {_f(e['median_delta'], 3, True)} {_ci(e.get('median_delta_ci_orbits'), 3, True)} |")
            L += ["", "Only the row of P carries the verdict of the hypothesis.", ""]
    return "\n".join(L) + "\n"


def _jsonable(o):
    if isinstance(o, np.floating):
        return None if (np.isnan(o) or np.isinf(o)) else float(o)
    if isinstance(o, np.integer):
        return int(o)
    if isinstance(o, np.bool_):
        return bool(o)
    if isinstance(o, np.ndarray):
        return o.tolist()
    raise TypeError(type(o))


def _clean(o):
    if isinstance(o, dict):
        return {str(k): _clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_clean(v) for v in o]
    if isinstance(o, float) and (math.isnan(o) or math.isinf(o)):
        return None
    return o


DEVELOPMENT_MARK = "[DEVELOPMENT REHEARSAL on development orbits that stand in for the set; NOT a test result] "


def _mark_development(res: dict) -> dict:
    """A copy of the result in which every printed sentence says that it comes from a rehearsal:
    the registered sentences speak of fresh orbits and of the family of the set, and a rehearsal
    runs on development orbits (for set U: on orbits of another family)."""
    out = dict(res)
    out["development_rehearsal"] = True
    for key in ("verdict", "orbit_level", "orbit_level_not_made_verdict", "horizon"):
        if isinstance(out.get(key), dict) and out[key].get("sentence") and not out[key]["sentence"].startswith(DEVELOPMENT_MARK):
            out[key] = dict(out[key], sentence=DEVELOPMENT_MARK + out[key]["sentence"])
    return out


def write_report(res: dict, out_dir, development: bool = False, tag: str | None = None):
    if development:
        res = _mark_development(res)
    out = pathlib.Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    name = f"r3_analysis_{res['set']}" + (f"_{tag}" if tag else "")
    pj, pm = out / f"{name}.json", out / f"{name}.md"
    pj.write_text(json.dumps(_clean(json.loads(json.dumps(res, default=_jsonable))), indent=1) + "\n")
    pm.write_text(to_markdown(res, development))
    return pj, pm


def _read_table(path):
    p = pathlib.Path(path)
    return pd.read_parquet(p) if p.suffix == ".parquet" else pd.read_csv(p)


def sha256(path):
    return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()


def from_pipeline(table: pd.DataFrame, curves: pd.DataFrame):
    """The tables of experiments/110_round3_test/r3_tables.py (orbit_table.csv, share_curves.csv)
    in the form `analyse` takes: (orbits, shares, shares_long or None). Nothing is computed; columns
    are renamed and the share curves are split by the column `which` ("final": the horizon of the
    set; "long": the second measurement, of the short-horizon orbits in set D and of the opening
    in-scope orbits in set U). Every other column of the orbit table (candidate radii, E_perp,
    X_band, beta_band, large_displacement, X, beta) is passed on unchanged."""
    o = table.copy()
    o["orbit"] = o["orbit_id"].astype(str)
    v = o["verdict"].astype(str)
    o["verdict"] = np.where(v == "stable", "linearly stable", np.where(v == "unstable", "linearly unstable", "undecided"))
    o["linearly_stable"] = (v == "stable").to_numpy()
    o["in_scope"] = (pd.to_numeric(o["in_scope"], errors="coerce").fillna(0) == 1).to_numpy()
    o["short_horizon_only"] = (pd.to_numeric(o.get("out_of_scope_only_turns", 0), errors="coerce").fillna(0) == 1) if "out_of_scope_only_turns" in o.columns else False
    if "rho50_v2_final" in o.columns:
        o["rho50"], o["rho50_code"] = o["rho50_v2_final"], o["rho50_code_v2_final"]
    o = o.drop(columns=[c for c in ("orbit_id", "id") if c in o.columns])
    c = curves.copy() if len(curves) else pd.DataFrame(columns=["orbit_id", "which", "rho", "n", "n_regular_v2"])
    c["orbit"] = c["orbit_id"].astype(str)

    def part(which):
        g = c[c["which"] == which]
        d = pd.DataFrame({"orbit": g["orbit"].to_numpy(), "rho": g["rho"].to_numpy(float), "n": g["n"].to_numpy(int),
                          "n_regular": g["n_regular_v2"].to_numpy(int)})
        if "level_shift_median" in g.columns:
            d["level_shift_median"] = g["level_shift_median"].to_numpy(float)
        return d
    long = part("long")
    final = part("final")
    tech = [k for k in ("n_unreliable", "n_steplimit", "n_fail") if k in c.columns]
    if tech:                                   # reported only: neighbours whose run gave no usable indicator
        final["n_technical"] = c.loc[c["which"] == "final", tech].sum(axis=1).to_numpy(int)
    return o, final, (long if len(long) else None)


def design_of_config_set(set_name: str, sc: dict, given: str | None = None):
    """The registered design that a set of a pipeline config is analysed with: the set's own name
    when it is a registered set; else the key "analyse_as" of the set; else the name after
    "dev_" (dev_L, dev_H, dev_U); else the design of the development set that a rehearsal set names."""
    if given:
        return given
    if set_name in REGISTERED:
        return set_name
    for key in ("analyse_as", "design", "stands_in_for"):
        if sc.get(key) in REGISTERED:
            return sc[key]
    if set_name.startswith("dev_") and set_name[4:] in REGISTERED:          # rehearsal sets dev_L, dev_H, dev_U of the pipeline
        return set_name[4:]
    for key in ("development_set", "development_family", "family"):
        if sc.get(key) in REHEARSAL_DESIGN:
            return REHEARSAL_DESIGN[sc[key]]
    return None


def design_for_run(design_name: str, sc: dict, phase: str | None):
    """The design a set of a pipeline config is analysed with, and a note on what differs from the
    registered one.
    - The two horizons of a second measurement are those the config ran (sc["horizon"]["n_periods"],
      sc["second_measurement"]["n_periods"]). In the test phase they must equal the registered ones.
    - A development rehearsal on a handful of stored orbits may carry the key
      "rehearsal_design_overrides" (for example a lower minimum number of orbits). The key is
      refused in the test phase."""
    D = dict(REGISTERED[design_name])
    notes = []
    test = phase == "test"
    ov = sc.get("rehearsal_design_overrides")
    if ov:
        if test:
            raise SystemExit("REFUSED: the key 'rehearsal_design_overrides' is not allowed in the test phase")
        D.update(ov)
        notes.append("rehearsal overrides of the registered design: " + json.dumps(ov, sort_keys=True))
    main_n = (sc.get("horizon") or {}).get("n_periods")
    long_n = (sc.get("second_measurement") or {}).get("n_periods")
    for key in ("horizon", "second_measurement"):
        if D.get(key):
            h = dict(D[key])
            for name, val in (("main", main_n), ("long", long_n)):
                if val is not None and int(val) != int(h[name]):
                    if test:
                        raise SystemExit(f"REFUSED: the config runs {val} periods where the registered design of set {design_name} has {h[name]} ({key}, {name})")
                    notes.append(f"{key}: {name} horizon {val} periods in this rehearsal (registered: {h[name]})")
                    h[name] = int(val)
            D[key] = h
    return D, notes


def _fixed_predictions(run, seal=None):
    """The checksums of the fixed predictions of a run folder, verified now (r3_lib is imported
    here only: the statistics themselves need numpy and pandas alone)."""
    here = str(pathlib.Path(__file__).resolve().parent)
    if here not in sys.path:
        sys.path.insert(0, here)
    import r3_lib as RL
    return RL.check_predictions_fixed(run, seal)


def _compare_with_predictions(run, table: pd.DataFrame) -> dict:
    """The orbit table against predictions.csv, whose checksum was recorded before any neighbour
    run: the same orbits in the same order, and the same group, scope flag and primary radius
    (review finding leakage-1). Stops when they differ."""
    pred = pd.read_csv(run / "predictions.csv")
    if list(pred["orbit_id"].astype(str)) != list(table["orbit_id"].astype(str)):
        raise SystemExit("REFUSED: orbit_table.csv and predictions.csv do not list the same orbits in the same order")
    cols = [c for c in ("group", "in_scope", "out_of_scope_only_turns", "verdict", "P", "PE", "rho_geo", "rho_S2", "C3", "NN") if c in pred.columns]
    bad = []
    for c in cols:
        if c not in table.columns:
            bad.append(c)
            continue
        a_, b_ = pred[c], table[c]
        if pd.api.types.is_numeric_dtype(a_) and pd.api.types.is_numeric_dtype(b_):
            x, y = a_.to_numpy(float), b_.to_numpy(float)
            same = (np.isnan(x) & np.isnan(y)) | (x == y) | (np.abs(x - y) <= 1e-12 * np.maximum(np.abs(x), np.abs(y)))
        else:
            same = (a_.astype(str).to_numpy() == b_.astype(str).to_numpy())
        if not bool(np.all(same)):
            bad.append(c)
    if bad:
        raise SystemExit(f"REFUSED: the columns {bad} of orbit_table.csv differ from predictions.csv, which was fixed before the neighbour runs")
    return {"orbits": int(len(pred)), "columns_compared": cols, "equal": True}


def main(argv=None):
    ap = argparse.ArgumentParser(description="Round 3: registered statistics of one test set.")
    ap.add_argument("--set", help="set name: of the config with --config, else one of " + ", ".join(sorted(REGISTERED)))
    ap.add_argument("--config", help="config of experiments/110_round3_test/r3_run.py; the tables orbit_table.csv and share_curves.csv "
                                     "are read from <out_root>/<set> and the report is written to <out_root>/<set>/analysis")
    ap.add_argument("--design", choices=sorted(REGISTERED), help="registered design to apply when the set of the config has another name (refused in the test phase)")
    ap.add_argument("--orbits", help="orbit table (.parquet or .csv); used when --config is not given")
    ap.add_argument("--shares", help="share table in long form (.parquet or .csv)")
    ap.add_argument("--shares-long", help="set D or U: share table of the second measurement at the long horizon")
    ap.add_argument("--out", help="output folder (required without --config; refused in the test phase)")
    ap.add_argument("--horizon", type=int, default=2000, help="periods of the main horizon (text of the report only; without --config)")
    ap.add_argument("--boot", type=int, default=N_BOOT, help="bootstrap resamples (refused in the test phase when not the registered number)")
    ap.add_argument("--seal", help="the seal of the set as logged after stage 1 (needed in the test phase)")
    ap.add_argument("--development", action="store_true", help="mark the report as development-phase")
    ap.add_argument("--conclude", action="store_true", help="with --config: read the reports of the six sets and write the overall conclusion")
    a = ap.parse_args(argv)
    root = pathlib.Path(__file__).resolve().parents[2]
    inputs = {}
    development = a.development
    if a.config:
        cfg_path = pathlib.Path(a.config)
        cfg_path = cfg_path if cfg_path.is_absolute() else (pathlib.Path.cwd() / cfg_path)
        cfg = json.loads(cfg_path.read_text())
        if cfg.get("phase") == "test":
            # review finding statistics-11: a test run is analysed with the registered design, the
            # registered number of resamples and the folders of the config, and with nothing else
            open_options = [n for n, v in (("--design", a.design), ("--out", a.out), ("--orbits", a.orbits), ("--shares", a.shares),
                                           ("--shares-long", a.shares_long), ("--development", a.development)) if v]
            if a.boot != N_BOOT:
                open_options.append("--boot")
            if a.horizon != 2000:
                open_options.append("--horizon")
            if open_options:
                raise SystemExit(f"REFUSED: the options {open_options} are not allowed with a config of phase 'test'. Nothing was analysed.")
            # findings testpath-TP-3 and repairs-R7 of the last check before the freeze: called
            # directly, for one set or with --conclude, the script asks itself whether the round-3
            # manifest holds, before anything is read or written (r3_run.py asks before it calls)
            here = str(pathlib.Path(__file__).resolve().parent)
            if here not in sys.path:
                sys.path.insert(0, here)
            import r3_lib as RL
            freeze_now = RL.check_freeze(cfg)
    if a.conclude:
        if not a.config:
            ap.error("--conclude needs --config")
        development = development or cfg.get("phase") != "test"
        verdicts, sentences, manifests, seals = {}, {}, {}, {}
        for name in ["A", "D", "C2", "L", "H", "U"]:
            f = (root / cfg["out_root"] / name / "analysis" / f"r3_analysis_{name}.json").resolve()
            if not f.exists():
                continue
            r = json.loads(f.read_text())
            verdicts[name] = r["verdict"]["set"]
            sentences[name] = r["verdict"].get("sentence", "")
            manifests[name] = ((r.get("inputs") or {}).get("freeze") or {}).get("manifest_sha256")
            seals[name] = (r.get("inputs") or {}).get("seal")
            if name == "A":
                ol = r.get("orbit_level") or r.get("orbit_level_not_made_verdict") or {}
                verdicts["A-orbit"] = ol.get("verdict", "uninformative" if r["verdict"]["set"] == "uninformative" else None)
                sentences["A-orbit"] = ol.get("sentence", "")
            if name == "D" and r.get("horizon"):
                sentences["D-horizon"] = r["horizon"].get("sentence", "")
        if cfg.get("phase") == "test":
            # review finding leakage-16: one manifest for the whole test. Every report carries the
            # SHA-256 of the manifest under which its set was run; they must be the same, and the
            # value is printed so that the report can compare it with the one in LOGBOOK.md.
            distinct = sorted({str(v) for v in manifests.values()})
            if len(manifests) and (len(distinct) != 1 or distinct[0] in ("None", "")):
                raise SystemExit(f"REFUSED: the reports of the sets do not carry one and the same manifest checksum: {manifests}")
            if len(manifests) and distinct[0] != freeze_now.get("manifest_sha256"):
                raise SystemExit("REFUSED: the reports of the sets carry the checksum of another manifest than the one in the "
                                 f"campaign folder now ({freeze_now.get('manifest_sha256')}): {manifests}")
        con = conclude(verdicts, a.horizon)
        if development:
            con["sentence"] = DEVELOPMENT_MARK + con["sentence"]
        con["sentences_of_the_sets"] = sentences
        con["development"] = bool(development)
        con["manifest_sha256_by_set"] = manifests
        con["seal_by_set"] = seals
        con["reports_found"] = sorted(sentences_of for sentences_of in verdicts if sentences_of != "A-orbit")
        con["version"], con["script_sha256"] = VERSION, sha256(__file__)
        out = pathlib.Path(a.out) if a.out else (root / cfg["out_root"]).resolve()
        out.mkdir(parents=True, exist_ok=True)
        (out / "r3_conclusion.json").write_text(json.dumps(con, indent=1) + "\n")
        md = ["# Round 3: the overall conclusion" + (" (DEVELOPMENT PHASE: development orbits; not a test)" if development else ""), "",
              f"Written by `experiments/110_round3_test/r3_analyse.py --conclude` ({VERSION}). The pattern is chosen by the fixed rule of `conclude()`; the sentences are those of `PROTOCOL_ROUND3.md`, sections 7.10 and 11.", "",
              f"**Pattern: {con['pattern']}.** {con['sentence']}", "", "Verdicts: " + con["listing"] + ".", "",
              "Checksum of the freeze manifest under which each set was run (to be compared with the value in `LOGBOOK.md`): " +
              ("; ".join(f"{k}: {v}" for k, v in manifests.items()) or "none") + ".",
              "Seal of the fixed predictions of each set (to be compared with the six values logged after stage 1): " +
              ("; ".join(f"{k}: {v}" for k, v in seals.items()) or "none") + ".", "",
              "## The sets, each by its own sentence", ""]
        md += [f"- **{k}.** {v}" for k, v in sentences.items() if v]
        (out / "r3_conclusion.md").write_text("\n".join(md) + "\n")
        if development:
            print("DEVELOPMENT PHASE: development orbits; nothing here is a test result.")
        print(f"pattern: {con['pattern']} ({con['listing']})")
        print(f"manifest SHA-256 by set: {manifests}")
        print(f"seal by set: {seals}")
        print(f"wrote {out / 'r3_conclusion.json'} and {out / 'r3_conclusion.md'}")
        return 0
    if not a.set:
        ap.error("--set is required")
    planned, sel_counts = None, None
    if a.config:
        sc = cfg["sets"][a.set]
        # a rehearsal set names the development set it is drawn from (or carries "analyse_as"); it
        # is analysed with the design of the test set that it stands in for
        design = design_of_config_set(a.set, sc, a.design)
        if design not in REGISTERED:
            ap.error(f"set '{a.set}' of the config has no registered design; give --design or the key 'analyse_as' in the set")
        run = (root / cfg["out_root"] / a.set).resolve()
        ft, fc = run / "orbit_table.csv", run / "share_curves.csv"
        if not (ft.exists() and fc.exists()):
            raise SystemExit(f"NOT ANALYSED: {ft.name} or {fc.name} is missing in {run}; run the stage 'tables' of r3_run.py for this set before the stage 'analyse'")
        if cfg.get("phase") == "test" and not a.seal:
            raise SystemExit("REFUSED: the analysis of a test run needs --seal with the seal of the set that was logged after stage 1")
        # the predictions that the tables were built from must be the ones fixed before the neighbour runs.
        # A test run is refused without them. A development config is checked whenever the folder holds
        # predictions.sha256 (the rehearsal of the pipeline does); stand-in tables written by experiment
        # 112 hold no predictions file, and the report then says so.
        is_test = cfg.get("phase") == "test"
        table = pd.read_csv(ft)
        meta = json.loads((run / "tables_meta.json").read_text()) if (run / "tables_meta.json").exists() else {}
        used = json.loads((run / "config_used.json").read_text()) if (run / "config_used.json").exists() else {}
        inputs = {"config": str(cfg_path), "config_sha256": sha256(cfg_path), "phase": cfg.get("phase"), "run_folder": str(run),
                  "orbit_table_sha256": sha256(ft), "share_curves_sha256": sha256(fc), "freeze": used.get("freeze")}
        if is_test or (run / "predictions.sha256").exists():
            fixed = _fixed_predictions(run, a.seal)
            fm = meta.get("fixed_predictions") or {}
            if fm.get("seal") != fixed["seal"]:
                raise SystemExit("REFUSED: tables_meta.json does not carry the seal of the fixed predictions; build the tables again (stage 'tables')")
            if (meta.get("sha256") or {}).get("orbit_table.csv") != sha256(ft) or (meta.get("sha256") or {}).get("share_curves.csv") != sha256(fc):
                raise SystemExit("REFUSED: orbit_table.csv or share_curves.csv does not have the checksum that tables_meta.json records")
            inputs.update({"predictions_sha256": fixed["predictions.csv"], "selection_sha256": fixed["selection.json"],
                           "prep_rows_of_selected_orbits_sha256": fixed["prep_rows_of_selected_orbits"], "seal": fixed["seal"],
                           "seal_given_on_the_command_line": bool(a.seal),
                           "orbit_table_against_predictions": _compare_with_predictions(run, table)})
        else:
            inputs["fixed_predictions"] = "none in this folder: tables of a development stand-in, not of a pipeline run"
        orbits, shares, shares_long = from_pipeline(table, pd.read_csv(fc))
        development = development or not is_test
        out = pathlib.Path(a.out) if a.out else run / "analysis"
        horizon = int((sc.get("horizon") or {}).get("n_periods", a.horizon))
        run_design, design_notes = design_for_run(design, sc, cfg.get("phase"))
        planned = int(sc["n_neighbours"]) if sc.get("n_neighbours") is not None else None
        if cfg.get("phase") == "test" and planned != NEIGHBOURS_PER_RUNG:
            raise SystemExit(f"REFUSED: the config plans {planned} neighbours per rung; the registered number is {NEIGHBOURS_PER_RUNG}")
        sel_counts = meta.get("selection_counts")
    else:
        if not (a.orbits and a.shares and a.out):
            ap.error("give --config, or --orbits, --shares and --out")
        design = a.design or a.set
        if design not in REGISTERED:
            ap.error("--set must be one of " + ", ".join(sorted(REGISTERED)))
        orbits, shares = _read_table(a.orbits), _read_table(a.shares)
        shares_long = _read_table(a.shares_long) if a.shares_long else None
        inputs = {"orbits": a.orbits, "orbits_sha256": sha256(a.orbits), "shares": a.shares, "shares_sha256": sha256(a.shares)}
        if a.shares_long:
            inputs.update(shares_long=a.shares_long, shares_long_sha256=sha256(a.shares_long))
        out, horizon = pathlib.Path(a.out), a.horizon
        run_design, design_notes = None, []
    res = analyse(orbits, shares, design, shares_long, n_boot=a.boot, design=run_design, horizon_periods=horizon,
                  planned_neighbours=planned, selection_counts=sel_counts)
    res["set_name_in_run"] = a.set
    res["design_notes"] = design_notes
    res["inputs"] = inputs
    res["script_sha256"] = sha256(__file__)
    pj, pm = write_report(res, out, development)
    if development:
        print("DEVELOPMENT PHASE: development orbits; nothing here is a test result.")
    line = f"set {a.set} (design {design}): verdict of the set: {res['verdict']['set']}"
    if res.get("orbit_level", {}).get("verdict") or res.get("orbit_level_not_made_verdict"):
        line += f"; orbit-level outcome: {(res.get('orbit_level') or res['orbit_level_not_made_verdict'])['verdict']}"
    if res.get("horizon", {}).get("verdict"):
        line += f"; horizon hypothesis: {res['horizon']['verdict']}"
    print(line)
    if inputs.get("seal"):
        print(f"fixed predictions of set {a.set}: predictions.csv SHA-256 {inputs['predictions_sha256']}; seal {inputs['seal']}; "
              f"manifest SHA-256 {((inputs.get('freeze') or {}).get('manifest_sha256'))}")
    print(f"wrote {pj} and {pm}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

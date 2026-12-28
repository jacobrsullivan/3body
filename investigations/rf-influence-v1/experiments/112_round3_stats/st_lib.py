"""Experiment 112 (statistics of round 3): guards, paths, and the DEVELOPMENT stand-in tables.

DEVELOPMENT PHASE, EXPLORATORY. Nothing here touches a test orbit. The module builds, for the
development sets that stand in for the test sets, the two tables that the frozen analysis script
`experiments/110_round3_test/r3_analyse.py` takes:

  orbits  one row per orbit: orbit, set, verdict, linearly_stable, the scope flags, in_scope,
          short_horizon_only, m1, m2, stratum, one radius per candidate, rho50, rho50_code
  shares  one row per (orbit, rung): orbit, rho, n, n_regular (label v2 at the final horizon)

Stand-ins (all measured before; outcomes known):
  A   the 417 sampled orbits of the opened family: 141 linearly stable (master table of
      experiment 104, predictions of experiment 106) and 276 linearly unstable (share curves of
      results/100_label_repair/label_v2_outcomes.csv, three decimals, turned back into counts)
  D   the 48 orbits of R3 with the merged ladder of experiment 104
  C2  the 48 orbits of R4;   C2p  the 32 linearly stable orbits of pilot2
  R2b the 38 orbits of R2b with at least 20 turns (for the check against experiment 118 only)
  L   the Lagrange development set: 55 linearly stable orbits (experiments 111, 113; radii and
      share curves as experiment 118 wrote them) and 9 linearly unstable ones (experiment 113)
  H   the hier114 development set of experiment 116: 53 linearly stable, 7 linearly unstable
  U   the hier114 development set again, with the bands of X of set U: the code path of the
      family not seen is rehearsed on development orbits. NOTHING of the family hpro114 is read
      by this module: its generator is not imported and its result folder is not opened.

Second pass of 26 December 2026: every stand-in carries the primary PE = min(rho_geo,
1.41 / E_perp) and the capped readings (PN, PEN, rho_cov_c_PE) with E_perp and N3, taken from
results/118_cap_judge/orbit_radii.csv; on the 307 catalogue development orbits of that file PE
equals rho_geo bit for bit (asserted in master()). The strata of the generated sets are formed
here as the pipeline forms them before any neighbour run: band of X, band of beta, and the flag
"large displacement" (median level shift of the draws at the rung nearest PE above 0.05).

Scope flags, computed here for development orbits from the stored record (coordinator's
decision 3):
  scope_twist_ok       twist status "ok"
  scope_off_line       the orbit does not sit on a resonance line of order <= 4
                       (candidates.sits_on_a_line of experiment 106, with K and m of the record)
  scope_angle_margin   both stability angles at least 0.003 from 0, from 1/2 and from 1
  scope_turns20        N x min(omega_j, 1 - omega_j) >= 20 for both j
  in_scope             linearly stable and all four
  short_horizon_only   linearly stable, the three flags above scope_turns20 hold and scope_turns20 fails

Reads: results/104_dev_master/dev_orbits.parquet, dev_share_curves.parquet;
results/106_refine_judge/predictions.csv; results/100_label_repair/label_v2_outcomes.csv;
results/118_cap_judge/orbit_radii.csv, hier_share_curves.csv, lagrange_share_curves.csv;
results/116_hier_dev/dev_orbit_table.csv, dev_horizon.json;
results/113_lagrange_dev/dev_orbit_table.csv, dev_share_curves.csv. The candidate lists of the coming test are
searched as text for id strings only, to assert that no orbit used here is one of them.
"""
from __future__ import annotations

import os
import pathlib
import re
import sys

for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[_k] = "1"
if os.environ.get("RFI_UNSEAL_LOCKBOX"):
    raise SystemExit("REFUSED: RFI_UNSEAL_LOCKBOX is set. Experiment 112 is development work and never unseals.")
sys.dont_write_bytecode = True

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "results" / "112_round3_stats"
MASTER = ROOT / "results" / "104_dev_master"
JUDGE = ROOT / "results" / "106_refine_judge"
LABEL = ROOT / "results" / "100_label_repair"
TEST_LISTS = [ROOT / "results" / "102_round3_sets" / "A_candidates.json",
              ROOT / "results" / "102_round3_sets" / "D_candidates.json"]
for _p in (ROOT / "experiments" / "110_round3_test", ROOT / "experiments" / "106_refine_judge"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import r3_analyse as R  # noqa: E402

SEED = 20261232                      # simulations of this experiment (sequence [SEED, stream])
ANGLE_MARGIN = 0.003
MIN_TURNS = 20.0
CANDS = ["PE", "rho_geo", "rho_S2", "rho_cov_c", "rho_self", "aLb", "rho_geo_K1", "rho_first_prim", "PN", "PEN", "rho_cov_c_PE"]
CAPPED = ["PE", "PN", "PEN", "rho_cov_c_PE", "E_perp", "N3"]          # columns of results/118_cap_judge/orbit_radii.csv
STAND_IN = {"A": "opened", "D": "R3", "C2": "R4", "C2p": "pilot2", "R2b": "R2b"}
R118 = ROOT / "results" / "118_cap_judge"
R116 = ROOT / "results" / "116_hier_dev"
R113 = ROOT / "results" / "113_lagrange_dev"
X_EDGES_H = [1.0, 1.5, 2.5, 4.0, 8.0]
X_EDGES_U = [3.0, 4.0, 5.5, 7.0, 9.0]
LARGE_DISPLACEMENT = 0.05           # median level shift of the draws at the rung nearest P above this
RHO_GLOBAL = [1e-5, 3e-5, 1e-4, 3e-4, 1e-3, 3e-3, 1e-2, 3e-2, 1e-1]


def test_orbit_id_strings():
    """Every quoted string of the two candidate files that looks like a record id. Nothing else
    of the files is parsed, used or printed."""
    ids = set()
    for p in TEST_LISTS:
        ids |= set(re.findall(r'"((?:liliao_large|hristov)[:\-][A-Za-z0-9_:\-]*[0-9._]+)"', p.read_text()))
    return ids


def scope_flags(omega_1, omega_2, n_final, twist_ok, on_line):
    o1, o2, N = (np.asarray(v, float) for v in (omega_1, omega_2, n_final))
    dist = np.minimum.reduce([np.abs(o1), np.abs(o1 - 0.5), np.abs(o1 - 1.0), np.abs(o2), np.abs(o2 - 0.5), np.abs(o2 - 1.0)])
    turns = N * np.minimum(np.minimum(o1, 1 - o1), np.minimum(o2, 1 - o2))
    f = pd.DataFrame({"scope_twist_ok": np.asarray(twist_ok, bool), "scope_off_line": ~np.asarray(on_line, bool),
                      "scope_angle_margin": dist >= ANGLE_MARGIN, "scope_turns20": turns >= MIN_TURNS,
                      "angle_distance": dist, "turns_slowest": turns})
    f["in_scope"] = f["scope_twist_ok"] & f["scope_off_line"] & f["scope_angle_margin"] & f["scope_turns20"]
    f["short_horizon_only"] = f["scope_twist_ok"] & f["scope_off_line"] & f["scope_angle_margin"] & ~f["scope_turns20"]
    return f


_CACHE = {}


def master():
    """The 441 development rows with predictions and scope flags (one frame)."""
    if "master" in _CACHE:
        return _CACHE["master"]
    import candidates as C
    df = pd.read_parquet(MASTER / "dev_orbits.parquet").reset_index(drop=True)
    P = pd.read_csv(JUDGE / "predictions.csv")
    assert len(df) == 441 and (P["orbit_id"].values == df["orbit_id"].values).all() and (P["set"].values == df["set"].values).all()
    assert (df["verdict"] == "linearly stable").all() and (df["twist_status"] == "ok").all()
    hit = set(df["orbit_id"]) & test_orbit_id_strings()
    assert not hit, f"{len(hit)} development orbits are listed as test orbits"
    on_line = [C.sits_on_a_line((a, b), int(K), (int(m1), int(m2)))
               for a, b, K, m1, m2 in zip(df["omega_1"], df["omega_2"], P["K"], P["m_1"], P["m_2"])]
    fl = scope_flags(df["omega_1"], df["omega_2"], df["n_final"], df["twist_status"] == "ok", on_line)
    keep = ["set", "orbit_id", "m1", "m2", "m3", "stratum", "n_final", "omega_1", "omega_2", "margin", "T",
            "rho50_v2_final", "rho50_code_v2_final", "rho50_v2_half", "rho50_code_v2_half", "turns_slow_angle"]
    out = pd.concat([df[keep], P[[c for c in CANDS if c not in CAPPED] + ["K"]], fl], axis=1)
    out = out.rename(columns={"orbit_id": "orbit", "rho50_v2_final": "rho50", "rho50_code_v2_final": "rho50_code"})
    # the primary PE and the capped readings, as experiment 118 wrote them for the five catalogue
    # sets it scored (307 orbits); no value for the other development rows
    r = radii118()
    r = r[r["set"].isin(["opened", "R4", "pilot2", "R3", "R2b"])].rename(columns={"id": "orbit"})
    out = out.merge(r[["set", "orbit"] + CAPPED + ["rho_geo"]].rename(columns={"rho_geo": "rho_geo_118"}), on=["set", "orbit"], how="left")
    has = out["PE"].notna()
    assert int(has.sum()) == 307 and np.allclose(out.loc[has, "rho_geo_118"], out.loc[has, "rho_geo"], rtol=1e-12, atol=0)
    # on every catalogue development orbit the cap does not bind: PE is rho_geo, bit for bit
    assert (out.loc[has, "PE"] == out.loc[has, "rho_geo_118"]).all()
    out = out.drop(columns=["rho_geo_118"])
    out["verdict"] = "linearly stable"
    out["linearly_stable"] = True
    _CACHE["master"] = out
    return out


def radii118():
    """results/118_cap_judge/orbit_radii.csv: every radius of every orbit of the seven development sets."""
    if "radii118" not in _CACHE:
        _CACHE["radii118"] = pd.read_csv(R118 / "orbit_radii.csv")
    return _CACHE["radii118"].copy()


def share_table(set_name, horizon="final"):
    sh = pd.read_parquet(MASTER / "dev_share_curves.parquet")
    g = sh[sh["set"] == set_name]
    col = f"share_v2_{horizon}"
    k = g[col].to_numpy(float) * g["n"].to_numpy(float)
    assert np.abs(k - np.round(k)).max() < 1e-6, "a stored share is not a whole number of neighbours"
    return pd.DataFrame({"orbit": g["orbit_id"].to_numpy(), "rho": g["rho"].to_numpy(float), "n": g["n"].to_numpy(int),
                         "n_regular": np.round(k).astype(int)}).reset_index(drop=True)


def unstable_opened():
    """The 276 linearly unstable sampled orbits of the opened family: (orbits, shares). Their
    share curves are stored to three decimals; with 32 neighbours per rung (64 at 1e-4) that
    fixes the counts."""
    o = pd.read_csv(LABEL / "label_v2_outcomes.csv")
    o = o[(o["set"] == "open") & (o["verdict"] == "unstable")].reset_index(drop=True)
    assert len(o) == 276
    m = o["id"].str.extract(r":(\d+\.\d+)_(\d+\.\d+)$").astype(float)
    orb = pd.DataFrame({"set": "opened", "orbit": o["id"], "m1": m[0], "m2": m[1], "m3": 1.0, "stratum": o["stratum"],
                        "verdict": "linearly unstable", "linearly_stable": False, "in_scope": False, "short_horizon_only": False})
    rows = []
    for oid, s in zip(o["id"], o["share_by_rung"]):
        v = [float(t) for t in s.split()]
        assert len(v) == 9
        for j, (rho, share) in enumerate(zip(RHO_GLOBAL, v)):
            n = 64 if j == 2 else 32
            k = share * n
            assert abs(k - round(k)) < 0.04, (oid, j, share)
            rows.append((oid, rho, n, int(round(k))))
    return orb, pd.DataFrame(rows, columns=["orbit", "rho", "n", "n_regular"])


PILOT_L = ROOT / "results" / "111_lagrange_rehearsal"


def lagrange_pilot():
    """(orbits, shares) of the eight pilot orbits of experiment 111 (seven linearly stable, one
    linearly unstable; 17 rungs, 16 neighbours), or None when its files do not exist. The pilot
    orbits are seen and excluded from any test."""
    fo, fs = PILOT_L / "pilot_orbits.csv", PILOT_L / "pilot_share_curves.csv"
    if not (fo.exists() and fs.exists()):
        return None
    o, s = pd.read_csv(fo), pd.read_csv(fs)
    st = (o["verdict"] == "stable").to_numpy()
    orb = pd.DataFrame({"set": "lagrange_pilot", "orbit": o["id"], "beta": o["beta"], "q": o["q"], "e": o["e"],
                        "verdict": np.where(st, "linearly stable", "linearly unstable"), "linearly_stable": st,
                        "in_scope": o["in_scope"].astype(str).str.lower().eq("true").to_numpy() & st, "short_horizon_only": False,
                        "rho_geo": o["rho_geo"], "rho_S2": o["rho_S2"], "rho_cov_c": o["rho_cov_c"], "rho_self": o["rho_self"],
                        "rho_first_prim": o["rho_geo_no_fraction"], "rho50": o["rho50"], "rho50_code": o["code"]})
    sh = pd.DataFrame({"orbit": s["id"], "rho": s["rho"].astype(float), "n": s["n"].astype(int), "n_regular": s["regular_near"].astype(int)})
    return orb, sh


def band_of(x, edges):
    for lo, hi in zip(edges[:-1], edges[1:]):
        if lo <= x < hi or (hi == edges[-1] and x == hi):
            return f"{lo:g} to {hi:g}"
    return None


def _flag_large(orb, curves):
    """1 when the median level shift of the draws at the rung nearest PE exceeds 0.05, else 0;
    empty for an orbit without a radius. The level shift of a rung is known before any neighbour
    is integrated (it is a property of the orbit and of the sampler)."""
    out = []
    for oid, p in zip(orb["orbit"], orb["PE"]):
        g = curves[curves["id"] == oid]
        if not (np.isfinite(p) and p > 0) or g.empty:
            out.append(np.nan)
            continue
        j = int(np.argmin(np.abs(np.log10(g["rho"].to_numpy(float) / p))))
        out.append(float(g["level_shift_median"].to_numpy(float)[j] > LARGE_DISPLACEMENT))
    return out


def split_halves_lagrange(dev_ids):
    """Tuning and scoring half of the 48 linearly stable Lagrange draws, as experiment 113 defines
    them (copy of the rule in experiments/118_cap_judge/j_lib.py): ids sorted, permuted with
    numpy.random.default_rng([20261231, 2]); the opening 24 are the tuning half."""
    ids = sorted(dev_ids)
    perm = np.random.default_rng([20261231, 2]).permutation(len(ids))
    tune = {ids[i] for i in perm[:len(ids) // 2]}
    return tune, set(ids) - tune


def lagrange_dev():
    """(orbits, shares) of the Lagrange development set: the 55 linearly stable orbits (48 draws
    of experiment 113, 7 pilot orbits of experiment 111) with the radii of experiment 118, and
    the 9 linearly unstable ones (8 draws, 1 pilot orbit). Label v2, 2,000 periods. Column
    `half`: tuning (the 24 draws on which 1.41 was tuned), scoring (the other 24), pilot."""
    if "lag" in _CACHE:
        return _CACHE["lag"][0].copy(), _CACHE["lag"][1].copy()
    r = radii118()
    r = r[r["set"] == "lagrange_all"].rename(columns={"id": "orbit", "code": "rho50_code"}).drop(columns=["set"])
    t = pd.read_csv(R113 / "dev_orbit_table.csv").rename(columns={"id": "orbit"})
    meta = t[["orbit", "beta", "q", "e", "m1", "m2", "m3", "verdict", "mu", "rho_self"]]
    st = meta[meta["verdict"] == "stable"].merge(r, on="orbit", how="inner")
    assert len(st) == 55
    un = meta[meta["verdict"] != "stable"].copy()
    assert len(un) == 9
    o = pd.concat([st, un], ignore_index=True)
    stable = (o["verdict"] == "stable").to_numpy()
    o["verdict"] = np.where(stable, "linearly stable", "linearly unstable")
    o["linearly_stable"], o["in_scope"], o["short_horizon_only"] = stable, stable, False
    o["set"] = "lagrange"
    tune, score = split_halves_lagrange([i for i in st["orbit"] if i.startswith("lag113")])
    o["half"] = ["" if not s_ else "tuning" if i in tune else "scoring" if i in score else "pilot" for i, s_ in zip(o["orbit"], stable)]
    o["beta_band"] = np.where((o["beta"] >= 0.08) & (o["beta"] <= 0.12), "0.08 to 0.12", "rest")
    o["X_band"] = ""
    c = pd.read_csv(R118 / "lagrange_share_curves.csv")
    o["large_displacement"] = _flag_large(o, c)
    k = c["share"].to_numpy(float) * c["n"].to_numpy(float)
    assert np.abs(k - np.round(k)).max() < 1e-6
    sh = pd.DataFrame({"orbit": c["id"], "rho": c["rho"].astype(float), "n": c["n"].astype(int), "n_regular": np.round(k).astype(int),
                       "level_shift_median": c["level_shift_median"].astype(float)})
    u = pd.read_csv(R113 / "dev_share_curves.csv")
    u = u[u["id"].isin(un["orbit"]) & (u["horizon"] == 2000)]
    sh = pd.concat([sh, pd.DataFrame({"orbit": u["id"], "rho": u["rho"].astype(float), "n": u["n"].astype(int), "n_regular": u["regular_near"].astype(int)})], ignore_index=True)
    _CACHE["lag"] = (o, sh)
    return o.copy(), sh.copy()


def hier_dev(x_edges=X_EDGES_H):
    """(orbits, shares) of the hier114 development set of experiment 116: 53 linearly stable
    in-scope orbits with the radii of experiment 118 and 7 linearly unstable ones; the 22-rung
    ladder, 32 neighbours, label v2, 2,000 periods."""
    r = radii118()
    r = r[r["set"] == "hier114"].rename(columns={"id": "orbit", "code": "rho50_code"}).drop(columns=["set"])
    t = pd.read_csv(R116 / "dev_orbit_table.csv").rename(columns={"id": "orbit"})
    meta = t[["orbit", "origin", "X", "q_in", "q_out", "m1", "m2", "m3", "verdict", "mu", "rho_self"]]
    st = meta[meta["verdict"] == "stable"].merge(r, on="orbit", how="inner")
    un = meta[meta["verdict"] != "stable"].copy()
    assert len(st) == 53 and len(un) == 7
    o = pd.concat([st, un], ignore_index=True)
    stable = (o["verdict"] == "stable").to_numpy()
    o["verdict"] = np.where(stable, "linearly stable", "linearly unstable")
    o["linearly_stable"], o["in_scope"], o["short_horizon_only"] = stable, stable, False
    o["set"] = "hier114"
    o["X_band"] = [band_of(x, x_edges) or "" for x in o["X"]]
    o["beta_band"] = ""
    c = pd.read_csv(R118 / "hier_share_curves.csv")
    o["large_displacement"] = _flag_large(o, c)
    k = c["share"].to_numpy(float) * c["n"].to_numpy(float)
    assert np.abs(k - np.round(k)).max() < 1e-6
    sh = pd.DataFrame({"orbit": c["id"], "rho": c["rho"].astype(float), "n": c["n"].astype(int), "n_regular": np.round(k).astype(int),
                       "level_shift_median": c["level_shift_median"].astype(float)})
    return o, sh


def hier_long():
    """Share table of the second measurement at 8,000 periods of experiment 116 (8 in-scope
    orbits, the rungs around the fall, the same neighbours): results/116_hier_dev/dev_horizon.json."""
    import json
    h = json.loads((R116 / "dev_horizon.json").read_text())
    rows = []
    for e in h["orbits"]:
        for rho, sv in zip(e["rung_distances"], e["share_8000"]):
            k = sv * h["n_neighbours"]
            assert abs(k - round(k)) < 1e-9
            rows.append((e["id"], float(rho), int(h["n_neighbours"]), int(round(k))))
    return pd.DataFrame(rows, columns=["orbit", "rho", "n", "n_regular"])


def stand_in(name, with_unstable=True):
    """(orbits, shares) of the development set standing in for test set `name`: A, D, C2, C2p
    (pilot2), R2b (its 38 orbits with at least 20 turns), L (Lagrange development set), H
    (hier114 development set), U (the same orbits with the bands of X of set U: the code path of
    the family not seen is rehearsed on hier114 development orbits)."""
    if name in ("L", "H", "U"):
        o, s = lagrange_dev() if name == "L" else hier_dev(X_EDGES_U if name == "U" else X_EDGES_H)
        if not with_unstable:
            o = o[o["linearly_stable"]].reset_index(drop=True)
            s = s[s["orbit"].isin(o["orbit"])].reset_index(drop=True)
        return o, s
    dev = STAND_IN[name]
    m = master()
    o = m[m["set"] == dev].reset_index(drop=True).copy()
    if name == "R2b":
        o = o[o["PE"].notna()].reset_index(drop=True)          # the 38 orbits that experiment 118 scored
        s = share_table(dev)
        return o, s[s["orbit"].isin(o["orbit"])].reset_index(drop=True)
    s = share_table(dev)
    if name == "A" and with_unstable:
        ou, su = unstable_opened()
        o = pd.concat([o, ou], ignore_index=True)
        s = pd.concat([s, su], ignore_index=True)
    return o, s


def dev_design(name, **changes):
    """The registered design of a set with the two changes a development stand-in needs: orbits
    of R3 measured on the shorter ladder are not technical failures, and the minimum number of
    in-scope orbits is lowered (R3 has 26, R4 42)."""
    key = "C2" if name == "C2p" else "D" if name == "R2b" else name
    d = dict(R.REGISTERED[key])
    d["require_full_ladder"] = False
    d["min_in_scope"] = 10
    d["min_class"] = 5
    d.update(changes)
    return d


def all_stable_as_scope(o):
    """The judge of experiment 106 scored every linearly stable orbit of a set. This returns the
    orbit table with in_scope = linearly_stable, to reproduce the judge's numbers."""
    o = o.copy()
    o["in_scope"] = o["linearly_stable"].astype(bool)
    o["short_horizon_only"] = False
    return o


def dump(obj, path):
    import json
    path = pathlib.Path(path)
    path.write_text(json.dumps(R._clean(json.loads(json.dumps(obj, default=R._jsonable))), indent=1) + "\n")


def fmt(v, nd=3, sign=False):
    return R._f(v, nd, sign)

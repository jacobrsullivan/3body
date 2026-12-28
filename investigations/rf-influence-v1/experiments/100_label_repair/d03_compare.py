"""DEVELOPMENT, exploratory. Step 3: the candidates for "near", side by side, on every measured set.

Reads results/100_label_repair/{orbits.json, neighbours_all.npz, neighbours_long.npz, linear_all.npz,
linear_obs_all.npz, linear_exact_main.npz, linear_obs_long.npz, linear_exact_long.npz}.
Writes results/100_label_repair/tables.md, summary.json and orbit_labels.csv.
Run:  .env/bin/python experiments/100_label_repair/d03_compare.py        (about 1 minute, one process)

Candidates (label = "regular" and the candidate's "near"; constants at their central value):
  frozen  excursion <= 10 x excursion of the first period                       (the frozen primary label)
  a       no "near" condition                                                   (pre-registered "bound off")
  b       proportionality, reference = median excursion of the neighbours that reached the horizon
          at the smallest distance rho_0; near <=> gate (log-slope of that median between the two
          smallest distances >= 1/2) and excursion <= 10 x (rho / rho_0) x reference
  b_reg   the same with the medians taken over the regular neighbours
  c       linear bound: excursion <= 3 x L, L = the stored measurement applied to the linearised
          motion of the same displacement over P* periods, P* from the growth factor g = 3
  c_fo    the same with the first-order excursion (d01_linear.py) and P* rounded down to its grid
  e       orbit-level linear tube: excursion <= 3 x rho x K, K = largest first-order excursion per
          unit distance among 256 fresh draws over P* periods
  d       the drift test of the frozen pipeline: drift <= 1e-7
"scale" multiplies the candidate's constant (10, 10, 3, 3, 3, 1e-7) by 1/3, 1 or 3.
"""
import collections
import csv
import json

import numpy as np
from scipy.stats import spearmanr

import lr_lib as L
import labels_lib as LL
import label_v2 as V2

CANDS = ("frozen", "a", "b", "b_reg", "c", "c_fo", "e", "d")
CONST = {"frozen": ("bound", 10.0), "a": ("-", None), "b": ("c_p", 10.0), "b_reg": ("c_p", 10.0),
         "c": ("c_l", 3.0), "c_fo": ("c_l", 3.0), "e": ("c_l", 3.0), "d": ("drift", 1e-7)}
SCALES = (1.0 / 3.0, 1.0, 3.0)
G0 = 3.0
CENSOR = 3.0            # analysis.censor_factor of the frozen configuration
out_md = []


def P(*a):
    out_md.append(" ".join(str(x) for x in a))


def near(T, name, h, scale=1.0, g=G0):
    if name == "c":
        return LL.near_linear_obs(T, h, c=3.0 * scale, g=g)
    if name == "c_fo":
        return LL.near_linear(T, h, c=3.0 * scale, g=g)
    if name == "e":
        return LL.near_linear(T, h, c=3.0 * scale, g=g, orbit_level=4)
    return LL.candidate(T, name, h, scale)


def rho50(share, ladder):
    """rho_50 and its code as in rfi.neighbourhood.regular_radius and lockbox_lib.rho50_coded."""
    s = share[:len(ladder)]
    if s[0] < 0.5:
        return ladder[0] / CENSOR, -1
    for a in range(len(ladder) - 1):
        if s[a] >= 0.5 > s[a + 1]:
            w = (s[a] - 0.5) / (s[a] - s[a + 1])
            return float(np.exp(np.log(ladder[a]) + w * (np.log(ladder[a + 1]) - np.log(ladder[a])))), 0
    return ladder[-1] * CENSOR, 1


def main():
    T = LL.Table()
    n = T.n
    S = {"candidates": list(CANDS), "constants": {k: v[1] for k, v in CONST.items()}, "g": G0}
    reg = {"f": T.regular("f"), "m": T.regular("m")}
    M = {(c, s, h): reg[h] & near(T, c, h, s) for c in CANDS for s in SCALES for h in "fm"}
    Y = {k: T.Y(v) for k, v in M.items()}
    Z = {k: T.Z(v) for k, v in M.items()}
    SH = {k: T.share(v) for k, v in M.items() if k[1] == 1.0}
    Zc = {k: np.where(v >= 0, np.cumprod(np.where(v == 1, 1, 0), axis=1), -1) for k, v in Z.items()}
    is_set = {s: T.set == s for s in L.SETS}
    st, un = T.verdict == "stable", T.verdict == "unstable"
    op = is_set["open"]
    Yoff, Ypr = Y[("a", 1.0, "f")], Y[("frozen", 1.0, "f")]
    fix37 = op & st & (Ypr == 0) & (Yoff == 1)
    fix20 = fix37 & (T.stratum == "st4")
    s27 = op & un & (Yoff == 1)
    assert fix37.sum() == 37 and fix20.sum() == 20 and s27.sum() == 27
    obs = LL._attach_obs(T)
    mu = obs["mu"]

    P("# Experiment 100: candidates for the \"near\" part of the outcome label (DEVELOPMENT, exploratory)\n")
    P("Written by `experiments/100_label_repair/d03_compare.py`. Every number is computed here from the stored "
      "neighbour runs; nothing is a result of a frozen test. \"Regular\" = reached the horizon, energy error at most "
      "1e-9, MEGNO at most 3.0. Y = [share of regular-and-near neighbours at rho = 1e-4 at least 0.9]; "
      "Z = [share at a rung at least 1/2]. Horizon N = final horizon of the set (2,000 periods; R2 and R2b: "
      "100 to 1,000, see `orbits.json`).\n")
    P("Candidates and central constants: " + "; ".join(f"`{c}` ({CONST[c][0]} = {CONST[c][1]})" for c in CANDS)
      + f"; growth factor of `c`, `c_fo`, `e`: g = {G0:g}. Definitions: docstring of the script and README.\n")

    # ---------------------------------------------------------------- T1: Y by stratum
    P("## T1. Y at rho = 1e-4 by stratum: orbits with Y = 1 / orbits\n")
    P("Last column: candidate `c` with the connected rule (Y = 1 and at least half of the neighbours regular and "
      "near at every smaller distance of the ladder).\n")
    zc_c = Z[("c", 1.0, "f")]
    Yconn = np.array([int(Y[("c", 1.0, "f")][i] == 1 and (zc_c[i, :T.jy[i]] == 1).all()) for i in range(T.no)])
    S["Y_connected_differs_from_Y_c"] = [T.orbits[i]["id"] for i in np.nonzero(Yconn != Y[("c", 1.0, "f")])[0]]
    S["T1"] = {}
    for name in L.SETS:
        strata = [s for s in L.STRATA + ("undecided",) if (is_set[name] & (T.stratum == s)).any()]
        rows = []
        S["T1"][name] = {}
        for s in strata + ["all linearly stable", "all linearly unstable"]:
            m = is_set[name] & ((T.stratum == s) if s in strata else (st if "stable" in s and "unstable" not in s else un))
            if not m.any():
                continue
            rows.append([s, int(m.sum())] + [int(Y[(c, 1.0, "f")][m].sum()) for c in CANDS] + [int(Yconn[m].sum())])
            S["T1"][name][s] = {"n": int(m.sum()), **{c: int(Y[(c, 1.0, "f")][m].sum()) for c in CANDS},
                                "c_connected": int(Yconn[m].sum())}
        P(f"**{name}** ({L.SET_TEXT[name]})\n")
        P(L.md_table(["stratum", "orbits"] + list(CANDS) + ["c, connected"], rows))

    # ---------------------------------------------------------------- T2: Z by stratum and rung
    P("## T2. Per-rung outcome Z by stratum: orbits with Z = 1 at each rung\n")
    P("One line per stratum and candidate; columns are the rungs of the set's ladder. "
      "\"conn.\" lines give the connected variant (Z = 1 at the rung and at every smaller rung).\n")
    S["T2"] = {}
    for name in L.SETS:
        lad = T.ladder[int(np.nonzero(is_set[name])[0][0])]
        strata = [s for s in L.STRATA + ("undecided",) if (is_set[name] & (T.stratum == s)).any()]
        rows = []
        S["T2"][name] = {"ladder": lad.tolist()}
        for s in strata:
            m = is_set[name] & (T.stratum == s)
            for c in CANDS:
                z = Z[(c, 1.0, "f")][m][:, :len(lad)]
                rows.append([s, int(m.sum()), c] + [int((z[:, j] == 1).sum()) for j in range(len(lad))])
                S["T2"][name][f"{s}|{c}"] = rows[-1][3:]
            for c in ("a", "b", "c"):
                z = Zc[(c, 1.0, "f")][m][:, :len(lad)]
                rows.append([s, int(m.sum()), c + " conn."] + [int((z[:, j] == 1).sum()) for j in range(len(lad))])
                S["T2"][name][f"{s}|{c}|connected"] = rows[-1][3:]
        P(f"**{name}**\n")
        P(L.md_table(["stratum", "orbits", "candidate"] + [f"{r:.0e}" for r in lad], rows))

    # ---------------------------------------------------------------- T3 / T4
    P("## T3. The orbits that experiment 084 found to fail only through the frozen bound\n")
    P("37 linearly stable sampled orbits of the opened family have Y = 0 under the frozen label and Y = 1 with the "
      "bound off; 20 of them are in the top stratum (margin above 1e-2). Orbits with Y = 1:\n")
    rows = []
    S["T3"] = {}
    for c in CANDS:
        r = [c] + [f"{int(Y[(c, s, 'f')][fix20].sum())} / 20" for s in SCALES] + \
            [f"{int(Y[(c, s, 'f')][fix37].sum())} / 37" for s in SCALES]
        rows.append(r)
        S["T3"][c] = {"of20": [int(Y[(c, s, "f")][fix20].sum()) for s in SCALES],
                      "of37": [int(Y[(c, s, "f")][fix37].sum()) for s in SCALES]}
    P(L.md_table(["candidate", "the 20: constant / 3", "central", "x 3", "the 37: constant / 3", "central", "x 3"], rows))

    P("## T4. The 27 linearly unstable orbits with regular neighbours (Y = 1 with the bound off)\n")
    rows = []
    S["T4"] = {}
    lad = T.ladder[int(np.nonzero(op)[0][0])]
    for c in CANDS:
        z = Z[(c, 1.0, "f")][s27]
        zc = Zc[(c, 1.0, "f")][s27]
        ysh = SH[(c, 1.0, "f")][s27, 2]
        rows.append([c] + [f"{int(Y[(c, s, 'f')][s27].sum())} / 27" for s in SCALES]
                    + [f"{np.median(ysh):.2f}", " ".join(str(int((z[:, j] == 1).sum())) for j in range(9)),
                       " ".join(str(int((zc[:, j] == 1).sum())) for j in range(9))])
        S["T4"][c] = {"Y1_by_scale": [int(Y[(c, s, "f")][s27].sum()) for s in SCALES],
                      "median_share_at_1e-4": float(np.median(ysh)),
                      "Z1_by_rung": [int((z[:, j] == 1).sum()) for j in range(9)],
                      "Z1_connected_by_rung": [int((zc[:, j] == 1).sum()) for j in range(9)],
                      "ids_Y1_central": [T.orbits[i]["id"] for i in np.nonzero(s27 & (Y[(c, 1.0, "f")] == 1))[0]]}
    P(L.md_table(["candidate", "Y = 1: constant / 3", "central", "x 3", "median share at 1e-4 (central)",
                  "orbits with Z = 1 at 1e-5 ... 1e-1 (central)", "the same, connected"], rows))
    rows = []
    for c in CANDS:
        m = op & un
        z = Z[(c, 1.0, "f")][m]
        zc = Zc[(c, 1.0, "f")][m]
        rows.append([c, int(Y[(c, 1.0, "f")][m].sum()), int(((z == 1).sum(axis=1) > 0).sum()),
                     " ".join(str(int((z[:, j] == 1).sum())) for j in range(9)),
                     " ".join(str(int((zc[:, j] == 1).sum())) for j in range(9)),
                     ", ".join(L.short(T.orbits[i]["id"]) + " (" + T.orbits[i]["stratum"] + ")"
                               for i in np.nonzero(m & (Y[(c, 1.0, "f")] == 1))[0][:6])])
    P("All 276 linearly unstable sampled orbits of the opened family (central constants):\n")
    P(L.md_table(["candidate", "Y = 1", "orbits with Z = 1 at some rung", "orbits with Z = 1 at 1e-5 ... 1e-1",
                  "the same, connected", "orbits with Y = 1 (first six)"], rows))

    # ---------------------------------------------------------------- T5: horizons
    P("## T5. Labels that change with the horizon\n")
    P("Between the earlier stored horizon (N/2) and the final one (N), same neighbours. \"lost\" = regular-and-near "
      "at N/2 and not at N; \"gained\" = the reverse. Z cells = (orbit, rung) pairs.\n")
    S["T5"] = {}
    for name in L.SETS:
        mo = is_set[name]
        mn = mo[T.orb]
        rows = []
        S["T5"][name] = {}
        for c in CANDS:
            a, b = M[(c, 1.0, "m")][mn], M[(c, 1.0, "f")][mn]
            zf, zm = Z[(c, 1.0, "f")][mo], Z[(c, 1.0, "m")][mo]
            r = {"neighbours": int(mn.sum()), "lost": int((a & ~b).sum()), "gained": int((~a & b).sum()),
                 "Y_changed": int((Y[(c, 1.0, "f")][mo] != Y[(c, 1.0, "m")][mo]).sum()),
                 "Y_1to0": int(((Y[(c, 1.0, "m")][mo] == 1) & (Y[(c, 1.0, "f")][mo] == 0)).sum()),
                 "Z_changed": int(((zf != zm) & (zf >= 0)).sum())}
            S["T5"][name][c] = r
            rows.append([c, r["neighbours"], r["lost"], r["gained"], f"{r['Y_changed']} ({r['Y_1to0']} from 1 to 0)",
                         r["Z_changed"]])
        P(f"**{name}** ({int(mo.sum())} orbits)\n")
        P(L.md_table(["candidate", "neighbour runs", "lost", "gained", "orbits whose Y changes", "Z cells that change"], rows))

    long_tables(T, S)

    # ---------------------------------------------------------------- T6: sensitivity
    P("## T6. Sensitivity to the candidate's constant (a factor 3 each way)\n")
    groups = [("opened family, linearly stable (141)", op & st), ("of these, top stratum (64)", op & (T.stratum == "st4")),
              ("the 20", fix20), ("opened family, linearly unstable (276)", op & un), ("the 27", s27),
              ("R2b (101)", is_set["R2b"]), ("R3 (48)", is_set["R3"]), ("R4 (48)", is_set["R4"]),
              ("pilot, linearly stable (63)", (is_set["pilot1"] | is_set["pilot2"]) & st),
              ("pilot, linearly unstable (40)", (is_set["pilot1"] | is_set["pilot2"]) & un)]
    rows = []
    S["T6"] = {}
    for c in CANDS:
        if c == "a":
            continue
        for s in SCALES:
            yk, zk = Y[(c, s, "f")], Z[(c, s, "f")]
            dy = int((yk != Y[(c, 1.0, "f")]).sum())
            dz = int(((zk != Z[(c, 1.0, "f")]) & (zk >= 0)).sum())
            rows.append([c, f"{CONST[c][1] * s:.3g}"] + [int(yk[m].sum()) for _, m in groups] + [dy, dz])
            S["T6"][f"{c}|{CONST[c][1] * s:.3g}"] = {"Y1": {gname: int(yk[m].sum()) for gname, m in groups},
                                                      "orbits_Y_differs_from_central": dy,
                                                      "Z_cells_differ_from_central": dz}
    P("Orbits with Y = 1 in each group; the last two columns count, over all 758 orbits (6,542 rungs), the orbits "
      "whose Y and the rungs whose Z differ from the central constant.\n")
    P(L.md_table(["candidate", "constant"] + [g for g, _ in groups] + ["Y differs", "Z cells differ"], rows))

    P("Candidate `c`, both constants (g on the list of `d01c_exact_spans.py`; a factor 3 each way in the span P* is "
      "g = 3^(1/3) and g = 27):\n")
    rows = []
    S["T6_c_grid"] = {}
    other_st = ~op & st
    for g in obs["glist"]:
        for cl in (1.0, 1.5, 2.0, 3.0, 5.0, 9.0):
            mk = reg["f"] & LL.near_linear_obs(T, "f", cl, g)
            yk, zk = T.Y(mk), T.Z(mk)
            zkc = np.cumprod(np.where(zk == 1, 1, 0), axis=1)
            r = {"open_stable_Y1": int(yk[op & st].sum()), "the20_Y1": int(yk[fix20].sum()),
                 "open_unstable_Y1": int(yk[op & un].sum()), "the27_Y1": int(yk[s27].sum()),
                 "open_unstable_orbits_Z1_some_rung": int(((zk[op & un] == 1).sum(axis=1) > 0).sum()),
                 "open_unstable_orbits_Zconn_some_rung": int((zkc[op & un].sum(axis=1) > 0).sum()),
                 "other_sets_stable_Y_differs_from_a": int((yk != Yoff)[other_st].sum()),
                 "other_sets_stable_Z_cells_differ_from_a": int(((zk != Z[("a", 1.0, "f")]) & (zk >= 0))[other_st].sum()),
                 "open_stable_Z_cells_differ_from_a": int(((zk != Z[("a", 1.0, "f")]) & (zk >= 0))[op & st].sum()),
                 "pilot_unstable_Y1": int(yk[(is_set["pilot1"] | is_set["pilot2"]) & un].sum())}
            S["T6_c_grid"][f"g={g:.4g}|c={cl:g}"] = r
            rows.append([f"{g:.3g}", f"{cl:g}"] + list(r.values()))
    P(L.md_table(["g", "c_l", "opened, lin. stable: Y = 1 (of 141)", "the 20", "opened, lin. unstable: Y = 1 (of 276)",
                  "the 27", "opened, lin. unstable: orbits with Z = 1 at some rung", "the same, connected",
                  "other sets, lin. stable: orbits whose Y differs from `a` (of 300)",
                  "other sets, lin. stable: Z cells that differ from `a`",
                  "opened, lin. stable: Z cells that differ from `a`", "pilot, lin. unstable: Y = 1 (of 40)"], rows))

    # ---------------------------------------------------------------- T7: how many labels each test decides
    P("## T7. Regular neighbours that each candidate calls \"not near\" (final horizon, central constants)\n")
    rows = []
    S["T7"] = {}
    for name in L.SETS:
        for vname, vm in (("linearly stable", st), ("linearly unstable", un)):
            m = (is_set[name] & vm)[T.orb] & reg["f"]
            if not m.any():
                continue
            r = {c: int((m & ~M[(c, 1.0, "f")]).sum()) for c in CANDS}
            S["T7"][f"{name}|{vname}"] = {"regular": int(m.sum()), **r}
            rows.append([name, vname, int(m.sum())] + [r[c] for c in CANDS])
    P(L.md_table(["set", "orbits", "regular neighbours"] + list(CANDS), rows))

    # ---------------------------------------------------------------- T8: the ratio behind candidate c
    P("## T8. Candidate `c`: stored excursion divided by the linear excursion L, regular neighbours\n")
    Lf, span = LL.linear_obs(T, "f", G0)
    with np.errstate(invalid="ignore", divide="ignore"):
        ratio = n["excursion_f"] / Lf
    rows = []
    S["T8"] = {}
    for name in L.SETS:
        for vname, vm in (("linearly stable", st), ("linearly unstable", un)):
            m = (is_set[name] & vm)[T.orb] & reg["f"] & np.isfinite(ratio)
            if m.sum() < 5:
                continue
            q = ratio[m]
            pc = np.percentile(q, [5, 50, 95, 99])
            r = [name, vname, int(m.sum())] + [f"{x:.2f}" for x in pc] + [f"{q.max():.3g}"] + \
                [f"{(q > t).mean():.4f}" for t in (1.5, 2, 3, 5, 9)]
            rows.append(r)
            S["T8"][f"{name}|{vname}"] = {"n": int(m.sum()), "p5_p50_p95_p99": pc.tolist(), "max": float(q.max()),
                                          "share_above_1.5_2_3_5_9": [float((q > t).mean()) for t in (1.5, 2, 3, 5, 9)]}
    P(L.md_table(["set", "orbits", "regular neighbours", "5 %", "median", "95 %", "99 %", "largest",
                  "share above 1.5", "above 2", "above 3", "above 5", "above 9"], rows))
    rows = []
    S["T8_by_rung_open"] = {}
    for vname, vm in (("linearly stable", st), ("the 27", s27), ("other linearly unstable", op & un & ~s27)):
        for j in range(9):
            m = (op & vm)[T.orb] & reg["f"] & (T.ri == j) & np.isfinite(ratio)
            if m.sum() < 5:
                continue
            q = ratio[m]
            pc = np.percentile(q, [5, 50, 95])
            rows.append([vname, f"{lad[j]:.0e}", int(m.sum())] + [f"{x:.3g}" for x in pc] + [f"{(q > 3).mean():.3f}"])
            S["T8_by_rung_open"][f"{vname}|{lad[j]:.0e}"] = {"n": int(m.sum()), "p5_p50_p95": pc.tolist(),
                                                             "share_above_3": float((q > 3).mean())}
    P("Opened family, by distance:\n")
    P(L.md_table(["orbits", "rho", "regular neighbours", "5 %", "median", "95 %", "share above 3"], rows))
    um = op & un
    sp_o = np.array([V2.span_periods(m_, o["n_final"], G0) for m_, o in zip(mu, T.orbits)])
    S["spans"] = {"open_unstable_span_percentiles_0_25_50_75_100": np.percentile(sp_o[um], [0, 25, 50, 75, 100]).tolist(),
                  "open_unstable_span_below_N": int((sp_o[um] < 2000).sum()),
                  "stable_all_sets_span_below_N": int((sp_o[st] < np.array([o["n_final"] for o in T.orbits])[st]).sum()),
                  "mu_minus_1_max_stable_all_sets": float(np.max(mu[st] - 1.0)),
                  "undecided_orbits": [{"id": T.orbits[i]["id"], "mu_minus_1": float(mu[i] - 1), "span": int(sp_o[i])}
                                       for i in np.nonzero(T.verdict == "undecided")[0]]}
    P(f"Span P* at g = {G0:g}: equal to the horizon for every linearly stable orbit of every set "
      f"(largest mu - 1 among them: {S['spans']['mu_minus_1_max_stable_all_sets']:.1e}); among the 276 linearly "
      f"unstable orbits of the opened family it is below the horizon for {S['spans']['open_unstable_span_below_N']} "
      f"and runs from {int(np.min(sp_o[um]))} to {int(np.max(sp_o[um]))} periods (median {int(np.median(sp_o[um]))}).\n")

    # ---------------------------------------------------------------- T9: rho_50 and the graded scores
    P("## T9. Measured radius rho_50 under each candidate, linearly stable orbits with a twist calculation\n")
    P("rho_50 as in the frozen analysis (first fall of the share through 1/2, log-linear interpolation; censored "
      "values coded at a factor 3 outside the ladder). Spearman rank correlation with S2 over the sample as drawn. "
      "\"rho_50 differs\" counts orbits whose rho_50 differs from candidate `a` by more than 1 %.\n")
    rows = []
    S["T9"] = {}
    for name in L.SETS:
        idx = [i for i in np.nonzero(is_set[name] & st)[0] if T.orbits[i]["twist_status"] == "ok" and T.orbits[i]["S2"]]
        if len(idx) < 10:
            continue
        s2 = np.array([T.orbits[i]["S2"] for i in idx])
        ra = np.array([rho50(SH[("a", 1.0, "f")][i], T.ladder[i])[0] for i in idx])
        for c in CANDS:
            rc = np.array([rho50(SH[(c, 1.0, "f")][i], T.ladder[i]) for i in idx])
            rho_s = float(spearmanr(s2, rc[:, 0]).statistic)
            d = int((np.abs(np.log(rc[:, 0] / ra)) > 0.01).sum())
            cens = int((rc[:, 1] != 0).sum())
            S["T9"][f"{name}|{c}"] = {"n": len(idx), "spearman_S2": rho_s, "rho50_differs_from_a": d, "censored": cens}
            rows.append([name, len(idx), c, f"{rho_s:.3f}", d, cens])
    P(L.md_table(["set", "orbits", "candidate", "Spearman(S2, rho_50)", "rho_50 differs from `a`", "censored"], rows))

    # ---------------------------------------------------------------- per-orbit csv
    with open(L.OUT / "orbit_labels.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["set", "id", "verdict", "stratum", "margin", "mu", "span_g3", "n_final", "in_the_20", "in_the_37",
                    "in_the_27"] + [f"Y_{c}" for c in CANDS] + [f"share_1e-4_{c}" for c in CANDS]
                   + [f"Z_{c}" for c in ("a", "b", "c")] + ["Zconnected_c"])
        for i, o in enumerate(T.orbits):
            nl = len(T.ladder[i])
            w.writerow([o["set"], o["id"], o["verdict"], o["stratum"], f"{o['margin']:.6e}", f"{mu[i]:.12g}", int(sp_o[i]),
                        o["n_final"], int(fix20[i]), int(fix37[i]), int(s27[i])]
                       + [int(Y[(c, 1.0, "f")][i]) for c in CANDS]
                       + [f"{SH[(c, 1.0, 'f')][i, T.jy[i]]:.4f}" for c in CANDS]
                       + ["".join(str(int(z)) for z in Z[(c, 1.0, "f")][i, :nl]) for c in ("a", "b", "c")]
                       + ["".join(str(int(z)) for z in Zc[("c", 1.0, "f")][i, :nl])])

    (L.OUT / "tables.md").write_text("\n".join(out_md) + "\n")
    L.write_json(L.OUT / "summary.json", S)
    print("wrote tables.md, summary.json, orbit_labels.csv")


def long_tables(T, S):
    """Labels at 2,000, 4,000 and 8,000 periods for the 1,408 runs of neighbours_long.npz."""
    n = dict(np.load(L.OUT / "neighbours_long.npz", allow_pickle=False))
    lo = np.load(L.OUT / "linear_obs_long.npz")
    lx = np.load(L.OUT / "linear_exact_long.npz")
    mu = np.load(L.OUT / "linear_all.npz")["lam_red"].max(axis=1)
    HZ = (1000, 2000, 4000, 8000)
    orb = n["orbit"]
    oidx = np.array(sorted(set(orb.tolist())))
    e0, slope, r0 = LL.prop_reference(T, "f", "alive")
    e0r, sloper, _ = LL.prop_reference(T, "f", "regular")
    ig = int(np.argmin(np.abs(lx["glist"] - G0)))

    def lab(c, h):
        m = n[f"megno_{h}"]
        reg = n[f"alive_{h}"] & (n[f"energy_err_{h}"] <= L.ENERGY_MAX) & np.isfinite(m) & (m <= L.MEGNO_MAX)
        e = n[f"excursion_{h}"]
        with np.errstate(invalid="ignore"):
            if c == "a":
                nr = np.ones(len(e), bool)
            elif c == "frozen":
                nr = ~(e / np.maximum(n["exc_first"], 1e-300) > 10.0)
            elif c == "d":
                nr = ~(n[f"drift_{h}"] > L.DRIFT_MAX)
            elif c in ("b", "b_reg"):
                ee, ss = (e0, slope) if c == "b" else (e0r, sloper)
                nr = (ss >= 0.5)[orb] & (e <= 10.0 * (n["rho"] / r0[orb]) * ee[orb])
            elif c == "c":
                jh = int(np.searchsorted(lo["pgrid"], h))
                Lh = lo["L"][:, jh].copy()
                span = np.array([V2.span_periods(mu[i], h, G0) for i in orb])
                short = span < h
                Lh[short] = np.nan
                xi = lx["nidx"]
                ih = HZ.index(h)
                use = short[xi]
                assert (lx["span"][use, ig, ih] == span[xi[use]]).all()
                Lh[xi[use]] = lx["L"][use, ig, ih]
                assert np.isfinite(Lh[reg]).all()
                nr = e <= 3.0 * Lh
            else:
                return None
        return reg & nr

    P("**Runs followed for 8,000 periods** (`neighbours_long.npz`: the pipeline's own neighbours at rho = 1e-4 of 13 "
      "orbits of the opened family, experiment 083 part 2, 64 each, and of 18 pilot orbits, experiment 071, 32 each). "
      "Candidates `b` and `b_reg` use the reference and the gate measured at 2,000 periods, because the two smallest "
      "distances were not run longer. `c_fo` and `e` are not evaluated here.\n")
    rows = []
    S["T5_long"] = {}
    for c in ("frozen", "a", "b", "b_reg", "c", "d"):
        lab_h = {h: lab(c, h) for h in HZ}
        yv = {}
        for h in HZ:
            k = np.array([lab_h[h][orb == i].mean() for i in oidx])
            yv[h] = (k >= L.Y_LEVEL).astype(int)
        r = {"runs": int(len(orb)), "regular_near_2000": int(lab_h[2000].sum()), "regular_near_4000": int(lab_h[4000].sum()),
             "regular_near_8000": int(lab_h[8000].sum()),
             "lost_2000_to_8000": int((lab_h[2000] & ~lab_h[8000]).sum()),
             "gained_2000_to_8000": int((~lab_h[2000] & lab_h[8000]).sum()),
             "lost_1000_to_2000": int((lab_h[1000] & ~lab_h[2000]).sum()),
             "gained_1000_to_2000": int((~lab_h[1000] & lab_h[2000]).sum()),
             "orbits": int(len(oidx)), "Y1_2000": int(yv[2000].sum()), "Y1_8000": int(yv[8000].sum()),
             "Y_changed_2000_to_8000": int((yv[2000] != yv[8000]).sum()),
             "Y_changed_ids": [f"{T.orbits[i]['id']} ({T.orbits[i]['stratum']}, {int(yv[2000][a])} to {int(yv[8000][a])})"
                               for a, i in enumerate(oidx) if yv[2000][a] != yv[8000][a]]}
        S["T5_long"][c] = r
        rows.append([c, r["runs"], r["regular_near_2000"], r["regular_near_4000"], r["regular_near_8000"],
                     r["lost_2000_to_8000"], r["gained_2000_to_8000"], f"{r['Y1_2000']} / {r['orbits']}",
                     f"{r['Y1_8000']} / {r['orbits']}", r["Y_changed_2000_to_8000"]])
    P(L.md_table(["candidate", "runs", "regular and near at 2,000", "at 4,000", "at 8,000", "lost 2,000 to 8,000",
                  "gained", "orbits with Y = 1 at 2,000", "at 8,000", "orbits whose Y changes"], rows))
    for c in ("a", "b", "c"):
        if S["T5_long"][c]["Y_changed_ids"]:
            P(f"Orbits whose Y changes between 2,000 and 8,000 periods under `{c}`: "
              + "; ".join(S["T5_long"][c]["Y_changed_ids"]) + ".\n")


if __name__ == "__main__":
    main()

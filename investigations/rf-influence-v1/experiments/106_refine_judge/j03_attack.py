"""Experiment 106, step 3: attacks on the candidates.

DEVELOPMENT PHASE, EXPLORATORY. Everything is arithmetic on stored quantities of development
orbits; nothing is integrated; no orbit of the coming frozen test is touched.

A. Refit check for rho_geo: the three fractions (f12, f3, f4) on a grid, tuned on each set alone
   and on every four of the five transfer sets, scored on the others.
B. Design sensitivity of the two cloud candidates: other fixed directions, more directions.
C. Permutation check: the twist block (omega, sigma, tau, K, m) of each orbit is exchanged with
   that of another orbit of the same set, the conversion block (c_j(phi), w, kappa) is kept.
   Scored (i) against the radius of the orbit that owns the conversion block, (ii) against the
   radius of the orbit that owns the twist block, (iii) full shuffle of the prediction.
D. What single ingredients carry: kappa alone, the twist alone, U alone, S2 without conversion.
E. Selection among the geometry attempt's stored variants with one set held out.
F. Where rho_self differs from rho_S2; the opened family by margin band.

Writes results/106_refine_judge/attack.json, attack.md, geo_grid.npz, design_sensitivity.csv.
"""
from __future__ import annotations

import argparse
import itertools
import math
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

import j_lib as J
import candidates as C
from j01_predictions import mode_projections, GEO

F12 = [0.10, 0.12, 0.15, 0.18, 0.21, 0.25, 0.30, 0.35, 0.42, 0.50, 0.70, 1.00]
F3 = [0.20, 0.30, 0.40, 0.50, 0.60, 0.70, 0.85, 1.00]
F4 = [0.35, 0.50, 0.70, 1.00, 1.40, 2.00]
ALT_SEEDS = [(20261229, 11), (20261229, 12), (20261229, 13)]
PERM_GROUPS = ["opened", "R4", "pilot2", "R3", "R2b_t20", "R2b_rest"]


def twist_block(row):
    return ((row["omega_1"], row["omega_2"]), (int(row["sigma_1"]), int(row["sigma_2"])),
            np.array([[row["tau_11"], row["tau_12"]], [row["tau_21"], row["tau_22"]]]), float(row["U"]),
            int(row["K"]), (int(row["m_1"]), int(row["m_2"])))


def geo_levels(om, sg, tau, U, c, w, K, m, seed=C.GEO_SEED, ndir=C.GEO_NDIR, step=C.GEO_PHASE_STEP):
    """Per ray the largest (g . a) over the lines of order 1-2, of order 3 and of order 4."""
    tau_hat = tau * U
    amp, wt = C.ray_amplitudes(c, w, C.fixed_directions(seed, ndir), step)
    a = 2.0 * math.pi * amp * np.asarray(sg, float)[None, :] / U
    M = {1: np.full(len(a), -np.inf), 3: np.full(len(a), -np.inf), 4: np.full(len(a), -np.inf)}
    for k1, k2, _n, d, order in C.primitive_lines(om, K, m):
        g = (tau_hat[0, :] * k1 + tau_hat[1, :] * k2) / d
        key = 1 if order <= 2 else order
        np.maximum(M[key], a @ g, out=M[key])
    return M, wt


def work_grid(args):
    row, with_grid = args
    om, sg, tau, U, K, m = twist_block(row)
    c, w, *_ = mode_projections(row["set"], row["orbit_id"])
    out = {}
    if with_grid:
        M, wt = geo_levels(om, sg, tau, U, c, w, K, m)
        grid = np.empty((len(F12), len(F3), len(F4)))
        for i, f12 in enumerate(F12):
            a12 = M[1] / f12
            for j, f3 in enumerate(F3):
                a123 = np.maximum(a12, M[3] / f3)
                for l, f4 in enumerate(F4):
                    grid[i, j, l] = C.radius_at_share(np.maximum(a123, M[4] / f4), wt)
        out["grid"] = grid
    # design sensitivity
    for n, seed in enumerate(ALT_SEEDS):
        Ma, wa = geo_levels(om, sg, tau, U, c, w, K, m, seed=seed)
        out[f"geo_alt{n}"] = C.radius_at_share(np.maximum(np.maximum(Ma[1] / C.GEO_F12, Ma[3] / C.GEO_F3), Ma[4]), wa)
    Mb, wb = geo_levels(om, sg, tau, U, c, w, K, m, seed=C.COV_SEED, ndir=512, step=1)
    out["geo_512dir_all_phases"] = C.radius_at_share(np.maximum(np.maximum(Mb[1] / C.GEO_F12, Mb[3] / C.GEO_F3), Mb[4]), wb)
    out["geo_U_set_to_1_tau_hat_kept"] = C.rho_geo(om, sg, tau * U, 1.0, c * 1.0 / math.sqrt(U), w, K, m)
    # rho_cov on other directions (512, all phases)
    amp_levels = []
    for seed in ALT_SEEDS:
        amp, wt2 = C.ray_amplitudes(c, w, C.fixed_directions(seed, C.COV_NDIR), 1)
        e = 2.0 * math.pi * amp * np.asarray(sg, float)[None, :]
        lev = np.full(len(e), -np.inf)
        for k1, k2, d in C.near_lines(om):
            np.maximum(lev, e @ ((tau[0, :] * k1 + tau[1, :] * k2) / d), out=lev)
        amp_levels.append(C.radius_at_share(lev, wt2))
    for n, v in enumerate(amp_levels):
        out[f"cov_alt{n}"] = v
    return out


def work_perm(args):
    own, donor = args
    om, sg, tau, U, K, m = twist_block(donor)
    c, w, *_ = mode_projections(own["set"], own["orbit_id"])
    return (C.rho_geo(om, sg, tau, U, c, w, K, m), C.rho_cov(om, sg, tau, c, w, 1.0))


def tune_loss(D, grid, sets, lab="v2"):
    """Mean of |x| over the orbits inside the ladder, every set weighted equally; one value per grid point."""
    loss = 0.0
    for s in sets:
        ok = D.masks[s] & (D.code[lab] == 0)
        x = np.log10(D.rho50[lab][ok][:, None, None, None] / grid[ok])
        loss = loss + np.mean(np.abs(x), axis=0)
    return loss / len(sets)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=5)
    ap.add_argument("--perms", type=int, default=20)
    ap.add_argument("--reuse", action="store_true", help="reuse geo_grid.npz, design_sensitivity.csv and perm_cache.npz if present")
    a = ap.parse_args()
    t0 = time.time()
    df = J.load_orbits()
    D = J.Data(df, J.load_shares())
    P = pd.read_csv(J.OUT / "predictions.csv")
    df["K"], df["m_1"], df["m_2"] = P["K"].values, P["m_1"].values, P["m_2"].values
    use = df["set"].isin(["opened", "R4", "pilot2", "R3", "R2b", "pilot1"]).to_numpy()
    rows = [r for _, r in df[use].iterrows()]
    idx_use = np.flatnonzero(use)
    A = {"seed": [J.SEED, 3]}
    f = J.fmt
    md = ["# Experiment 106: attacks on the candidates (DEVELOPMENT PHASE, EXPLORATORY)", "",
          "Written by `experiments/106_refine_judge/j03_attack.py`. Label v2. x = log10(measured rho_50 / predicted radius).", ""]

    # ---------------- A, B: grid and design ----------------------------------------------------
    alt_keys = ["geo_alt0", "geo_alt1", "geo_alt2", "geo_512dir_all_phases", "geo_U_set_to_1_tau_hat_kept", "cov_alt0", "cov_alt1", "cov_alt2"]
    have_grid = a.reuse and (J.OUT / "geo_grid.npz").exists()
    have_ds = a.reuse and (J.OUT / "design_sensitivity.csv").exists()
    if have_grid:
        grid = np.load(J.OUT / "geo_grid.npz")["grid"]
    if have_ds:
        ds = pd.read_csv(J.OUT / "design_sensitivity.csv")
    if not (have_grid and have_ds):
        with ProcessPoolExecutor(a.workers) as ex:
            res = list(ex.map(work_grid, [(r, not have_grid) for r in rows], chunksize=4))
        if not have_grid:
            grid = np.full((len(df), len(F12), len(F3), len(F4)), np.nan)
            for i, r in zip(idx_use, res):
                grid[i] = r["grid"]
            np.savez_compressed(J.OUT / "geo_grid.npz", grid=grid, f12=F12, f3=F3, f4=F4, orbit_id=df["orbit_id"].to_numpy(str), set=df["set"].to_numpy(str))
        ds = pd.DataFrame({"set": df["set"][use].values, "orbit_id": df["orbit_id"][use].values,
                           "rho_geo": P["rho_geo"].values[use], "rho_cov": P["rho_cov"].values[use]})
        for key in alt_keys:
            ds[key] = [r[key] for r in res]
        ds.to_csv(J.OUT / "design_sensitivity.csv", index=False, float_format="%.12g")
    i0, j0, l0 = F12.index(0.25), F3.index(0.50), F4.index(1.00)
    assert np.nanmax(np.abs(grid[use][:, i0, j0, l0] / P["rho_geo"].to_numpy()[use] - 1)) < 1e-9
    A["U_cancels_max_rel_diff_rho_geo"] = float(np.max(np.abs(ds["geo_U_set_to_1_tau_hat_kept"] / ds["rho_geo"] - 1)))
    dsens = {}
    for s in ["opened", "R4", "pilot2", "R3", "R2b", "pilot1"]:
        mm = (ds["set"] == s).to_numpy()
        e = {}
        for name, base, alts in [("rho_geo", "rho_geo", ["geo_alt0", "geo_alt1", "geo_alt2"]), ("rho_geo, 512 directions and all phases", "rho_geo", ["geo_512dir_all_phases"]),
                                 ("rho_cov", "rho_cov", ["cov_alt0", "cov_alt1", "cov_alt2"])]:
            dl = np.abs(np.log10(ds.loc[mm, alts].to_numpy() / ds.loc[mm, base].to_numpy()[:, None]))
            e[name] = {"median_abs_dex": float(np.median(dl)), "p95_abs_dex": float(np.percentile(dl, 95)), "max_abs_dex": float(dl.max()),
                       "orbits_above_0.02_dex": int((dl.max(axis=1) > 0.02).sum()), "n": int(mm.sum())}
        dsens[s] = e
    A["design_sensitivity"] = dsens
    md += ["## A1. Design sensitivity of the cloud candidates: other fixed directions", "",
           "abs(log10(radius on another design / radius on the registered design)), three other seeds; `design_sensitivity.csv`.", "",
           "| set | orbits | rho_geo: median / 95 % / largest (dex) | orbits above 0.02 dex | rho_geo with 512 directions and all phases: largest | rho_cov: median / 95 % / largest | orbits above 0.02 dex |", "|---|---|---|---|---|---|---|"]
    for s, e in dsens.items():
        g, g2, cv = e["rho_geo"], e["rho_geo, 512 directions and all phases"], e["rho_cov"]
        md.append(f"| {s} | {g['n']} | {f(g['median_abs_dex'], 4)} / {f(g['p95_abs_dex'], 4)} / {f(g['max_abs_dex'], 3)} | {g['orbits_above_0.02_dex']} | {f(g2['max_abs_dex'], 3)} | "
                  f"{f(cv['median_abs_dex'], 4)} / {f(cv['p95_abs_dex'], 4)} / {f(cv['max_abs_dex'], 3)} | {cv['orbits_above_0.02_dex']} |")
    md += ["", f"U cancels: rho_geo computed with U = 1, tau x U and c / sqrt(U) differs from rho_geo by at most {A['U_cancels_max_rel_diff_rho_geo']:.1e} (relative).", ""]

    # tuned on one set, scored on the others
    tune = {}
    md += ["## A2. rho_geo: the fractions tuned on one set, scored on the others", "",
           "Loss: mean abs(x) over the orbits inside the ladder; grid f12 in " + str(F12) + ", f3 in " + str(F3) + ", f4 in " + str(F4) + ".", "",
           "| tuned on | f12 | f3 | f4 | loss there | median x: " + " / ".join(J.TRANSFER_SETS) + " | sd of medians | pooled half width | pooled 68 % of abs(x) | near, mean of sets | near: " + " / ".join(J.TRANSFER_SETS) + " |",
           "|---|---|---|---|---|---|---|---|---|---|---|"]

    def score_pred(pred):
        t = J.transfer(D, pred)
        st = {s: J.set_stats(D, pred, s) for s in J.TRANSFER_SETS}
        return {"median": {s: st[s]["median"] for s in J.TRANSFER_SETS}, "near": {s: st[s]["near_acc"] for s in J.TRANSFER_SETS},
                "abs_p68": {s: st[s]["abs_p68"] for s in J.TRANSFER_SETS},
                "sd_med": t["sd_med"], "pooled_half_width": t["pooled_half_width"], "pooled_abs_p68": t["pooled_abs_p68"],
                "near_mean": float(np.mean([st[s]["near_acc"] for s in J.TRANSFER_SETS]))}

    def tune_on(sets, fix_f4=None):
        loss = tune_loss(D, grid, sets)
        if fix_f4 is not None:
            mask = np.full(loss.shape, np.inf)
            mask[:, :, F4.index(fix_f4)] = loss[:, :, F4.index(fix_f4)]
            loss = mask
        i, j, l = np.unravel_index(np.argmin(loss), loss.shape)
        return (i, j, l), float(loss[i, j, l])

    configs = [("declared (0.25, 0.5, 1)", None, None)]
    configs += [(s + ", f4 = 1 fixed", [s], 1.0) for s in J.TRANSFER_SETS]
    configs += [(s + ", f4 free", [s], None) for s in J.TRANSFER_SETS]
    configs += [("all but " + s + ", f4 free", [t for t in J.TRANSFER_SETS if t != s], None) for s in J.TRANSFER_SETS]
    configs += [("no fraction (1, 1, 1)", "ones", None)]
    for name, sets, fix in configs:
        if sets is None:
            ijl, loss = (i0, j0, l0), float(tune_loss(D, grid, ["opened"])[i0, j0, l0])
        elif sets == "ones":
            ijl = (F12.index(1.0), F3.index(1.0), F4.index(1.0))
            loss = float(tune_loss(D, grid, ["opened"])[ijl])
        else:
            ijl, loss = tune_on(sets, fix)
        pred = grid[:, ijl[0], ijl[1], ijl[2]]
        sc = score_pred(pred)
        sc.update(f12=F12[ijl[0]], f3=F3[ijl[1]], f4=F4[ijl[2]], loss=loss)
        tune[name] = sc
        md.append(f"| {name} | {sc['f12']} | {sc['f3']} | {sc['f4']} | {f(loss)} | " + " / ".join(f(sc['median'][s], 2, True) for s in J.TRANSFER_SETS)
                  + f" | {f(sc['sd_med'])} | {f(sc['pooled_half_width'])} | {f(sc['pooled_abs_p68'])} | {f(sc['near_mean'])} | " + " / ".join(f(sc['near'][s]) for s in J.TRANSFER_SETS) + " |")
    A["geo_tuning"] = tune
    # held-out scores: tuned on the four others, scored on the held-out set; rho_S2 beside it
    ho = {}
    md += ["", "Held-out reading of the last five rows: fractions tuned on four sets, scored on the fifth; rho_S2 (no tuned number) beside it.", "",
           "| held-out set | f12, f3, f4 | abs(median x): rho_geo tuned on the others / declared rho_geo / rho_S2 | 68 % point of abs(x): the same three | near accuracy: the same three |", "|---|---|---|---|---|"]
    sc_dec = tune["declared (0.25, 0.5, 1)"]
    sc_s2 = score_pred(P["rho_S2"].to_numpy(float))
    for s in J.TRANSFER_SETS:
        sc = tune["all but " + s + ", f4 free"]
        ho[s] = {"f": [sc["f12"], sc["f3"], sc["f4"]], "abs_median": [abs(sc["median"][s]), abs(sc_dec["median"][s]), abs(sc_s2["median"][s])],
                 "abs_p68": [sc["abs_p68"][s], sc_dec["abs_p68"][s], sc_s2["abs_p68"][s]], "near": [sc["near"][s], sc_dec["near"][s], sc_s2["near"][s]]}
        md.append(f"| {s} | {sc['f12']}, {sc['f3']}, {sc['f4']} | " + " / ".join(f(v) for v in ho[s]["abs_median"]) + " | " + " / ".join(f(v) for v in ho[s]["abs_p68"])
                  + " | " + " / ".join(f(v) for v in ho[s]["near"]) + " |")
    A["geo_held_out"] = ho
    A["geo_held_out_means"] = {q: [float(np.mean([ho[s][q][i] for s in J.TRANSFER_SETS])) for i in range(3)] for q in ["abs_median", "abs_p68", "near"]}
    m_ = A["geo_held_out_means"]
    md.append("| mean of the five | | " + " / ".join(f(v) for v in m_["abs_median"]) + " | " + " / ".join(f(v) for v in m_["abs_p68"]) + " | " + " / ".join(f(v) for v in m_["near"]) + " |")
    md.append("")

    # ---------------- C: permutation ---------------------------------------------------------
    rng = np.random.default_rng([J.SEED, 3])
    groups = {g: np.flatnonzero(D.masks[g]) for g in ["opened", "R4", "pilot2", "R3", "R2b_t20"]}
    groups["R2b_rest"] = np.flatnonzero(D.masks["R2b"] & ~D.masks["R2b_t20"])
    perms = []
    for _ in range(a.perms):
        p = np.arange(len(df))
        for g, ix in groups.items():
            p[ix] = rng.permutation(ix)
        perms.append(p)
    scored = np.concatenate(list(groups.values()))
    tasks = [(df.iloc[i], df.iloc[p[i]]) for p in perms for i in scored]
    cache = J.OUT / "perm_cache.npz"
    if a.reuse and cache.exists() and np.array_equal(np.load(cache)["perms"], np.array(perms)):
        out = np.load(cache)["out"]
    else:
        with ProcessPoolExecutor(a.workers) as ex:
            out = list(ex.map(work_perm, tasks, chunksize=16))
        out = np.array(out).reshape(a.perms, len(scored), 2)
        np.savez_compressed(cache, out=out, perms=np.array(perms), scored=scored)
    kap = df["kappa_exact"].to_numpy(float)
    raw_S2 = (df["S2"] * df["U"]).to_numpy(float)
    raw_self = (P["S2self_judge"] * df["U"]).to_numpy(float)
    base = {"rho_S2": P["rho_S2"].to_numpy(float), "rho_self": P["rho_self"].to_numpy(float),
            "rho_geo": P["rho_geo"].to_numpy(float), "rho_cov": P["rho_cov"].to_numpy(float)}
    modes = ["as computed", "twist block exchanged, scored on the conversion block's orbit", "twist block exchanged, scored on the twist block's orbit", "prediction shuffled inside the set"]
    PR = {k: {mname: [] for mname in modes[1:]} for k in base}

    def summarise(pred):
        st = {s: J.set_stats(D, pred, s) for s in J.TRANSFER_SETS}
        t = J.transfer(D, pred)
        return {"spearman": {s: st[s]["spearman_all"] for s in J.TRANSFER_SETS}, "near": {s: st[s]["near_acc"] for s in J.TRANSFER_SETS},
                "half_width": {s: st[s]["half_width"] for s in J.TRANSFER_SETS},
                "sd_med": t["sd_med"], "pooled_half_width": t["pooled_half_width"],
                "near_mean": float(np.mean([st[s]["near_acc"] for s in J.TRANSFER_SETS]))}

    for ip, p in enumerate(perms):
        inv = np.empty_like(p)
        inv[p] = np.arange(len(p))
        mix = {"rho_S2": np.sqrt(raw_S2[p] / (2 * math.pi * kap)), "rho_self": np.sqrt(raw_self[p] / (2 * math.pi * kap))}
        g_ = base["rho_geo"].copy()
        c_ = base["rho_cov"].copy()
        g_[scored] = out[ip, :, 0]
        c_[scored] = out[ip, :, 1]
        mix["rho_geo"], mix["rho_cov"] = g_, c_
        for k in base:
            PR[k][modes[1]].append(summarise(mix[k]))
            PR[k][modes[2]].append(summarise(mix[k][inv]))        # value built with twist of orbit j sits at j
            PR[k][modes[3]].append(summarise(base[k][p]))
    perm_out = {}
    for k in base:
        perm_out[k] = {modes[0]: summarise(base[k])}
        for mname in modes[1:]:
            L_ = PR[k][mname]
            perm_out[k][mname] = {
                "spearman": {s: float(np.mean([e["spearman"][s] for e in L_])) for s in J.TRANSFER_SETS},
                "near": {s: float(np.mean([e["near"][s] for e in L_])) for s in J.TRANSFER_SETS},
                "half_width": {s: float(np.mean([e["half_width"][s] for e in L_])) for s in J.TRANSFER_SETS},
                "sd_med": float(np.mean([e["sd_med"] for e in L_])), "pooled_half_width": float(np.mean([e["pooled_half_width"] for e in L_])),
                "near_mean": float(np.mean([e["near_mean"] for e in L_])),
                "near_mean_sd_over_perms": float(np.std([e["near_mean"] for e in L_]))}
    A["permutation"] = {"n_perms": a.perms, "result": perm_out}
    md += ["## C. Permutation check", "",
           f"{a.perms} permutations inside each set (R2b: inside the orbits with at least 20 turns and inside the others). Means over the permutations.",
           "The twist block is (omega, sigma, tau, K, m); the conversion block is (c_j(phi), w) for the cloud candidates and kappa_exact for rho_S2 and rho_self.", "",
           "| candidate | version | Spearman: " + " / ".join(J.TRANSFER_SETS) + " | near accuracy: " + " / ".join(J.TRANSFER_SETS) + " | near, mean | sd of medians | pooled half width |", "|---|---|---|---|---|---|---|"]
    for k in base:
        for mname in modes:
            e = perm_out[k][mname]
            md.append(f"| `{k}` | {mname} | " + " / ".join(f(e['spearman'][s], 2) for s in J.TRANSFER_SETS) + " | " + " / ".join(f(e['near'][s]) for s in J.TRANSFER_SETS)
                      + f" | {f(e['near_mean'])} | {f(e['sd_med'])} | {f(e['pooled_half_width'])} |")
    md.append("")

    # ---------------- D: single ingredients -----------------------------------------------------
    tau_max = np.max(np.abs(df[["tau_11", "tau_12", "tau_22"]].to_numpy(float)), axis=1)
    ingred = {
        "kappa alone: 1 / sqrt(2 pi kappa_exact)": 1 / np.sqrt(2 * math.pi * kap),
        "U alone: sqrt(U)": np.sqrt(df["U"].to_numpy(float)),
        "twist alone: 1 / sqrt(max abs tau) (raw)": 1 / np.sqrt(tau_max),
        "twist with U: 1 / sqrt(max abs tau x U)": 1 / np.sqrt(tau_max * df["U"].to_numpy(float)),
        "twist and conversion (rho_tw): 1 / sqrt(2 pi kappa max abs tau)": P["rho_tw"].to_numpy(float),
        "S2 without conversion: sqrt(S2 U)": np.sqrt(raw_S2),
        "S2 scale-free without conversion: sqrt(S2)": np.sqrt(df["S2"].to_numpy(float)),
        "distance to resonance alone: sqrt(delta4)": np.sqrt(df["delta4"].to_numpy(float)),
        "rho_S2": base["rho_S2"], "rho_geo": base["rho_geo"],
    }
    ing = {}
    md += ["## D. What single ingredients carry", "",
           "Every row is a radius up to a constant; the constant does not enter the rank correlation, the sd of the medians or the pooled half width.", "",
           "| quantity | Spearman: " + " / ".join(J.TRANSFER_SETS) + " | median x: " + " / ".join(J.TRANSFER_SETS) + " | sd of medians | pooled half width |", "|---|---|---|---|---|"]
    for name, pred in ingred.items():
        st = {s: J.set_stats(D, pred, s) for s in J.TRANSFER_SETS}
        t = J.transfer(D, pred)
        ing[name] = {"spearman": {s: st[s]["spearman_all"] for s in J.TRANSFER_SETS}, "median": {s: st[s]["median"] for s in J.TRANSFER_SETS},
                     "sd_med": t["sd_med"], "pooled_half_width": t["pooled_half_width"]}
        md.append(f"| {name} | " + " / ".join(f(st[s]['spearman_all'], 2) for s in J.TRANSFER_SETS) + " | " + " / ".join(f(st[s]['median'], 2, True) for s in J.TRANSFER_SETS)
                  + f" | {f(t['sd_med'])} | {f(t['pooled_half_width'])} |")
    A["ingredients"] = ing
    md.append("")

    # ---------------- E: selection among the geometry attempt's variants, one set held out ------
    g = pd.read_parquet(GEO / "candidates.parquet")
    variants = ["ray_mean", "first", "first_near", "first_o3", "first_o2", "second", "o2_or_second", "open", "frac", "frac_open",
                "first_beat", "first_prim", "second_prim", "frac_prim", "S2_prim"]
    mg = df[["set", "orbit_id"]].merge(g[["set", "orbit_id"] + variants], on=["set", "orbit_id"], how="left")
    sel = {}
    md += ["## E. The choice among the geometry attempt's 15 stored variants, repeated with one set held out", "",
           "For each held-out set the variant with the smallest (sd of the four remaining medians + pooled half width of the four) is chosen, multiplied by the",
           "one constant that sets the pooled median of the four remaining sets to zero, and scored on the held-out set. rho_S2 (c = 1) beside it.",
           "Values of the variants as stored in `results/105_refine_geometry/candidates.parquet` (four of them recomputed by the judge, step 1).", "",
           "| held-out set | variant chosen without it | constant | median x there: chosen / rho_geo as declared / rho_S2 | 68 % point of abs(x): the same | near accuracy: the same |", "|---|---|---|---|---|---|"]
    for s in J.TRANSFER_SETS:
        rest = [t for t in J.TRANSFER_SETS if t != s]
        best, bv = None, np.inf
        for v in variants:
            t = J.transfer(D, mg[v].to_numpy(float), rest)
            crit = t["sd_med"] + t["pooled_half_width"]
            if crit < bv:
                best, bv, common = v, crit, t["common_median"]
        const = 10 ** common
        pred = mg[best].to_numpy(float) * const
        e = {"chosen": best, "constant": const}
        for nm, pr in [("chosen", pred), ("rho_geo", base["rho_geo"]), ("rho_S2", base["rho_S2"])]:
            st = J.set_stats(D, pr, s)
            e[nm + "_median"], e[nm + "_abs_p68"], e[nm + "_near"] = st["median"], st["abs_p68"], st["near_acc"]
        sel[s] = e
        md.append(f"| {s} | `{best}` | {const:.3f} | {f(e['chosen_median'], 2, True)} / {f(e['rho_geo_median'], 2, True)} / {f(e['rho_S2_median'], 2, True)} | "
                  f"{f(e['chosen_abs_p68'])} / {f(e['rho_geo_abs_p68'])} / {f(e['rho_S2_abs_p68'])} | {f(e['chosen_near'])} / {f(e['rho_geo_near'])} / {f(e['rho_S2_near'])} |")
    sel["means"] = {q: [float(np.mean([sel[s][nm + q] for s in J.TRANSFER_SETS])) for nm in ["chosen", "rho_geo", "rho_S2"]] for q in ["_abs_p68", "_near"]}
    sel["mean_abs_median"] = [float(np.mean([abs(sel[s][nm + "_median"]) for s in J.TRANSFER_SETS])) for nm in ["chosen", "rho_geo", "rho_S2"]]
    md.append("| mean of the five | | | abs: " + " / ".join(f(v) for v in sel["mean_abs_median"]) + " | " + " / ".join(f(v) for v in sel["means"]["_abs_p68"]) + " | " + " / ".join(f(v) for v in sel["means"]["_near"]) + " |")
    A["geometry_selection_held_out"] = sel
    md.append("")

    # ---------------- F: rho_self against rho_S2, and the opened family by margin band ----------
    x2, xs_ = D.x(base["rho_S2"]), D.x(base["rho_self"])
    ch = np.abs(base["rho_self"] / base["rho_S2"] - 1) > 1e-9
    fs = {}
    md += ["## F1. Where rho_self differs from rho_S2", "",
           "| set | orbits changed | of these inside the ladder | closer to the measured radius | farther | median x before | after |", "|---|---|---|---|---|---|---|"]
    for s in ["opened", "R4", "pilot2", "R3", "R2b", "pilot1"]:
        mm = (df["set"] == s).to_numpy() & ch
        ins = mm & ~np.isnan(x2)
        fs[s] = {"changed": int(mm.sum()), "inside": int(ins.sum()), "closer": int((np.abs(xs_[ins]) < np.abs(x2[ins])).sum()),
                 "farther": int((np.abs(xs_[ins]) > np.abs(x2[ins])).sum()),
                 "median_before": float(np.median(x2[ins])) if ins.any() else np.nan, "median_after": float(np.median(xs_[ins])) if ins.any() else np.nan}
        e = fs[s]
        md.append(f"| {s} | {e['changed']} | {e['inside']} | {e['closer']} | {e['farther']} | {f(e['median_before'], 2, True)} | {f(e['median_after'], 2, True)} |")
    A["rho_self_changes"] = fs
    strat = {}
    md += ["", "## F2. The opened family by margin band (st1 nearest the change of linear stability)", "",
           "| band | orbits | inside the ladder | near pairs | near accuracy: rho_S2 / rho_self / rho_cov_c / rho_geo | median x: the same four | half width: the same four |", "|---|---|---|---|---|---|---|"]
    four = {"rho_S2": base["rho_S2"], "rho_self": base["rho_self"], "rho_cov_c": P["rho_cov_c"].to_numpy(float), "rho_geo": base["rho_geo"]}
    for b in ["st1", "st2", "st3", "st4"]:
        mm = ((df["set"] == "opened") & (df["stratum"] == b)).to_numpy()
        e = {"n": int(mm.sum())}
        for k, pr in four.items():
            n, kk = D.orbit_near_counts(pr)
            x = D.x(pr)[mm]
            x = x[~np.isnan(x)]
            e[k] = {"near": float(kk[mm].sum() / n[mm].sum()), "near_pairs": int(n[mm].sum()), "median": float(np.median(x)),
                    "half_width": float((np.percentile(x, 84) - np.percentile(x, 16)) / 2), "n_inside": int(len(x))}
        strat[b] = e
        md.append(f"| {b} | {e['n']} | {e['rho_S2']['n_inside']} | {e['rho_S2']['near_pairs']} | " + " / ".join(f(e[k]['near']) for k in four) + " | "
                  + " / ".join(f(e[k]['median'], 2, True) for k in four) + " | " + " / ".join(f(e[k]['half_width'], 2) for k in four) + " |")
    A["opened_by_margin_band"] = strat
    A["seconds"] = round(time.time() - t0, 1)
    J.dump(A, J.OUT / "attack.json")
    (J.OUT / "attack.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))
    print("seconds", A["seconds"])


if __name__ == "__main__":
    sys.exit(main())

"""Round 4, simulation S1: the order bar T2 (first form) on stand-in families.

STATUS: DEVELOPMENT PHASE of round 4 (27 December 2026); written by an AI research agent (task
label `simulations`). Development data only (the 855 in-scope orbits of rounds 1 to 3 with
forms R and V of experiment 132 and the second code of experiment 136). No list, label or pilot
file of a round-4 family is read; no orbit is integrated.

PREPILOT_LOCK_ROUND4.md, section 11, row S1: "Stand-in families drawn in two stages from the
development sets (P3 7.3), 64 and 48 orbits on a ladder built by 3.4: chance of met, not met,
not decided, for both forms, shuffled radii and C0; the second form on the narrow stand-ins
(`roadmap_case1`, retrograde)".  It may add to a sentence, and move no bar: the clause "within
0.03 of the bar; in simulation S1, sets of this size drawn from stand-in families whose own
difference lay between 0.00 and +0.06 met the bar in {p_lo} to {p_hi} of the samples" (or "no
stand-in family of simulation S1 had a difference this close to the bar"), and "the standard
deviation of the difference in simulation S1 at the size of the set".  The second form of T2 is
not registered in round 4 (LOGBOOK.md entry 27, decision 2); its ratio is reported here and
registers nothing.

Every statistic is formed by the pipeline's module r4_stats.py (form_bars over the five
evaluations of lock section 5, 4.8, with T_own = 1.11 %).

READINGS taken here (REPORT.md of the output folder lists them with their reasons):
  R1  a stand-in family is one development set on its stored ladder (no neighbour is integrated
      for a simulation, so no share exists on another ladder); sets with at least 32 orbits on
      one ladder
  R2  a sample: two-stage draw with replacement (sims_common.two_stage)
  R3  shuffled radii: the five radii of each orbit of the sample are given to another orbit of
      the sample by one permutation (Generator.permutation), the same for the five evaluations
  R4  C0: its difference to itself is 0 in every sample, so it never meets the bar; this is
      formed on every sample and counted
  R6  beside the two-stage samples the forms are also read on plain samples (one draw with
      replacement from the set, generator stream with one further index 1), so that the scatter
      that the first stage adds can be seen; the figures of the clause are those of the
      two-stage samples, as the row S1 words it
  R5  "met the bar" has two countings, both printed: T2 as the pipeline reads it (a sample
      whose radii span fewer than 0.5 decades reads "order could not be tested"), and the
      difference alone (at least +0.03 in all five evaluations, whatever the spread)

Run (about 2 minutes on 4 processes):
  PYTHONDONTWRITEBYTECODE=1 .env/bin/python -B experiments/134_round4_sims/s1_t2_order.py
"""
import argparse
import json
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sims_common as C  # noqa: E402

SEED = [20270104, 134, 1]
N_SAMPLES = 20000
QUOTAS = (64, 48)
MIN_POOL = 32
SET_ORDER = C.R3_SETS + C.DEV_SETS
NARROW = ("D", "H", "devH")        # roadmap_case1 and the retrograde hierarchical family
_SETS = None


def sets():
    global _SETS
    if _SETS is None:
        _SETS = C.stand_in_sets()
    return _SETS


def pool_row(s):
    st = C.stats()
    cv = s.curves
    sp = st.spread_s(cv.rho50, cv.code)
    out = {"set": s.name, "family": s.family, "orbits": s.n, "orbits_on_other_ladders": s.orbits_on_other_ladders,
           "rungs": int(len(s.rungs)), "censored": int((cv.code != 0).sum()), "spread_s": sp["s"],
           "near_pairs": int(cv.n_near.sum())}
    for f in C.FORMS:
        fb = st.form_bars(cv, s.radii[f])
        e = fb["T2"]["evaluations"][0]
        out[f] = {"T1": fb["T1"]["word"], "T2": fb["T2"]["word"], "right_form": e["right_form"], "right_C0": e["right_C0"],
                  "difference": e["difference"], "lowest": fb["T2"]["lowest"], "highest": fb["T2"]["highest"],
                  "difference_in_the_window_0.00_to_0.06": bool(st.t2_clause_window(e["right_form"], e["right_C0"], e["near_pairs"])),
                  "half_width_ratio": fb["T2"]["half_width_ratio"]}
    return out


def run_case(args):
    name, quota, n_samples = args
    st = C.stats()
    s = sets()[name]
    rng = np.random.default_rng(SEED + [SET_ORDER.index(name), quota])
    kinds = [f for f in C.FORMS] + [f + "_shuffled" for f in C.FORMS]
    acc = {k: {"T2": {"met": 0, "not met": 0, "not decided": 0, "could not be tested": 0},
               "T1": {"met": 0, "not met": 0, "not decided": 0, "uninformative": 0},
               "difference_alone": {"met": 0, "not met": 0, "not decided": 0},
               "d": np.zeros(n_samples), "ratio_at_most_0.80": 0, "ratio_read": 0} for k in kinds}
    narrow_samples = 0
    c0_met = 0
    for i in range(n_samples):
        idx = C.two_stage(rng, s.n, quota)
        perm = rng.permutation(quota)
        cv = s.subset_curves(idx)
        sp = st.spread_s(cv.rho50, cv.code)
        narrow_samples += not (sp["s"] is not None and sp["s"] >= st.T2_MIN_SPREAD)
        for f in C.FORMS:
            for kind, radii in ((f, s.radii_of(f, idx)), (f + "_shuffled", [p[idx][perm] for p in s.radii[f]])):
                fb = st.form_bars(cv, radii)
                a = acc[kind]
                a["T2"][fb["T2"]["word"]] += 1
                a["T1"][fb["T1"]["word"]] += 1
                a["difference_alone"][st.decide_over_five([e["met"] for e in fb["T2"]["evaluations"]])] += 1
                a["d"][i] = fb["T2"]["evaluations"][0]["difference"]
                r = fb["T2"]["half_width_ratio"]
                if r is not None:
                    a["ratio_read"] += 1
                    a["ratio_at_most_0.80"] += r <= 0.80
        c0 = st.c0_cut(cv.rungs, cv.yes, cv.near)
        c0_met += st.t2_first_form(int(cv.right(np.full(cv.n, c0["cut"])).sum()), c0["right"], int(cv.n_near.sum()))[1]
    rng_plain = np.random.default_rng(SEED + [SET_ORDER.index(name), quota, 1])
    plain_acc = {f: {"T2": {"met": 0, "not met": 0, "not decided": 0, "could not be tested": 0},
                     "difference_alone": {"met": 0, "not met": 0, "not decided": 0}, "d": np.zeros(n_samples)} for f in C.FORMS}
    for i in range(n_samples):
        idx = C.plain(rng_plain, s.n, quota)
        cv = s.subset_curves(idx)
        for f in C.FORMS:
            fb = st.form_bars(cv, s.radii_of(f, idx))
            plain_acc[f]["T2"][fb["T2"]["word"]] += 1
            plain_acc[f]["difference_alone"][st.decide_over_five([e["met"] for e in fb["T2"]["evaluations"]])] += 1
            plain_acc[f]["d"][i] = fb["T2"]["evaluations"][0]["difference"]
    out = {"set": name, "quota": quota, "samples": n_samples, "generator": SEED + [SET_ORDER.index(name), quota],
           "samples_with_a_spread_below_0.5": int(narrow_samples), "C0_met": int(c0_met), "kinds": {},
           "plain_draws": {f: {"T2": plain_acc[f]["T2"], "difference_alone": plain_acc[f]["difference_alone"],
                               "mean_difference": float(plain_acc[f]["d"].mean()), "sd_of_the_difference": float(plain_acc[f]["d"].std())}
                           for f in C.FORMS}}
    for k in kinds:
        a = acc[k]
        out["kinds"][k] = {"T2": a["T2"], "T1": a["T1"], "difference_alone": a["difference_alone"],
                           "mean_difference": float(a["d"].mean()), "sd_of_the_difference": float(a["d"].std()),
                           "ratio_read": int(a["ratio_read"]), "ratio_at_most_0.80": int(a["ratio_at_most_0.80"])}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(C.OUT / "S1"))
    ap.add_argument("--samples", type=int, default=N_SAMPLES)
    ap.add_argument("--processes", type=int, default=4)
    a = ap.parse_args()
    if a.processes > 4:
        sys.exit("at most 4 processes")
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    st = C.stats()
    S = sets()
    names = [n for n in SET_ORDER if S[n].n >= MIN_POOL]
    left_out = {n: S[n].n for n in SET_ORDER if S[n].n < MIN_POOL}
    pools = {n: pool_row(S[n]) for n in names}
    t0 = time.time()
    with Pool(a.processes) as pool:
        cases = pool.map(run_case, [(n, q, a.samples) for n in names for q in QUOTAS], chunksize=1)
    wall = time.time() - t0

    # ---- the figures of the clause ------------------------------------------------------------
    by_quota = {}
    for q in QUOTAS:
        wide, every = [], []
        sds, sds_plain = [], []
        for c in cases:
            if c["quota"] != q:
                continue
            for f in C.FORMS:
                p = pools[c["set"]][f]
                k = c["kinds"][f]
                tested = pools[c["set"]]["spread_s"] is not None and pools[c["set"]]["spread_s"] >= st.T2_MIN_SPREAD
                if tested:
                    sds.append(k["sd_of_the_difference"])
                    sds_plain.append(c["plain_draws"][f]["sd_of_the_difference"])
                if p["difference_in_the_window_0.00_to_0.06"]:
                    row = {"set": c["set"], "form": f, "own_difference": p["difference"], "own_spread": pools[c["set"]]["spread_s"],
                           "T2_met": k["T2"]["met"] / c["samples"], "difference_alone_met": k["difference_alone"]["met"] / c["samples"],
                           "sd": k["sd_of_the_difference"]}
                    every.append(row)
                    if tested:
                        wide.append(row)
        by_quota[str(q)] = {
            "reading_i_stand_ins_on_which_T2_is_read": {
                "stand_ins": wide,
                "p_lo": min((r["T2_met"] for r in wide), default=None), "p_hi": max((r["T2_met"] for r in wide), default=None)},
            "reading_ii_every_stand_in_in_the_window_difference_alone": {
                "stand_ins": every,
                "p_lo": min((r["difference_alone_met"] for r in every), default=None),
                "p_hi": max((r["difference_alone_met"] for r in every), default=None)},
            "sd_over_the_stand_ins_with_a_spread_of_at_least_0.5": {
                "cases": len(sds), "lowest": min(sds), "median": float(np.median(sds)), "highest": max(sds)},
            "sd_with_plain_draws_same_cases": {
                "cases": len(sds_plain), "lowest": min(sds_plain), "median": float(np.median(sds_plain)), "highest": max(sds_plain)}}
    proposed = {"by_quota": {q: {"p_lo": v["reading_i_stand_ins_on_which_T2_is_read"]["p_lo"],
                                 "p_hi": v["reading_i_stand_ins_on_which_T2_is_read"]["p_hi"],
                                 "sd": v["sd_over_the_stand_ins_with_a_spread_of_at_least_0.5"]["median"]}
                             for q, v in by_quota.items()},
                "text": "simulation S1 (results/134_round4_sims/S1/s1_summary.json): p_lo and p_hi by reading (i), sd the median over the "
                        "stand-in sets with a spread of at least 0.5 decades and both forms; REPORT.md of that folder gives the other reading"}
    js = {"simulation": "S1", "samples_per_case": a.samples, "quotas": list(QUOTAS), "T_own": C.T_OWN,
          "stand_in_sets": pools, "sets_left_out_fewer_than_32_orbits_on_one_ladder": left_out, "cases": cases,
          "clause": by_quota, "proposed_config_simulation_figures_S1": proposed,
          "sha256_data": {str(p.relative_to(C.ROOT)): C.sha(p) for p in (C.DEV_TABLE, C.SECOND_TABLE)}}
    (out / "s1_summary.json").write_text(json.dumps(js, indent=1) + "\n")

    # ---- tables -------------------------------------------------------------------------------
    def sh(n, tot):
        return f"{n / tot:.3f}"

    md = ["# Simulation S1: the order bar T2 (first form) on stand-in families", "",
          "Written by `experiments/134_round4_sims/s1_t2_order.py`. Development data only; hindsight; no verdict attaches to any number.", "",
          "## The stand-in sets (all their orbits, evaluation 1)", "",
          C.table(["Set", "Family", "Orbits", "Rungs", "Spread s (decades)", "Near pairs", "Form R: difference to C0", "in the window 0.00 to +0.06",
                   "Form V: difference to C0", "in the window", "Ratio of half widths R / V (second form, not registered)"],
                  [[n, p["family"], p["orbits"], p["rungs"], f"{p['spread_s']:.3f}", p["near_pairs"], f"{p['R']['difference']:+.4f}",
                    "yes" if p["R"]["difference_in_the_window_0.00_to_0.06"] else "no", f"{p['V']['difference']:+.4f}",
                    "yes" if p["V"]["difference_in_the_window_0.00_to_0.06"] else "no",
                    f"{p['R']['half_width_ratio']:.2f} / {p['V']['half_width_ratio']:.2f}"] for n, p in pools.items()]), "",
          "Left out (fewer than 32 orbits on one ladder): " + (", ".join(f"{k} ({v})" for k, v in left_out.items()) or "none") + ".", ""]
    for q in QUOTAS:
        md += [f"## {q} orbits: T2 as the pipeline reads it, {a.samples:,} two-stage samples per set", "",
               "Shares of the samples: met / not met / not decided within the recomputation tolerance / order could not be tested.", "",
               C.table(["Set", "Samples with s below 0.5", "Form R", "Form V", "Form R, radii shuffled", "Form V, radii shuffled", "C0 met"],
                       [[c["set"], sh(c["samples_with_a_spread_below_0.5"], c["samples"])]
                        + [" / ".join(sh(c["kinds"][k]["T2"][w], c["samples"]) for w in ("met", "not met", "not decided", "could not be tested"))
                           for k in ("R", "V", "R_shuffled", "V_shuffled")] + [sh(c["C0_met"], c["samples"])]
                        for c in cases if c["quota"] == q]), "",
               f"## {q} orbits: the difference alone (at least +0.03 in all five evaluations / in none / in some), and its scatter", "",
               C.table(["Set", "Form R: met / not met / not decided", "mean", "standard deviation", "Form V: met / not met / not decided", "mean",
                        "standard deviation", "R shuffled: met", "V shuffled: met"],
                       [[c["set"]] + [x for f in C.FORMS for x in
                                      (" / ".join(sh(c["kinds"][f]["difference_alone"][w], c["samples"]) for w in ("met", "not met", "not decided")),
                                       f"{c['kinds'][f]['mean_difference']:+.4f}", f"{c['kinds'][f]['sd_of_the_difference']:.4f}")]
                        + [sh(c["kinds"][f + "_shuffled"]["difference_alone"]["met"], c["samples"]) for f in C.FORMS]
                        for c in cases if c["quota"] == q]), ""]
    for q in QUOTAS:
        md += [f"## {q} orbits: plain samples (one draw with replacement from the set), for comparison", "",
               "T2 as the pipeline reads it: met / not met / not decided / order could not be tested; then the difference of evaluation 1.", "",
               C.table(["Set", "Form R", "mean", "standard deviation", "Form V", "mean", "standard deviation"],
                       [[c["set"]] + [x for f in C.FORMS for x in
                                      (" / ".join(sh(c["plain_draws"][f]["T2"][w], c["samples"]) for w in ("met", "not met", "not decided", "could not be tested")),
                                       f"{c['plain_draws'][f]['mean_difference']:+.4f}", f"{c['plain_draws'][f]['sd_of_the_difference']:.4f}")]
                        for c in cases if c["quota"] == q]), ""]
    md += ["## The second form on the narrow stand-ins (not registered in round 4; reported, it registers nothing)", "",
           "Share of the samples in which the ratio of the half width of x to that of log10 rho_50 (evaluation 1) was at most 0.80.", "",
           C.table(["Set", "Orbits per sample", "Form R", "Form V", "Form R, radii shuffled", "Form V, radii shuffled"],
                   [[c["set"], c["quota"]] + [sh(c["kinds"][k]["ratio_at_most_0.80"], max(c["kinds"][k]["ratio_read"], 1))
                                               for k in ("R", "V", "R_shuffled", "V_shuffled")]
                    for c in cases if c["set"] in NARROW]), "",
           "## The figures of the clause", ""]
    for q in QUOTAS:
        v = by_quota[str(q)]
        r1, r2, sd = v["reading_i_stand_ins_on_which_T2_is_read"], v["reading_ii_every_stand_in_in_the_window_difference_alone"], v["sd_over_the_stand_ins_with_a_spread_of_at_least_0.5"]
        md += [f"**{q} orbits.** Reading (i), stand-in sets on which T2 is read (spread at least 0.5) with an own difference in the window: "
               + ("; ".join(f"{r['set']} form {r['form']} (own difference {r['own_difference']:+.4f}): met in {r['T2_met']:.3f}" for r in r1["stand_ins"]) or "none")
               + (f". p_lo = {r1['p_lo']:.3f}, p_hi = {r1['p_hi']:.3f}." if r1["stand_ins"] else "."),
               "Reading (ii), every stand-in set with an own difference in the window, the difference alone: "
               + ("; ".join(f"{r['set']} form {r['form']} ({r['own_difference']:+.4f}; s = {r['own_spread']:.2f}): {r['difference_alone_met']:.3f}" for r in r2["stand_ins"]) or "none")
               + (f". p_lo = {r2['p_lo']:.3f}, p_hi = {r2['p_hi']:.3f}." if r2["stand_ins"] else "."),
               f"Standard deviation of the difference (evaluation 1) over the {sd['cases']} cases (stand-in sets with a spread of at least 0.5, both forms): "
               f"lowest {sd['lowest']:.4f}, median {sd['median']:.4f}, highest {sd['highest']:.4f}. With plain draws, same cases: "
               f"lowest {v['sd_with_plain_draws_same_cases']['lowest']:.4f}, median {v['sd_with_plain_draws_same_cases']['median']:.4f}, "
               f"highest {v['sd_with_plain_draws_same_cases']['highest']:.4f}.", ""]
    (out / "s1_tables.md").write_text("\n".join(md))
    sums = C.write_sums(out, ["s1_summary.json", "s1_tables.md"])
    (out / "s1_run_log.json").write_text(json.dumps({"wall_seconds": round(wall, 1), "ended_utc": time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime()),
                                                       "r4_stats_version": st.VERSION, "sha256_r4_stats_when_loaded": C.stats_sha_when_loaded(),
                                                       "sha256_script": C.sha(__file__), "sha256_sims_common": C.sha(Path(__file__).parent / "sims_common.py"),
                                                       "numpy": np.__version__, "sha256_outputs": sums}, indent=1) + "\n")
    print("\n".join(md))
    print(json.dumps(sums, indent=1))


if __name__ == "__main__":
    main()

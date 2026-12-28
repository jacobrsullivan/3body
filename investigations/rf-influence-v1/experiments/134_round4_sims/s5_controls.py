"""Round 4, simulation S5: the control check on 32 Lagrange orbits and bar C on 32 prograde orbits.

STATUS: DEVELOPMENT PHASE of round 4 (27 December 2026); written by an AI research agent (task
label `simulations`). Development data only (Lagrange orbits of round-3 set L and of the
development set devL; prograde hierarchical orbits of round-3 set U; forms R and V of experiment
132; second code of experiment 136). No list, label or pilot file of a round-4 family is read.

PREPILOT_LOCK_ROUND4.md, section 11, row S5: "The control check on 32 Lagrange orbits and bar C
on 32 prograde orbits, two-stage draws | K, C | the chance that a control is missed by sampling
alone | if that chance exceeds 0.10 for K, or C is met in fewer than 0.80 of the draws at its
development difference, the 'not as expected' or 'not met' sentence carries the figure with
'registered before the test; it says nothing about the cause of the miss observed'. Stated limit
(ST-14; PL-37): the development difference of C was read on the orbits on which form V was
chosen, so the chance that S5 gives 'at its development difference' is an upper figure".

The statistics are those of r4_stats.py: control_k (the median of x over the orbits with a
radius inside the ladder, abs at most 0.20) and bar_c (share of near pairs right of form V
minus that of form R, at least +0.03), each over the five evaluations of lock section 5 (4.8)
by decide_over_five.

READINGS taken here (REPORT.md lists them with their reasons):
  R1  K: the pool is the 119 Lagrange development orbits (set L, 64; devL, 55), each with the
      rungs it was measured on; the two sets are also drawn from apart
  R2  "the chance that a control is missed" for K: the share of samples in which the word of a
      form is "control not as expected". It is given per form and for "at least one form"; the
      rule of the row is applied to the largest of these three figures. "Not decided" is
      counted apart
  R3  C: the pool is set U of round 3 (64 orbits), the only development set of the prograde
      family; "at its development difference" is read as: drawn from that set, whose own
      difference is the development value +0.099
  R4  a sample: 32 orbits, two-stage draw with replacement; plain draws beside it

Run (under 1 minute):
  PYTHONDONTWRITEBYTECODE=1 .env/bin/python -B experiments/134_round4_sims/s5_controls.py
"""
import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sims_common as C  # noqa: E402

SEED = [20270104, 134, 5]
N_SAMPLES = 20000
N_ORBITS = 32
K_LIMIT = 0.10
C_LIMIT = 0.80
WORDS = {"met": "as expected", "not met": "not as expected", "not decided": "not decided"}


class LagrangePool:
    """Lagrange development orbits, each with the lowest and the top rung it was measured on."""

    def __init__(self, records):
        st = C.stats()
        self.n = len(records)
        self.rho50 = np.array([r["rho50"] for r in records])
        self.code = np.array([r["code"] for r in records], int)
        self.lowest = np.array([r["lowest_rung"] for r in records])
        self.top = np.array([r["top_rung"] for r in records])
        self.radii = {f: st.evaluation_radii([r["P_" + f] for r in records], [r[f"P_{f}_second"] for r in records],
                                             [r[f"P_{f}_cloud2"] for r in records], np.zeros(self.n), C.T_OWN) for f in C.FORMS}

    def control(self, form, idx):
        """(word of the control check of the form, median x of evaluation 1) on the orbits idx."""
        st = C.stats()
        met, med = [], None
        for k, p in enumerate(self.radii[form]):
            ok = st.has_radius(p[idx])
            five, _, _ = st.five_percent_rule(int((~ok).sum()), len(idx))
            xb = st.x_and_bounds(self.rho50[idx], self.code[idx], p[idx], self.lowest[idx], self.top[idx])
            m, good = st.control_k(xb["x"], five)
            met.append(good)
            if k == 0:
                med = m
        return st.decide_over_five(met), med


def bar_c_word(s, idx):
    """(word of bar C, difference of evaluation 1) on the orbits idx of the stand-in set s."""
    st = C.stats()
    cv = s.subset_curves(idx)
    n_near = int(cv.n_near.sum())
    met, d1 = [], None
    for k in range(5):
        d, good = st.bar_c(int(cv.right(s.radii["V"][k][idx]).sum()), int(cv.right(s.radii["R"][k][idx]).sum()), n_near)
        met.append(good)
        if k == 0:
            d1 = d
    return st.decide_over_five(met), d1


def simulate_k(pool, rng, n_samples, draw):
    cnt = {f: {"as expected": 0, "not as expected": 0, "not decided": 0} for f in C.FORMS}
    either_missed = either_not_expected = 0
    med = {f: np.zeros(n_samples) for f in C.FORMS}
    for i in range(n_samples):
        idx = draw(rng, pool.n, N_ORBITS)
        w = {}
        for f in C.FORMS:
            word, m = pool.control(f, idx)
            w[f] = WORDS[word]
            cnt[f][w[f]] += 1
            med[f][i] = m
        either_missed += any(v == "not as expected" for v in w.values())
        either_not_expected += any(v != "as expected" for v in w.values())
    return {"samples": n_samples, "words": cnt, "not_as_expected_for_at_least_one_form": int(either_missed),
            "not_as_expected_or_not_decided_for_at_least_one_form": int(either_not_expected),
            "median_x": {f: {"mean": float(med[f].mean()), "sd": float(med[f].std()), "lowest": float(med[f].min()), "highest": float(med[f].max())} for f in C.FORMS}}


def simulate_c(s, rng, n_samples, draw):
    cnt = {"met": 0, "not met": 0, "not decided": 0}
    d = np.zeros(n_samples)
    for i in range(n_samples):
        idx = draw(rng, s.n, N_ORBITS)
        word, d[i] = bar_c_word(s, idx)
        cnt[word] += 1
    return {"samples": n_samples, "words": cnt, "difference": {"mean": float(d.mean()), "sd": float(d.std())}}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(C.OUT / "S5"))
    ap.add_argument("--samples", type=int, default=N_SAMPLES)
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    st = C.stats()
    t0 = time.time()
    S = C.stand_in_sets(["L", "devL", "U"])
    pools = {"L and devL": S["L"].all_records + S["devL"].all_records, "L": S["L"].all_records, "devL": S["devL"].all_records}
    K = {}
    for pi, (name, recs) in enumerate(pools.items()):
        pool = LagrangePool(recs)
        full = {f: pool.control(f, np.arange(pool.n)) for f in C.FORMS}
        K[name] = {"orbits": pool.n, "censored": int((pool.code != 0).sum()),
                   "all_orbits": {f: {"word": WORDS[full[f][0]], "median_x": full[f][1]} for f in C.FORMS},
                   "two_stage": simulate_k(pool, np.random.default_rng(SEED + [0, pi, 0]), a.samples, C.two_stage),
                   "plain": simulate_k(pool, np.random.default_rng(SEED + [0, pi, 1]), a.samples, C.plain)}
    u = S["U"]
    full_c = bar_c_word(u, np.arange(u.n))
    Cb = {"orbits": u.n, "all_orbits": {"word": full_c[0], "difference": full_c[1]},
          "two_stage": simulate_c(u, np.random.default_rng(SEED + [1, 0, 0]), a.samples, C.two_stage),
          "plain": simulate_c(u, np.random.default_rng(SEED + [1, 0, 1]), a.samples, C.plain)}
    wall = time.time() - t0

    # ---- the rule of the row ----------------------------------------------------------------
    main_k = K["L and devL"]["two_stage"]
    k_fig = {"form_R": main_k["words"]["R"]["not as expected"] / a.samples, "form_V": main_k["words"]["V"]["not as expected"] / a.samples,
             "at_least_one_form": main_k["not_as_expected_for_at_least_one_form"] / a.samples}
    k_all = [K[n][d]["not_as_expected_or_not_decided_for_at_least_one_form"] / a.samples for n in K for d in ("two_stage", "plain")]
    k_carries = max(k_fig.values()) > K_LIMIT
    c_met = Cb["two_stage"]["words"]["met"] / a.samples
    c_carries = c_met < C_LIMIT
    tail = "registered before the test; it says nothing about the cause of the miss observed"
    clause_k = (f"In simulation S5, sets of 32 orbits drawn in two stages from the Lagrange development orbits gave \"control not as expected\" in "
                f"{k_fig['form_R']:.2f} of the samples for form R and in {k_fig['form_V']:.2f} for form V ({tail}).") if k_carries else None
    clause_c = (f"In simulation S5, sets of 32 orbits drawn in two stages from set U of round 3, whose own difference is the development value "
                f"{Cb['all_orbits']['difference']:+.3f}, met bar C in {c_met:.2f} of the samples ({tail}).") if c_carries else None
    js = {"simulation": "S5", "samples_per_case": a.samples, "orbits_per_sample": N_ORBITS, "T_own": C.T_OWN, "K": K, "C": Cb,
          "rule": {"K": {"chance_not_as_expected_two_stage_L_and_devL": k_fig, "limit": K_LIMIT, "exceeds_the_limit": bool(k_carries),
                         "largest_share_not_as_expected_or_not_decided_over_every_pool_and_draw": max(k_all)},
                   "C": {"share_met_two_stage_set_U": c_met, "limit": C_LIMIT, "below_the_limit": bool(c_carries),
                         "share_met_plain_set_U": Cb["plain"]["words"]["met"] / a.samples}},
          "proposed_config_simulation_figures_S5": {
              "clause_K": clause_k, "clause_C": clause_c,
              "text": "simulation S5 (results/134_round4_sims/S5/s5_summary.json): a clause is null when the rule of lock section 11, row S5, does not call for it; "
                      "the words of a clause, other than the quoted tail, are proposed by the simulations agent and are not fixed by the lock"},
          "sha256_data": {str(p.relative_to(C.ROOT)): C.sha(p) for p in (C.DEV_TABLE, C.SECOND_TABLE)}}
    (out / "s5_summary.json").write_text(json.dumps(js, indent=1) + "\n")

    def sh(n):
        return f"{n / a.samples:.4f}"

    md = ["# Simulation S5: the control check on 32 Lagrange orbits and bar C on 32 prograde orbits", "",
          "Written by `experiments/134_round4_sims/s5_controls.py`. Development data only; hindsight; no verdict attaches to any number.", "",
          f"## The control check (abs(median x) at most 0.20, each form, five evaluations), {a.samples:,} samples of 32 orbits", "",
          C.table(["Pool", "Orbits (censored)", "All orbits: median x, R / V", "Draw", "Form R: as expected / not as expected / not decided",
                   "Form V: as expected / not as expected / not decided", "Not as expected for at least one form", "Not as expected or not decided for at least one form",
                   "Median x of the samples, R: mean (sd)", "V: mean (sd)"],
                  [[n, f"{k['orbits']} ({k['censored']})", f"{k['all_orbits']['R']['median_x']:+.3f} / {k['all_orbits']['V']['median_x']:+.3f}", d.replace("_", "-")]
                   + [" / ".join(sh(k[d]["words"][f][w]) for w in ("as expected", "not as expected", "not decided")) for f in C.FORMS]
                   + [sh(k[d]["not_as_expected_for_at_least_one_form"]), sh(k[d]["not_as_expected_or_not_decided_for_at_least_one_form"])]
                   + [f"{k[d]['median_x'][f]['mean']:+.3f} ({k[d]['median_x'][f]['sd']:.3f})" for f in C.FORMS]
                   for n, k in K.items() for d in ("two_stage", "plain")]), "",
          f"## Bar C (share right of form V minus that of form R at least +0.03, five evaluations), {a.samples:,} samples of 32 orbits of set U", "",
          f"All 64 orbits: difference {Cb['all_orbits']['difference']:+.4f}, bar C {Cb['all_orbits']['word']}.", "",
          C.table(["Draw", "met / not met / not decided", "Difference of the samples: mean (sd)"],
                  [[d.replace("_", "-"), " / ".join(sh(Cb[d]["words"][w]) for w in ("met", "not met", "not decided")),
                    f"{Cb[d]['difference']['mean']:+.4f} ({Cb[d]['difference']['sd']:.4f})"] for d in ("two_stage", "plain")]), "",
          "## The rule of row S5", "",
          f"- K: chance of \"control not as expected\" by sampling alone (two-stage draws from the 119 Lagrange development orbits): form R {k_fig['form_R']:.4f}, "
          f"form V {k_fig['form_V']:.4f}, at least one form {k_fig['at_least_one_form']:.4f}; limit 0.10. "
          + ("**Above the limit: the 'not as expected' sentence carries the figure.**" if k_carries else "**Not above the limit: the 'not as expected' sentence carries no figure of S5.**"),
          f"- C: met in {c_met:.4f} of the two-stage draws from set U (its own difference is the development value {Cb['all_orbits']['difference']:+.3f}); limit 0.80. "
          + ("**Below the limit: the 'not met' sentence carries the figure.**" if c_carries else "**Not below the limit: the 'not met' sentence carries no figure of S5.**"), "",
          "Proposed clause for K: " + (f"\"{clause_k}\"" if clause_k else "none (null)") + ".", "",
          "Proposed clause for C: " + (f"\"{clause_c}\"" if clause_c else "none (null)") + ".", ""]
    (out / "s5_tables.md").write_text("\n".join(md))
    sums = C.write_sums(out, ["s5_summary.json", "s5_tables.md"])
    (out / "s5_run_log.json").write_text(json.dumps({"wall_seconds": round(wall, 1), "ended_utc": time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime()),
                                                       "r4_stats_version": st.VERSION, "sha256_r4_stats_when_loaded": C.stats_sha_when_loaded(),
                                                       "sha256_script": C.sha(__file__), "sha256_sims_common": C.sha(Path(__file__).parent / "sims_common.py"),
                                                       "numpy": np.__version__, "sha256_outputs": sums}, indent=1) + "\n")
    print("\n".join(md))
    print(json.dumps(sums, indent=1))


if __name__ == "__main__":
    main()

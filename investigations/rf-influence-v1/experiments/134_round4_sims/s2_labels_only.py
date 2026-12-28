"""Round 4, simulation S2: T1 and T2 for rules that read only the labels of a family.

STATUS: DEVELOPMENT PHASE of round 4 (27 December 2026); written by an AI research agent (task
label `simulations`). Development data only (in-scope orbits of rounds 1 to 3 with their
stored labels and share curves). No list, label or pilot file of a round-4 family is read; no
orbit is integrated. The rules made here are simulation objects: none is a registered form,
and none is the "label rule fitted on pilot orbits" of lock section 5 (4.6).

PREPILOT_LOCK_ROUND4.md, section 11, row S2: "T2 for a monotone function of one label and for a
label rule fitted on another sample | T2 | what 'size and order' can be reached by | a fixed
clause with that share in every 'size and order' sentence".  Section 5 (4.3), stated in
advance: "a quantity that follows the governing label of a family can meet T2".

A form has the word "size and order" (or "met in full") when T1 and T2 are met; here "reached"
means: T1 met and T2 met, read by r4_stats.form_bars.

The rules (each gives one radius per orbit from the labels of the orbit alone):
  monotone, other sample   an isotonic least-squares fit (pool adjacent violators) of log10
                           rho_50 on ONE label, made on the other development sample of the
                           family; direction = sign of the rank correlation on that sample;
                           between fitted points linear in the label, constant beyond the ends
  monotone, same orbits    the same fit made on the scored set itself: no rule fixed in advance
                           can do this; it is the most that a monotone function of the label
                           reaches on these orbits and is printed as an upper figure
  linear, other sample     least squares of log10 rho_50 on the standardised labels of the
                           other sample (intercept and linear terms)
  quadratic, other sample  the same with all terms of degree at most 2 (the terms of rule Q)
The fits use the orbits with a radius inside the ladder. Standardising, the design and the
solve are those of r4_stats (standardise, t3_design, rule_q_predict).

READINGS taken here (REPORT.md lists them with their reasons):
  R1  families with two development samples: opened (A, devA), roadmap_case2 (C2, devC2),
      roadmap_case1 (D, devD), Lagrange (L, devL), retrograde hierarchical (H, devH); labels:
      the two mass ratios (log10 m1, log10 m2; m3 = 1) for the first three, (beta, log10 q, e)
      for Lagrange, (q_in, q_out, log10 X) for the hierarchical family. Set U has no other
      sample: only "monotone, same orbits" is formed for it
  R2  a sample: 64 or 48 orbits of the scored set, two-stage draw; the rule stays as fitted
  R3  a rule of labels has no second code and no second cloud: evaluations 2 and 5 repeat
      evaluation 1; evaluations 3 and 4 are the radius times 1 - T_own and 1 + T_own
  R4  the figure of the clause: over the scored sets whose radii span at least 0.5 decades and
      the rules fitted on another sample, the lowest and the highest share of samples that
      reached T1 met and T2 met

Run (about 2 minutes on 4 processes):
  PYTHONDONTWRITEBYTECODE=1 .env/bin/python -B experiments/134_round4_sims/s2_labels_only.py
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

SEED = [20270104, 134, 2]
N_SAMPLES = 10000
QUOTAS = (64, 48)
MASS = [("m1", "log10"), ("m2", "log10")]
LAG = [("beta", "id"), ("q", "log10"), ("e", "id")]
HIER = [("q_in", "id"), ("q_out", "id"), ("X", "log10")]
# scored set: (other sample, labels)
PAIRS = {"A": ("devA", MASS), "devA": ("A", MASS), "C2": ("devC2", MASS), "devC2": ("C2", MASS), "D": ("devD", MASS),
         "L": ("devL", LAG), "devL": ("L", LAG), "H": ("devH", HIER), "devH": ("H", HIER), "U": (None, HIER)}
ORDER = list(PAIRS)
_SETS = None


def sets():
    global _SETS
    if _SETS is None:
        _SETS = C.stand_in_sets()
    return _SETS


def labels_of(records, labels):
    st = C.stats()
    return np.stack([st.transform([r[c] for r in records], how) for c, how in labels], axis=1)


def isotonic(x, y):
    """Isotonic (non-decreasing) least-squares fit of y on x by pooling adjacent violators.
    Returns the sorted distinct x and the fitted values there."""
    o = np.argsort(x, kind="stable")
    xs, ys = np.asarray(x, float)[o], np.asarray(y, float)[o]
    ux, inv = np.unique(xs, return_inverse=True)
    w = np.bincount(inv).astype(float)
    v = np.bincount(inv, weights=ys) / w
    blocks = [[v[i], w[i], 1] for i in range(len(ux))]
    out = []
    for b in blocks:
        out.append(b)
        while len(out) > 1 and out[-2][0] > out[-1][0]:
            b2, b1 = out.pop(), out.pop()
            ww = b1[1] + b2[1]
            out.append([(b1[0] * b1[1] + b2[0] * b2[1]) / ww, ww, b1[2] + b2[2]])
    fit = np.concatenate([[b[0]] * b[2] for b in out])
    return ux, fit


def monotone_rule(x_fit, y_fit, x_target):
    st = C.stats()
    rho = st.spearman(x_fit, y_fit)
    sign = -1.0 if (rho is not None and rho < 0) else 1.0
    ux, fit = isotonic(sign * np.asarray(x_fit, float), y_fit)
    return 10.0 ** np.interp(sign * np.asarray(x_target, float), ux, fit), (rho if rho is not None else float("nan"))


def label_rule(lab_fit, y_fit, lab_target, design):
    """Least squares on the standardised labels of the fit sample, by the pipeline's functions."""
    st = C.stats()
    L = np.vstack([lab_fit, lab_target])
    n = len(lab_fit)
    z = st.standardise(L, np.arange(n))
    if design == "linear":
        A = st.t3_design(z, "linear_class_signs", classes=np.zeros(len(L)), class_levels=[], signs=np.zeros((len(L), 0)))
    else:
        A = st.t3_design(z, "quadratic")
    out = np.full(len(lab_target), np.nan)
    for k in range(len(lab_target)):
        p, why = st.rule_q_predict(A[:n], y_fit, A[n + k])
        if p is None:
            return None, why
        out[k] = 10.0 ** p
    return out, None


def rules_for(name):
    """{rule name: (radii for the orbits of the scored set, note)}"""
    S = sets()
    s = S[name]
    other, labels = PAIRS[name]
    kept = [r for r in s.all_records if r["key"] in set(s.keys)]
    kept.sort(key=lambda r: s.keys.index(r["key"]))
    lab_t = labels_of(kept, labels)
    y_t = np.log10(s.rho50)
    in_t = s.code == 0
    out = {}
    lname = [c if how == "id" else f"log10 {c}" for c, how in labels]
    for j, ln in enumerate(lname):
        p, rho = monotone_rule(lab_t[in_t, j], y_t[in_t], lab_t[:, j])
        out[f"monotone in {ln}, same orbits"] = (p, f"rank correlation {rho:+.2f}")
    if other is not None:
        recs = [r for r in S[other].all_records if r["code"] == 0]
        lab_f = labels_of(recs, labels)
        y_f = np.log10(np.array([r["rho50"] for r in recs]))
        for j, ln in enumerate(lname):
            p, rho = monotone_rule(lab_f[:, j], y_f, lab_t[:, j])
            out[f"monotone in {ln}, other sample"] = (p, f"rank correlation on the other sample {rho:+.2f}")
        for design in ("linear", "quadratic"):
            p, why = label_rule(lab_f, y_f, lab_t, design)
            if p is not None:
                out[f"{design} in the labels, other sample"] = (p, f"fitted on {len(recs)} orbits of {other}")
    return out


def run_case(args):
    name, quota, n_samples = args
    st = C.stats()
    s = sets()[name]
    rules = rules_for(name)
    rng = np.random.default_rng(SEED + [ORDER.index(name), quota])
    acc = {r: {"reached": 0, "T1_samples": {"met": 0, "not met": 0, "not decided": 0, "uninformative": 0},
               "T2_samples": {"met": 0, "not met": 0, "not decided": 0, "could not be tested": 0}} for r in rules}
    for _ in range(n_samples):
        idx = C.two_stage(rng, s.n, quota)
        cv = s.subset_curves(idx)
        for r, (p, _) in rules.items():
            q = p[idx]
            fb = st.form_bars(cv, [q, q, q * (1 - C.T_OWN), q * (1 + C.T_OWN), q])
            acc[r]["T1_samples"][fb["T1"]["word"]] += 1
            acc[r]["T2_samples"][fb["T2"]["word"]] += 1
            acc[r]["reached"] += fb["T1"]["word"] == "met" and fb["T2"]["word"] == "met"
    full = {}
    for r, (p, note) in rules.items():
        fb = st.form_bars(s.curves, [p, p, p * (1 - C.T_OWN), p * (1 + C.T_OWN), p])
        e = fb["T2"]["evaluations"][0]
        full[r] = {"note": note, "T1": fb["T1"]["word"], "median_x_low": fb["T1"]["evaluations"][0]["m_low"], "T2": fb["T2"]["word"],
                   "difference_to_C0": e["difference"]}
    sp = st.spread_s(s.curves.rho50, s.curves.code)["s"]
    return {"set": name, "family": s.family, "other_sample": PAIRS[name][0], "orbits": s.n, "spread_s": sp, "quota": quota, "samples": n_samples,
            "generator": SEED + [ORDER.index(name), quota], "rules": {r: {**full[r], **acc[r]} for r in rules}}


def write_tables(cases, fig, clause, out, a):
    md = ["# Simulation S2: T1 and T2 for rules that read only the labels of a family", "",
          "Written by `experiments/134_round4_sims/s2_labels_only.py`. Development data only; hindsight; no verdict attaches to any number. "
          "\"Reached\": T1 met and T2 met, the two bars behind the word \"size and order\". The rules are simulation objects; none is a registered form.", ""]
    for q in QUOTAS:
        f = fig[str(q)]
        o = f["rules_fitted_on_another_sample"]
        u = f["monotone_fitted_on_the_same_orbits_upper_figure"]
        md += [f"## {q} orbits, {a.samples:,} two-stage samples per scored set", "",
               C.table(["Scored set (family; spread s)", "Rule", "Note", "Samples: T1 met", "T2 met / not met / not decided / could not be tested",
                        "Reached (T1 met and T2 met)"],
                       [[f"{c['set']} ({c['family']}; {c['spread_s']:.2f})", r, v["note"], f"{v['T1_samples']['met'] / c['samples']:.3f}",
                         " / ".join(f"{v['T2_samples'][w] / c['samples']:.3f}" for w in ("met", "not met", "not decided", "could not be tested")),
                         f"{v['reached'] / c['samples']:.3f}"] for c in cases if c["quota"] == q for r, v in c["rules"].items()]), "",
               f"Rules fitted on another sample, scored sets with a spread of at least 0.5 decades ({o['cases']} cases): lowest share reached "
               f"{o['lowest']['share']:.3f} ({o['lowest']['set']}, {o['lowest']['rule']}), highest {o['highest']['share']:.3f} ({o['highest']['set']}, "
               f"{o['highest']['rule']}); {o['cases_with_a_share_of_at_least_one_half']} of the cases reached it in at least half of the samples. "
               f"Monotone function fitted on the scored orbits themselves (upper figure; {u['cases']} cases): highest {u['highest']['share']:.3f} "
               f"({u['highest']['set']}, {u['highest']['rule']}).", ""]
    md += ["## On all orbits of each scored set (evaluation 1)", "",
           C.table(["Scored set", "Rule", "T1", "Median x (low)", "T2", "Difference to C0"],
                   [[c["set"], r, v["T1"], f"{v['median_x_low']:+.3f}", v["T2"], f"{v['difference_to_C0']:+.4f}"]
                    for c in cases if c["quota"] == QUOTAS[0] for r, v in c["rules"].items()]), "",
           "## Proposed clause (the lock fixes that a clause with the share is carried; its words are proposed here)", "", f"\"{clause}\"", ""]
    (out / "s2_tables.md").write_text("\n".join(md))
    return md


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(C.OUT / "S2"))
    ap.add_argument("--samples", type=int, default=N_SAMPLES)
    ap.add_argument("--processes", type=int, default=4)
    a = ap.parse_args()
    if a.processes > 4:
        sys.exit("at most 4 processes")
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    st = C.stats()
    t0 = time.time()
    with Pool(a.processes) as pool:
        cases = pool.map(run_case, [(n, q, a.samples) for n in ORDER for q in QUOTAS], chunksize=1)
    wall = time.time() - t0
    fig = {}
    for q in QUOTAS:
        wide = [c for c in cases if c["quota"] == q and c["spread_s"] >= st.T2_MIN_SPREAD]
        rows = [(c["set"], r, v["reached"] / c["samples"]) for c in wide for r, v in c["rules"].items() if r.endswith("other sample")]
        same = [(c["set"], r, v["reached"] / c["samples"]) for c in wide for r, v in c["rules"].items() if r.endswith("same orbits")]
        lo, hi = min(rows, key=lambda t: t[2]), max(rows, key=lambda t: t[2])
        hs = max(same, key=lambda t: t[2])
        fig[str(q)] = {"rules_fitted_on_another_sample": {"cases": len(rows), "lowest": {"set": lo[0], "rule": lo[1], "share": lo[2]},
                                                          "highest": {"set": hi[0], "rule": hi[1], "share": hi[2]},
                                                          "cases_with_a_share_of_at_least_one_half": int(sum(t[2] >= 0.5 for t in rows))},
                       "monotone_fitted_on_the_same_orbits_upper_figure": {"cases": len(same), "highest": {"set": hs[0], "rule": hs[1], "share": hs[2]}}}
    f64, f48 = fig["64"]["rules_fitted_on_another_sample"], fig["48"]["rules_fitted_on_another_sample"]
    clause = ("in simulation S2, rules that read only the labels of a family and were fitted on another sample of it (a monotone function of one "
              f"label, or a fit of the labels) met the size bar and the order bar in {f64['lowest']['share']:.2f} to {f64['highest']['share']:.2f} "
              f"of the samples of 64 orbits and in {f48['lowest']['share']:.2f} to {f48['highest']['share']:.2f} of the samples of 48 orbits, "
              "by stand-in family and rule")
    js = {"simulation": "S2", "samples_per_case": a.samples, "quotas": list(QUOTAS), "T_own": C.T_OWN, "cases": cases, "figures": fig,
          "proposed_config_simulation_figures_S2": {
              "clause": clause,
              "text": "simulation S2 (results/134_round4_sims/S2/s2_summary.json); the lock fixes that a clause with the share stands in every 'size and order' "
                      "sentence and does not fix its words: the words are proposed by the simulations agent"},
          "sha256_data": {str(p.relative_to(C.ROOT)): C.sha(p) for p in (C.DEV_TABLE, C.SECOND_TABLE)}}
    (out / "s2_summary.json").write_text(json.dumps(js, indent=1) + "\n")
    md = write_tables(cases, fig, clause, out, a)
    sums = C.write_sums(out, ["s2_summary.json", "s2_tables.md"])
    (out / "s2_run_log.json").write_text(json.dumps({"wall_seconds": round(wall, 1), "ended_utc": time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime()),
                                                       "r4_stats_version": st.VERSION, "sha256_r4_stats_when_loaded": C.stats_sha_when_loaded(),
                                                       "sha256_script": C.sha(__file__), "sha256_sims_common": C.sha(Path(__file__).parent / "sims_common.py"),
                                                       "numpy": np.__version__, "sha256_outputs": sums}, indent=1) + "\n")
    print("\n".join(md))
    print(json.dumps(sums, indent=1))


if __name__ == "__main__":
    main()

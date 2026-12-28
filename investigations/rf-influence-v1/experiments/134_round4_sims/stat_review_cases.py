"""DEVELOPMENT, round 4: worked cases for the statistical reading of the first pre-pilot lock.

Not a registered simulation (S1 to S8 are other tasks). Each block puts numbers behind one
finding of results/134_round4_sims/stat_review/REPORT.md, on development data only:

  case 1  the spread s of a set under four common percentile conventions
  case 2  the second form of T2 (ratio of half widths) on the narrow development sets: the ratio
          of forms R and V, the chance of "met" at 64 and at 48 orbits, shuffled radii, and a
          rule that knows the true radius exactly on a family whose radii hardly differ
  case 3  T3 on two development sets with three labels (round-3 sets L and U): the two opponents,
          the difference of each form, case (c) of simulation S3 (a copy of rule Q fitted on a
          resample), and a sign-flip null with the discordance that a form has against the opponent

Read, never written: results/132_round4_rule/dev_per_orbit.csv (forms R and V on the 855
development orbits), results/110_round3_test/test_run/{L,U}/orbit_table.csv and share_curves.csv.
No orbit is integrated; no file of a round-4 test family is read.

Run:  .env/bin/python -B experiments/134_round4_sims/stat_review_cases.py      (about 2 minutes)
"""
import csv
import json
import os
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "results" / "134_round4_sims" / "stat_review"
SEED = [20270104, 134, 1]
N_SIM = 20000
N_T3 = 2000


def read_csv(path):
    with open(path, newline="") as fh:
        return list(csv.DictReader(fh))


def table(header, rows):
    out = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def hw(a, method="linear"):
    lo, hi = np.percentile(a, [16, 84], method=method)
    return (hi - lo) / 2


# ----------------------------------------------------------------------------- case 1 and 2
def load_dev():
    rows = read_csv(ROOT / "results" / "132_round4_rule" / "dev_per_orbit.csv")
    out = {}
    for r in rows:
        out.setdefault(r["set"], []).append(
            {"code": int(r["code"]), "lr": np.log10(float(r["rho50"])), "R": float(r["P_R"]), "V": float(r["P_V"])})
    return out


def case1(dev, md, js):
    rows = []
    for s, orbs in dev.items():
        lr = np.array([o["lr"] for o in orbs if o["code"] == 0])
        vals = [2 * hw(lr, m) for m in ("linear", "lower", "higher", "hazen")]
        js[s] = dict(zip(("linear", "lower", "higher", "hazen"), map(float, vals)))
        js[s]["orbits"] = len(lr)
        rows.append([s, len(lr)] + [f"{v:.3f}" for v in vals] + [f"{max(vals) - min(vals):.3f}",
                    "yes" if min(vals) < 0.5 <= max(vals) else "no"])
    md += ["## Case 1. The spread s under four percentile conventions", "",
           "s = 84th minus 16th percentile of log10 rho_50 over the orbits with a radius inside the ladder. "
           "`linear` is numpy's default and the convention of the frozen round-3 script; `lower` and `higher` "
           "take an order statistic; `hazen` is another common interpolation.", "",
           table(["Development set", "Orbits", "linear", "lower", "higher", "hazen", "Largest minus smallest",
                  "Do the conventions fall on both sides of 0.5?"], rows), ""]


def ratio(lr, lp, method="linear"):
    d = hw(lr, method)
    return np.nan if d == 0 else hw(lr - lp, method) / d


def case2(dev, md, js, rng):
    pools = {"roadmap_case1, round-3 test set D": dev["D"], "roadmap_case1, set D and development set devD": dev["D"] + dev["devD"],
             "retrograde hier114, round-3 test set H": dev["H"], "retrograde hier114, set H and development set devH": dev["H"] + dev["devH"]}
    rows = []
    for name, orbs in pools.items():
        orbs = [o for o in orbs if o["code"] == 0]
        lr = np.array([o["lr"] for o in orbs])
        entry = {"orbits": len(orbs), "s": float(2 * hw(lr))}
        for form in ("R", "V"):
            lp = np.log10(np.array([o[form] for o in orbs]))
            entry[form] = {"ratio": float(ratio(lr, lp))}
            for n in (64, 48):
                plain = two = shuf = 0
                m = len(orbs)
                for _ in range(N_SIM):
                    i = rng.integers(0, m, n)
                    plain += ratio(lr[i], lp[i]) <= 0.80
                    base = rng.integers(0, m, m)
                    j = base[rng.integers(0, m, n)]
                    two += ratio(lr[j], lp[j]) <= 0.80
                    shuf += ratio(lr[i], lp[rng.permutation(i)]) <= 0.80
                entry[form][f"n{n}"] = {"plain": plain / N_SIM, "two_stage": two / N_SIM, "shuffled_plain": shuf / N_SIM}
            rows.append([name, len(orbs), f"{entry['s']:.3f}", "form " + form, f"{entry[form]['ratio']:.3f}"]
                        + [f"{entry[form][f'n{n}'][k]:.3f}" for n in (64, 48) for k in ("plain", "two_stage", "shuffled_plain")])
        js[name] = entry
    md += ["## Case 2. The second form of T2 on the narrow development sets", "",
           f"Ratio = half width of x / half width of log10 rho_50 (bar: at most 0.80). {N_SIM:,} samples drawn "
           "with replacement per figure; two-stage: the pool is resampled before each sample. 'Shuffled': the "
           "radii of the form permuted among the orbits of the sample.", "",
           table(["Pool", "Orbits", "s", "Form", "Ratio on the pool", "64: met, plain", "64: two-stage", "64: shuffled",
                  "48: met, plain", "48: two-stage", "48: shuffled"], rows), ""]
    # shuffled radii when few orbits have a radius inside the ladder (the lock sets no lowest count)
    rows = []
    js["shuffled_small"] = {}
    for name in ("roadmap_case1, round-3 test set D", "retrograde hier114, round-3 test set H"):
        orbs = [o for o in pools[name] if o["code"] == 0]
        lr = np.array([o["lr"] for o in orbs])
        for form in ("R", "V"):
            lp = np.log10(np.array([o[form] for o in orbs]))
            row = [name, "form " + form]
            for n in (32, 24, 16):
                c = 0
                for _ in range(N_SIM):
                    i = rng.integers(0, len(orbs), n)
                    c += ratio(lr[i], lp[rng.permutation(i)]) <= 0.80
                js["shuffled_small"][f"{name}|{form}|n{n}"] = c / N_SIM
                row.append(f"{c / N_SIM:.3f}")
            rows.append(row)
    md += ["Shuffled radii when fewer orbits have a radius inside the ladder (chance that the shuffle meets "
           "the bar 0.80; plain draws):", "",
           table(["Pool", "Form", "32 orbits", "24 orbits", "16 orbits"], rows), ""]
    # a rule that knows the true radius, on a family whose true radii differ by a half width w;
    # every measured radius carries a sampling error of standard deviation e
    e = 0.031  # the median sampling error of log10 rho_50 on the 53 hier114 development orbits
    rows = []
    js["perfect_rule"] = {"sampling_sd": e}
    for w in (0.0, 0.02, 0.03, 0.04, 0.06, 0.10):
        out = []
        for n in (64, 48):
            metc, rs = 0, []
            for _ in range(N_SIM):
                truth = rng.normal(0, w, n)
                meas = truth + rng.normal(0, e, n)
                r = ratio(meas, truth)
                rs.append(r)
                metc += r <= 0.80
            out += [f"{np.median(rs):.3f}", f"{metc / N_SIM:.3f}"]
            js["perfect_rule"][f"w{w}|n{n}"] = {"median_ratio": float(np.median(rs)), "met": metc / N_SIM}
        rows.append([f"{w:.2f}", f"{2 * w:.2f}"] + out)
    md += ["A rule that returns the true radius of every orbit, on a made-up family whose true log10 radii are "
           f"normal with standard deviation w, each measured with a sampling error of {e} dex (the median of "
           "`sampling_sd_log10_rho50` over the 53 in-scope hier114 development orbits):", "",
           table(["w (dex)", "True spread, about (decades)", "64 orbits: median ratio", "64: chance of 'met'",
                  "48 orbits: median ratio", "48: chance of 'met'"], rows), ""]


# ----------------------------------------------------------------------------- case 3
def load_set(s, labels):
    d = ROOT / "results" / "110_round3_test" / "test_run" / s
    table_rows = [r for r in read_csv(d / "orbit_table.csv") if r["group"] == "in_scope"]
    dev = [r for r in read_csv(ROOT / "results" / "132_round4_rule" / "dev_per_orbit.csv") if r["set"] == s]
    curves = {}
    for r in read_csv(d / "share_curves.csv"):
        if r["which"] == "final" and int(r["horizon"]) == 2000:
            curves.setdefault(r["orbit_id"], []).append((float(r["rho"]), float(r["share_v2"])))
    orbs = []
    for r, v in zip(table_rows, dev):
        assert abs(float(r["rho50_v2_final"]) / float(v["rho50"]) - 1) < 1e-12
        c = sorted(curves[r["orbit_id"]])
        orbs.append({"id": r["orbit_id"], "rho50": float(r["rho50_v2_final"]), "code": int(r["rho50_code_v2_final"]),
                     "lab": [f(float(r[k])) for k, f in labels], "rungs": np.array([x[0] for x in c]),
                     "yes": np.array([x[1] >= 0.5 for x in c]), "R": float(v["P_R"]), "V": float(v["P_V"])})
    return orbs


def near(o):
    return np.abs(np.log10(o["rungs"] / o["rho50"])) <= 0.5 + 1e-12


def right(o, pred):
    k = near(o)
    return int(np.sum((o["rungs"][k] <= pred) == o["yes"][k]))


def design(z):
    cols = [np.ones(len(z))] + [z[:, i] for i in range(z.shape[1])]
    cols += [z[:, i] * z[:, j] for i in range(z.shape[1]) for j in range(i, z.shape[1])]
    return np.stack(cols, axis=1)


def fit_q(lab, lr, idx, target):
    """Degree-2 least squares on the orbits idx (labels standardised over them); prediction at target."""
    mu, sd = lab[idx].mean(axis=0), lab[idx].std(axis=0)
    coef = np.linalg.lstsq(design((lab[idx] - mu) / sd), lr[idx], rcond=None)[0]
    return float(design(((lab[target] - mu) / sd)[None, :])[0] @ coef)


def fit_n(lab, lr, idx, target):
    mu, sd = lab[idx].mean(axis=0), lab[idx].std(axis=0)
    z = (lab[idx] - mu) / sd
    d = np.sqrt((((lab[target] - mu) / sd - z) ** 2).sum(axis=1))
    return float(lr[idx][np.argsort(d, kind="stable")[:6]].mean())


def t3_block(name, orbs, rng):
    n = len(orbs)
    lab = np.array([o["lab"] for o in orbs])
    lr = np.log10(np.array([o["rho50"] for o in orbs]))
    inside = np.array([o["code"] == 0 for o in orbs])
    pairs = np.array([int(near(o).sum()) for o in orbs])
    others = [np.array([j for j in range(n) if j != i and inside[j]]) for i in range(n)]
    rq = np.array([right(o, 10 ** fit_q(lab, lr, others[i], i)) for i, o in enumerate(orbs)])
    rn = np.array([right(o, 10 ** fit_n(lab, lr, others[i], i)) for i, o in enumerate(orbs)])
    opp = rq if rq.sum() >= rn.sum() else rn
    out = {"orbits": n, "inside_the_ladder": int(inside.sum()), "near_pairs": int(pairs.sum()),
           "right_rule_Q": int(rq.sum()), "right_rule_N": int(rn.sum()), "opponent": "Q" if opp is rq else "N"}
    bands = (0.03, 0.04, 0.05, 0.06, 0.08)
    for form in ("R", "V"):
        rf = np.array([right(o, o[form]) for o in orbs])
        c = rf - opp
        flips = (rng.choice([-1, 1], size=(N_SIM, n)) * c).sum(axis=1) / pairs.sum()
        out[form] = {"right": int(rf.sum()), "difference": float(c.sum() / pairs.sum()),
                     "orbits_where_form_and_opponent_differ": int((c != 0).sum()),
                     "sd_of_the_sign_flip_null": float(flips.std()),
                     "sign_flip_level": {str(b): float(np.mean(np.abs(flips) < b)) for b in bands},
                     "sign_flip_ahead": {str(b): float(np.mean(flips >= b)) for b in bands}}
    # case (c) of S3: the form is replaced by rule Q fitted on a resample of the other orbits
    for size in (n, 48):
        ds = []
        for _ in range(N_T3):
            sub = np.arange(n) if size == n else np.sort(rng.choice(n, size, replace=False))
            tot = sum(pairs[i] for i in sub)
            a = b = bn = 0
            for i in sub:
                oth = np.array([j for j in sub if j != i and inside[j]])
                res = oth[rng.integers(0, len(oth), len(oth))]
                a += right(orbs[i], 10 ** fit_q(lab, lr, res, i))
                if size == n:
                    b += rq[i]
                    bn += rn[i]
                else:
                    b += right(orbs[i], 10 ** fit_q(lab, lr, oth, i))
                    bn += right(orbs[i], 10 ** fit_n(lab, lr, oth, i))
            ds.append((a - max(b, bn)) / tot)
        ds = np.array(ds)
        out[f"case_c_{size}_orbits"] = {"mean_difference": float(ds.mean()), "sd": float(ds.std()),
                                        "level": {str(b): float(np.mean(np.abs(ds) < b)) for b in bands},
                                        "behind": {str(b): float(np.mean(ds <= -b)) for b in bands}}
    return out


def case3(md, js, rng):
    sets = {"L": [("beta", float), ("q", np.log10), ("e", float)], "U": [("q_in", float), ("q_out", float), ("X", np.log10)]}
    rows1, rows2, rows3 = [], [], []
    for s, labels in sets.items():
        r = t3_block(s, load_set(s, labels), rng)
        js[s] = r
        rows1.append([s, r["orbits"], r["near_pairs"], r["right_rule_Q"], r["right_rule_N"], r["opponent"],
                      f"{r['R']['right']} ({r['R']['difference']:+.3f})", f"{r['V']['right']} ({r['V']['difference']:+.3f})"])
        for size in (r["orbits"], 48):
            c = r[f"case_c_{size}_orbits"]
            rows2.append([s, size, f"{c['mean_difference']:+.3f}", f"{c['sd']:.3f}"]
                         + [f"{c['level'][str(b)]:.3f}" for b in (0.03, 0.04, 0.05, 0.06, 0.08)])
        for form in ("R", "V"):
            f = r[form]
            rows3.append([s, "form " + form, f["orbits_where_form_and_opponent_differ"], f"{f['sd_of_the_sign_flip_null']:.3f}"]
                         + [f"{f['sign_flip_level'][str(b)]:.3f} / {f['sign_flip_ahead'][str(b)]:.3f}" for b in (0.03, 0.04, 0.05, 0.06, 0.08)])
    md += ["## Case 3. T3 on two development sets with three labels", "",
           "Round-3 test sets L (labels beta, log10 q, e) and U (labels q_in, q_out, log10 X), 64 in-scope orbits each; "
           "rule Q with all terms of degree at most 2 (10 coefficients), rule N with 6 neighbours, each fitted "
           "without the scored orbit; forms R and V from `results/132_round4_rule/dev_per_orbit.csv`. Hindsight; "
           "no verdict.", "",
           table(["Set", "Orbits", "Near pairs", "Right: rule Q", "Right: rule N", "Opponent",
                  "Right: form R (difference)", "Right: form V (difference)"], rows1), "",
           f"Case (c) of simulation S3: the form is replaced by a copy of rule Q fitted on a resample (with "
           f"replacement) of the other orbits; {N_T3:,} samples; at 48 orbits a random 48 of the 64 are taken in "
           "each sample and both opponents are fitted again. Columns: the share of samples that read 'level' at "
           "each band.", "",
           table(["Set", "Orbits", "Mean difference", "Standard deviation", "level at 0.03", "0.04", "0.05", "0.06", "0.08"], rows2), "",
           f"A true zero with the discordance that the form itself has against the opponent: the sign of each "
           f"orbit's difference (near pairs right of the form minus those of the opponent) is drawn at random; "
           f"{N_SIM:,} draws. Columns: share that reads 'level' / share that reads 'ahead'.", "",
           table(["Set", "Form", "Orbits on which form and opponent differ", "Standard deviation of the difference",
                  "0.03", "0.04", "0.05", "0.06", "0.08"], rows3), ""]


def main():
    if os.environ.get("RFI_UNSEAL_LOCKBOX"):
        sys.exit("RFI_UNSEAL_LOCKBOX is set; refusing to run")
    OUT.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(SEED)
    md = ["# Worked cases for the statistical reading of the first pre-pilot lock of round 4", "",
          "Written by `experiments/134_round4_sims/stat_review_cases.py`. DEVELOPMENT; hindsight on orbits of "
          "rounds 1 to 3; no verdict attaches to any number. These are illustrations for the findings of "
          "`REPORT.md` in this folder, not the registered simulations S1 to S8.", ""]
    js = {"seed": SEED, "case1": {}, "case2": {}, "case3": {}}
    dev = load_dev()
    case1(dev, md, js["case1"])
    case2(dev, md, js["case2"], rng)
    case3(md, js["case3"], rng)
    (OUT / "cases.md").write_text("\n".join(md))
    with open(OUT / "cases.json", "w") as fh:
        json.dump(js, fh, indent=1)
    print("\n".join(md))


if __name__ == "__main__":
    main()

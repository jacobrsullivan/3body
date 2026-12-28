"""DEVELOPMENT, round 4, simulation S9: the development figure for bar W.

Bar W of round 4 (first pre-pilot lock, section 5, copied 4.1 and 4.5): over the linearly
unstable orbits measured in a set, the share of their (orbit, rung) pairs with at least half of
the neighbours regular over 2,000 periods (label v2) is at most 0.10.

This script reads, and never writes, stored tables of rounds 1 to 3 in which linearly unstable
orbits were measured with label v2 at 2,000 periods:

  T-A, T-H, T-L, T-U  results/110_round3_test/test_run/<set>/orbit_table.csv, share_curves.csv
                      (the round-3 test record, development data since LOGBOOK entry 24)
  O1, P2              results/100_label_repair/label_v2_outcomes.csv: label v2 applied in
                      experiment 100 to the stored neighbour records of opening 1 (the 276
                      linearly unstable sampled orbits of the opened family) and of the pilot
                      of roadmap_case2 (40 linearly unstable orbits)
  HD                  results/116_hier_dev/dev_orbit_table.csv, dev_share_curves.csv
  LD                  results/113_lagrange_dev/dev_orbit_table.csv, dev_share_curves.csv
  UP                  results/114_unseen_family/prograde/pilot_*.csv (one orbit, 16 neighbours)

It integrates nothing, loads no catalogue, opens nothing under a sealed/ folder, and reads no
file of a round-4 test family (results/130_*, results/131_*).

Run from anywhere:
  .env/bin/python -B experiments/134_round4_sims/s9_w_development.py
  .env/bin/python -B experiments/134_round4_sims/s9_w_development.py --mix 1.003,1.2,1.5,3,3,3,3,3
The second form prints, and writes nothing, the chance that a set whose linearly unstable orbits
have the given largest multiplier moduli meets W when each orbit is drawn from the development
orbits of its own bin.
"""
import argparse
import csv
import hashlib
import json
import os
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "results" / "134_round4_sims" / "S9_W_development"
BAR = 0.10
SEED = [20270104, 134, 9]
DRAWS = 100_000
POOL_DRAWS = 400  # resampled pools of the two-stage draw
INNER = 250  # sets per resampled pool (two-stage draws: POOL_DRAWS x INNER = 100,000 sets)

COARSE = [(1.0, 1.01, "below 1.01"), (1.01, 1.1, "1.01 to 1.1"), (1.1, 2.0, "1.1 to 2"),
          (2.0, np.inf, "above 2")]
FINE = [(1.0, 1.005, "below 1.005"), (1.005, 1.01, "1.005 to 1.01"), (1.01, 1.02, "1.01 to 1.02"),
        (1.02, 1.04, "1.02 to 1.04"), (1.04, 1.1, "1.04 to 1.1"), (1.1, 2.0, "1.1 to 2"),
        (2.0, np.inf, "above 2")]
FAMILY = {"T-A": "opened", "O1": "opened", "P2": "roadmap_case2", "T-H": "hier114", "HD": "hier114",
          "T-L": "Lagrange", "LD": "Lagrange", "T-U": "hpro114", "UP": "hpro114"}
SOURCE_TEXT = {
    "T-A": "round-3 test, set A (opened family), 32 neighbours per rung, 9 rungs 1e-5 to 0.1",
    "T-H": "round-3 test, set H (hier114), 32 neighbours, 22 rungs 1e-5 to 0.562",
    "T-L": "round-3 test, set L (elliptic Lagrange), 32 neighbours, 17 rungs 1e-5 to 0.1",
    "T-U": "round-3 test, set U (hpro114), 32 neighbours, 25 rungs",
    "O1": "opening 1 sample of the opened family, label v2 applied in experiment 100; 9 rungs 1e-5 to 0.1",
    "P2": "pilot of roadmap_case2 (experiment 070), label v2 applied in experiment 100; 5 rungs 1e-4 to 1e-2",
    "HD": "development set of hier114 (experiment 116, with one pilot orbit of 114); 32 neighbours, 22 rungs",
    "LD": "development set of the Lagrange family (experiment 113, with one pilot orbit of 111); 17 or 21 rungs",
    "UP": "blind pilot of hpro114 (experiment 114), one orbit, 16 neighbours, rungs up to 0.562",
}
O1_RUNGS = [1e-5, 3e-5, 1e-4, 3e-4, 1e-3, 3e-3, 1e-2, 3e-2, 1e-1]
P2_RUNGS = [1e-4, 3e-4, 1e-3, 3e-3, 1e-2]


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def read_csv(path):
    with open(path, newline="") as fh:
        return list(csv.DictReader(fh))


def load():
    """One dict per linearly unstable orbit: source, family, id, mu, rho (list), share (list)."""
    orbits, inputs = [], []

    def add(source, oid, mu, rho, share):
        order = np.argsort(rho)
        orbits.append({"source": source, "family": FAMILY[source], "id": oid, "mu": float(mu),
                       "rho": [float(rho[i]) for i in order], "share": [float(share[i]) for i in order]})

    # the round-3 test record
    for s in ("A", "H", "L", "U"):
        d = ROOT / "results" / "110_round3_test" / "test_run" / s
        inputs += [d / "orbit_table.csv", d / "share_curves.csv"]
        table = [r for r in read_csv(d / "orbit_table.csv") if r["group"] == "linearly_unstable"]
        curves = {}
        for r in read_csv(d / "share_curves.csv"):
            if r["which"] == "final" and int(r["horizon"]) == 2000:
                curves.setdefault(r["orbit_id"], []).append((float(r["rho"]), float(r["share_v2"]), int(r["n_fail"])))
        for r in table:
            assert r["verdict"] == "unstable" and r["complete"] == "1", r["orbit_id"]
            c = curves[r["orbit_id"]]
            assert all(x[2] == 0 for x in c)
            add("T-" + s, r["orbit_id"], r["mu"], [x[0] for x in c], [x[1] for x in c])
    # label v2 applied to the stored records of opening 1 and of the pilot of roadmap_case2
    p = ROOT / "results" / "100_label_repair" / "label_v2_outcomes.csv"
    inputs.append(p)
    for r in read_csv(p):
        if r["verdict"] != "unstable":
            continue
        assert int(r["n_final"]) == 2000
        share = [float(x) for x in r["share_by_rung"].split()]
        if r["set"] == "open":
            assert len(share) == 9
            add("O1", r["id"], r["mu"], O1_RUNGS, share)
        else:
            assert r["set"] == "pilot2" and len(share) == 5
            add("P2", r["id"], r["mu"], P2_RUNGS, share)
    # development sets of hier114 and of the Lagrange family
    for source, folder, idcol in (("HD", "116_hier_dev", "id"), ("LD", "113_lagrange_dev", "id")):
        d = ROOT / "results" / folder
        inputs += [d / "dev_orbit_table.csv", d / "dev_share_curves.csv"]
        table = [r for r in read_csv(d / "dev_orbit_table.csv") if r["verdict"] == "unstable"]
        curves = {}
        for r in read_csv(d / "dev_share_curves.csv"):
            if "horizon" in r and int(r["horizon"]) != 2000:
                continue
            assert abs(float(r["share"]) - int(r["regular_near"]) / int(r["n"])) < 1e-12
            curves.setdefault(r[idcol], []).append((float(r["rho"]), float(r["share"])))
        for r in table:
            c = curves[r["id"]]
            add(source, r["id"], r["mu"], [x[0] for x in c], [x[1] for x in c])
    # the one linearly unstable blind pilot orbit of hpro114 (distinct rungs up to 0.562)
    d = ROOT / "results" / "114_unseen_family" / "prograde"
    inputs += [d / "pilot_orbits.csv", d / "pilot_share_curves.csv"]
    for r in read_csv(d / "pilot_orbits.csv"):
        if r["verdict"] != "unstable":
            continue
        seen = {}
        for c in read_csv(d / "pilot_share_curves.csv"):
            if c["orbit"] == r["id"] and float(c["rho"]) <= 0.5621:
                seen.setdefault(float(c["rho"]), []).append(float(c["share_2000"]))
        # a rung measured in two stages enters once, with the larger of its two shares
        add("UP", r["id"], r["mu"], list(seen), [max(v) for v in seen.values()])
    ids = [o["id"] for o in orbits]
    assert len(ids) == len(set(ids)), "an orbit is counted twice"
    for o in orbits:
        o["n_rungs"] = len(o["rho"])
        o["n_ge"] = int(sum(s >= 0.5 for s in o["share"]))
        o["rungs_ge"] = [o["rho"][i] for i, s in enumerate(o["share"]) if s >= 0.5]
        o["max_share"] = max(o["share"])
    return orbits, inputs


def bin_of(mu, bins):
    for lo, hi, name in bins:
        if lo <= mu < hi:
            return name
    raise ValueError(mu)


def w_of(orbs):
    n = sum(o["n_rungs"] for o in orbs)
    j = sum(o["n_ge"] for o in orbs)
    return j, n


def met(j, n):
    return 10 * j <= n  # share at most 0.10, decided on whole numbers


def chance(pool, k, rng, two_stage=False, equal_ladder=False):
    """Chance that k orbits drawn with replacement from pool meet W at 0.10.

    equal_ladder: every orbit weighs alike (mean of its share of rungs), as in a set with one ladder."""
    ge = np.array([o["n_ge"] for o in pool], dtype=float)
    nr = np.array([o["n_rungs"] for o in pool], dtype=float)
    m = len(pool)

    def run(idx_pool, sets):
        idx = idx_pool[rng.integers(0, len(idx_pool), size=(sets, k))]
        if equal_ladder:
            return np.mean((ge[idx] / nr[idx]).mean(axis=1) <= BAR + 1e-12)
        return np.mean(10 * ge[idx].sum(axis=1) <= nr[idx].sum(axis=1))

    if not two_stage:
        return float(run(np.arange(m), DRAWS))
    return float(np.mean([run(rng.integers(0, m, size=m), INNER) for _ in range(POOL_DRAWS)]))


def chance_mix(pools, counts, rng, two_stage=False):
    """Chance for a set with counts[i] orbits drawn from pools[i] (pooled pairs, as the bar reads)."""
    def run(sets, resample):
        j = np.zeros(sets)
        n = np.zeros(sets)
        for pool, c in zip(pools, counts):
            if c == 0:
                continue
            ge = np.array([o["n_ge"] for o in pool], dtype=float)
            nr = np.array([o["n_rungs"] for o in pool], dtype=float)
            base = rng.integers(0, len(pool), size=len(pool)) if resample else np.arange(len(pool))
            idx = base[rng.integers(0, len(base), size=(sets, c))]
            j += ge[idx].sum(axis=1)
            n += nr[idx].sum(axis=1)
        return np.mean(10 * j <= n)

    if not two_stage:
        return float(run(DRAWS, False))
    return float(np.mean([run(INNER, True) for _ in range(POOL_DRAWS)]))


def fmt(x, d=3):
    return "-" if x is None else f"{x:.{d}f}"


def table(header, rows):
    out = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mix", default=None, help="comma-separated largest multiplier moduli of a set")
    args = ap.parse_args()
    if os.environ.get("RFI_UNSEAL_LOCKBOX"):
        sys.exit("RFI_UNSEAL_LOCKBOX is set; refusing to run")
    orbits, inputs = load()
    rng = np.random.default_rng(SEED)
    for o in orbits:
        o["bin"] = bin_of(o["mu"], COARSE)
        o["fine"] = bin_of(o["mu"], FINE)

    if args.mix:
        mus = [float(x) for x in args.mix.split(",")]
        for bins, key, label in ((COARSE, "bin", "coarse bins"), (FINE, "fine", "fine bins")):
            names = [bin_of(m, bins) for m in mus]
            uniq = sorted(set(names), key=[b[2] for b in bins].index)
            pools = [[o for o in orbits if o[key] == u] for u in uniq]
            counts = [names.count(u) for u in uniq]
            print(label, dict(zip(uniq, counts)), "pool sizes", [len(p) for p in pools],
                  "chance W met: plain", fmt(chance_mix(pools, counts, rng)),
                  "two-stage", fmt(chance_mix(pools, counts, rng, True)))
        return

    OUT.mkdir(parents=True, exist_ok=True)
    md = ["# S9: bar W on the linearly unstable orbits of rounds 1 to 3 (tables)", "",
          "Written by `experiments/134_round4_sims/s9_w_development.py`. DEVELOPMENT; every number is "
          "hindsight on orbits measured before round 4. Label v2, 2,000 periods. 'Pairs at 1/2 or more': "
          "(orbit, rung) pairs with a share of regular neighbours of at least 1/2. W share: those pairs "
          "divided by all pairs; bar W asks for at most 0.10. mu: the largest multiplier modulus.", ""]
    summary = {"bar": BAR, "seed": SEED, "draws": DRAWS, "two_stage": [POOL_DRAWS, INNER],
               "inputs": {str(p.relative_to(ROOT)): sha256(p) for p in inputs}}

    # per-orbit file
    with open(OUT / "s9_orbits.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["source", "family", "id", "mu", "bin", "fine_bin", "n_rungs", "pairs_at_half_or_more",
                    "share_of_rungs", "max_share", "rungs_at_half_or_more", "lowest_rung", "top_rung"])
        for o in sorted(orbits, key=lambda o: o["mu"]):
            w.writerow([o["source"], o["family"], o["id"], f"{o['mu']:.9g}", o["bin"], o["fine"], o["n_rungs"],
                        o["n_ge"], f"{o['n_ge'] / o['n_rungs']:.4f}", f"{o['max_share']:.4f}",
                        " ".join(f"{r:.3g}" for r in o["rungs_ge"]), f"{o['rho'][0]:.3g}", f"{o['rho'][-1]:.3g}"])

    # 1. per source, read as one set
    rows, per_source = [], {}
    for s in SOURCE_TEXT:
        orbs = [o for o in orbits if o["source"] == s]
        j, n = w_of(orbs)
        mus = [o["mu"] for o in orbs]
        word = "not testable (fewer than 8)" if len(orbs) < 8 else ("met" if met(j, n) else "not met")
        per_source[s] = {"orbits": len(orbs), "pairs": n, "pairs_at_half_or_more": j, "share": j / n,
                         "orbits_with_such_a_pair": sum(o["n_ge"] > 0 for o in orbs),
                         "mu_min": min(mus), "mu_max": max(mus), "word": word}
        rows.append([s, SOURCE_TEXT[s], len(orbs), n, j, fmt(j / n), sum(o["n_ge"] > 0 for o in orbs),
                     f"{min(mus):.4f}", f"{max(mus):.3f}", word])
    md += ["## 1. Each stored source read as one set", "",
           table(["Source", "What", "Linearly unstable orbits", "Pairs", "Pairs at 1/2 or more", "W share",
                  "Orbits with such a pair", "Smallest mu", "Largest mu", "Word of bar W"], rows), ""]
    summary["per_source"] = per_source

    # 2. by bin and source
    for bins, key, title in ((COARSE, "bin", "## 2. By bin of the largest multiplier modulus and by source"),
                             (FINE, "fine", "## 3. The same with finer bins")):
        rows, block = [], {}
        for lo, hi, name in bins:
            inbin = [o for o in orbits if o[key] == name]
            for s in list(SOURCE_TEXT) + ["all sources"]:
                orbs = inbin if s == "all sources" else [o for o in inbin if o["source"] == s]
                if not orbs:
                    continue
                j, n = w_of(orbs)
                fr = [o["n_ge"] / o["n_rungs"] for o in orbs]
                block[f"{name}|{s}"] = {"orbits": len(orbs), "pairs": n, "pairs_at_half_or_more": j,
                                        "share": j / n, "orbits_with_such_a_pair": sum(o["n_ge"] > 0 for o in orbs),
                                        "mean_share_of_rungs_per_orbit": float(np.mean(fr)),
                                        "largest_share_of_rungs_of_one_orbit": float(np.max(fr))}
                rows.append([name, s, len(orbs), n, j, fmt(j / n), sum(o["n_ge"] > 0 for o in orbs),
                             fmt(float(np.mean(fr))), fmt(float(np.max(fr)))])
        md += [title, "",
               table(["mu", "Source", "Orbits", "Pairs", "Pairs at 1/2 or more", "W share",
                      "Orbits with such a pair", "Mean over orbits of the share of rungs",
                      "Largest share of rungs of one orbit"], rows), ""]
        summary["by_" + key] = block

    # 4. chance that a set of 8 or 16 drawn from one bin meets W
    rows, block = [], {}
    for bins, key in ((COARSE, "bin"), (FINE, "fine")):
        for lo, hi, name in bins:
            if key == "fine" and name in ("1.1 to 2", "above 2"):
                continue
            pool = [o for o in orbits if o[key] == name]
            fams = sorted(set(o["family"] for o in pool))
            entry = {"pool": len(pool), "families": fams}
            row = [name, len(pool), ", ".join(f"{f} {sum(o['family'] == f for o in pool)}" for f in fams)]
            for k in (8, 16):
                a = chance(pool, k, rng)
                b = chance(pool, k, rng, two_stage=True)
                c = chance(pool, k, rng, equal_ladder=True)
                entry[f"k{k}"] = {"plain": a, "two_stage": b, "plain_every_orbit_weighted_alike": c}
                row += [fmt(a), fmt(b), fmt(c)]
            block[name] = entry
            rows.append(row)
    md += ["## 4. Chance that a set drawn with replacement from one bin meets W at 0.10", "",
           f"{DRAWS:,} sets per figure. Plain: orbits drawn from the bin. Two-stage: the bin is resampled "
           f"first ({POOL_DRAWS} pools, {INNER} sets each), so that the smallness of the bin enters. "
           "'Alike': plain draw with every orbit weighted alike (the mean over orbits of the share of rungs), "
           "which is what the bar reads in a set with one ladder; the other two columns pool the pairs of "
           "orbits measured on ladders of 5 to 25 rungs.", "",
           table(["mu", "Orbits in the bin", "Families", "8: plain", "8: two-stage", "8: alike",
                  "16: plain", "16: two-stage", "16: alike"], rows), ""]
    summary["chance_one_bin"] = block

    # 5. mixes: j weak orbits, the rest from mu >= 1.1
    strong = [o for o in orbits if o["mu"] >= 1.1]
    mixes = {"below 1.01": [o for o in orbits if o["bin"] == "below 1.01"],
             "1.01 to 1.1": [o for o in orbits if o["bin"] == "1.01 to 1.1"],
             "1.01 to 1.02": [o for o in orbits if o["fine"] == "1.01 to 1.02"],
             "1.02 to 1.04": [o for o in orbits if o["fine"] == "1.02 to 1.04"],
             "1.04 to 1.1": [o for o in orbits if o["fine"] == "1.04 to 1.1"]}
    rows, block = [], {}
    for k, js in ((8, [0, 1, 2, 3, 4, 6, 8]), (16, [0, 1, 2, 3, 4, 6, 8, 12, 16])):
        for name, pool in mixes.items():
            row = [k, name, len(pool)]
            for j in [0, 1, 2, 3, 4, 6, 8, 12, 16]:
                if j not in js:
                    row.append("")
                    continue
                a = chance_mix([pool, strong], [j, k - j], rng)
                b = chance_mix([pool, strong], [j, k - j], rng, True)
                block[f"k{k}|{name}|j{j}"] = {"plain": a, "two_stage": b}
                row.append(f"{a:.3f} / {b:.3f}")
            rows.append(row)
    md += ["## 5. Chance for a mixed set: j orbits from a weak bin, the others from mu of 1.1 or more", "",
           f"Plain / two-stage. The {len(strong)} development orbits with mu of 1.1 or more have "
           f"{w_of(strong)[0]} pairs at 1/2 or more among {w_of(strong)[1]}.", "",
           table(["Set size", "Weak bin", "Orbits in it", "j = 0", "1", "2", "3", "4", "6", "8", "12", "16"], rows), ""]
    summary["chance_mix"] = block

    # 6. the ladder decides the share: opened family (O1 and T-A share one ladder)
    rows, block = [], {}
    subs = {"1e-5 to 0.1 (9 rungs, as measured)": (1e-5, 0.1), "1e-4 to 0.1 (7)": (1e-4, 0.1),
            "1e-3 to 0.1 (5)": (1e-3, 0.1), "1e-5 to 1e-3 (5)": (1e-5, 1e-3), "1e-3 to 1e-2 (3)": (1e-3, 1e-2)}
    for lo, hi, name in COARSE:
        pool = [o for o in orbits if o["bin"] == name and o["source"] in ("O1", "T-A")]
        row = [name, len(pool)]
        for sub, (a, b) in subs.items():
            j = sum(sum(1 for r, s in zip(o["rho"], o["share"]) if a * 0.999 <= r <= b * 1.001 and s >= 0.5) for o in pool)
            n = sum(sum(1 for r in o["rho"] if a * 0.999 <= r <= b * 1.001) for o in pool)
            block[f"{name}|{sub}"] = {"pairs": n, "pairs_at_half_or_more": j, "share": j / n}
            row.append(f"{j} of {n} ({j / n:.3f})")
        rows.append(row)
    md += ["## 6. The same share curves read on shorter ladders (opened family: sources O1 and T-A)", "",
           "The W share of one set of curves depends on which rungs the ladder holds.", "",
           table(["mu", "Orbits"] + list(subs), rows), ""]
    summary["ladder_dependence_opened_family"] = block

    # 7. where the pairs at 1/2 or more lie
    rows = []
    for o in sorted(orbits, key=lambda o: o["mu"]):
        if o["mu"] < 1.04 or o["n_ge"] > 0:
            rows.append([o["source"], o["id"].split(":")[-1], f"{o['mu']:.5f}", o["n_rungs"], o["n_ge"],
                         " ".join(f"{r:.3g}" for r in o["rungs_ge"]) or "none", fmt(o["max_share"])])
    md += ["## 7. Every development orbit with mu below 1.04, and every orbit with a pair at 1/2 or more", "",
           table(["Source", "Orbit", "mu", "Rungs", "Pairs at 1/2 or more", "Those rungs", "Largest share"], rows), ""]

    # 8. smallest mu values
    mus = np.sort([o["mu"] for o in orbits])
    summary["orbits"] = len(orbits)
    summary["smallest_mu"] = [float(x) for x in mus[:10]]
    summary["count_mu_below"] = {str(t): int((mus < t).sum()) for t in (1.003, 1.005, 1.01, 1.02, 1.03, 1.04, 1.1, 2.0)}
    md += ["## 8. Counts", "", f"{len(orbits)} linearly unstable orbits in all. Smallest mu: "
           + ", ".join(f"{x:.5f}" for x in mus[:8]) + ". Orbits with mu below 1.003: "
           f"{int((mus < 1.003).sum())}; below 1.005: {int((mus < 1.005).sum())}; below 1.01: "
           f"{int((mus < 1.01).sum())}; from 1.02 to 1.04: {int(((mus >= 1.02) & (mus < 1.04)).sum())}.", ""]

    (OUT / "s9_tables.md").write_text("\n".join(md))
    with open(OUT / "s9_summary.json", "w") as fh:
        json.dump(summary, fh, indent=1)
    print("\n".join(md))


if __name__ == "__main__":
    main()

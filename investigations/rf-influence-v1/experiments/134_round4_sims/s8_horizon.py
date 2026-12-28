"""Round 4, simulation S8: H1 (with bounds) and H2 on simulated horizon lists.

STATUS: DEVELOPMENT PHASE of round 4 (27 December 2026); written by an AI research agent (task
label `simulations`). Development data and made-up orbits only:
  results/130_round4_design/horizon/long_orbits.csv    the development horizon run: 16 in-scope
        orbits of the six round-3 sets, the same neighbours read at 2,000, 8,000 and 32,000
        periods on planned rungs (the rung rule is that of lock section 7)
  results/130_round4_design/horizon/inhand_orbits.csv  the record at hand of 511 in-scope
        radii at 1,000 and at 2,000 periods
  results/131_round4_families/counts.json              two counts only: of the 64 earliest
        deciding orbits of lists N2 and N3, how many have fewer than 40 turns of the slower
        rhythm in 2,000 periods (a linear quantity of the orbit; no neighbour, no radius)
No list, label or pilot file of a round-4 family is read; no orbit is integrated.

PREPILOT_LOCK_ROUND4.md, section 11, row S8: "H1 and H2 for lists of 48 and of 32 orbits with
the share of orbits below 40 turns that the probes show, and with one family that loses no
neighbour | H1, H2 | the chance of each H2 word; that H1 is a guard | the protocol sentences
that state these chances".  Section 7 (E27-4; PL-52; PL-61): H1 is read with bounds.

The statistics are those of r4_stats.py: horizon_change, h1 (median_with_bounds) and h2 (10,000
resamples of the orbits of a list).

READINGS taken here (REPORT.md lists them with their reasons):
  R1  a list of 48 is the two horizon lists of N2 and N3 pooled (24 + 24); 32 is the pooled
      list after cut 3 (16 + 16); 24 and 16 are one family alone, the case in which the
      conditions of section 7 leave the other family out
  R2  model A: the orbits of a list are drawn in two stages from the 16 development orbits
  R3  model B, "the share of orbits below 40 turns that the probes show": the share is that of
      counts.json for the 64 earliest deciding orbits of N2 and of N3, pooled; that share of a
      list (rounded to a whole number) is drawn in two stages from the development orbits with
      fewer than 40 turns, the rest from the others
  R4  model C, "one family that loses no neighbour": half of the list has a change of 0 and no
      neighbour lost or gained; the other half is drawn as in model A
  R5  model D (made-up; shows the reading with bounds): as model A, and a stated share of the
      orbits of the list is made to leave its planned rungs below: it enters as a bound below,
      with the change from its radius at 2,000 periods to its lowest planned rung; its lost
      neighbours are left as measured
  R6  the record at hand gives one doubling below the registered horizon (1,000 to 2,000
      periods); it is used for the size of H1 only, as a second pool with 172 orbits of 20 to
      40 turns, and is no substitute for the step from 2,000 to 32,000 periods

Run (about 3 minutes on 4 processes):
  PYTHONDONTWRITEBYTECODE=1 .env/bin/python -B experiments/134_round4_sims/s8_horizon.py
"""
import argparse
import json
import math
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sims_common as C  # noqa: E402

SEED = [20270104, 134, 8]
N_LISTS = 2000
N_BOOT = 10000
SIZES = (48, 32, 24, 16)
HZ = C.ROOT / "results" / "130_round4_design" / "horizon"
LONG = HZ / "long_orbits.csv"
INHAND = HZ / "inhand_orbits.csv"
COUNTS = C.ROOT / "results" / "131_round4_families" / "counts.json"
BOUND_SHARES = (0.10, 0.25, 0.40, 0.50, 0.60)
MODELS = ("A", "B", "C") + tuple(f"D{int(100 * u)}" for u in BOUND_SHARES)
_DATA = None


def development_orbits():
    """The 16 orbits of the development horizon run, with the quantities that H1 and H2 read."""
    st = C.stats()
    out = []
    for r in C.read_csv(LONG):
        rungs = [float(v) for v in r["rung_distances"].split()]
        rho = {h: float(r[f"rho50_{h}"]) for h in (2000, 8000, 32000)}
        code = {h: int(r[f"code_{h}"]) for h in (2000, 8000, 32000)}
        if code[2000] != 0:
            raise SystemExit(f"{r['orbit']}: censored at 2,000 periods; such an orbit gets no plan")
        nreg = {h: int(r[f"n_regular_{h}"]) for h in (2000, 4000, 8000, 16000, 32000)}
        first = int(r["lost_2000_4000"]) - int(r["gained_2000_4000"]) + int(r["lost_4000_8000"]) - int(r["gained_4000_8000"])
        second = int(r["lost_8000_16000"]) - int(r["gained_8000_16000"]) + int(r["lost_16000_32000"]) - int(r["gained_16000_32000"])
        if first != nreg[2000] - nreg[8000] or second != nreg[8000] - nreg[32000]:
            raise SystemExit(f"{r['orbit']}: the lost and gained neighbours do not add up to the change of the regular neighbours")
        change, kind = st.horizon_change(rho[2000], [(rho[8000], code[8000]), (rho[32000], code[32000])], rungs[0], rungs[-1])
        out.append({"orbit": r["orbit"], "set": r["set"], "turns": float(r["turns_min_2000"]), "change": change, "kind": kind,
                    "bound_below_if_it_left": math.log10(rungs[0] / rho[2000]), "first": first, "second": second,
                    "planned_rungs": len(rungs)})
    return out


def data():
    global _DATA
    if _DATA is None:
        orbs = development_orbits()
        c = json.loads(COUNTS.read_text())["lists"]
        probe = {s: (int(c[s + "_test"]["cost_figures_of_the_earliest_deciding_orbits"]["n_with_fewer_than_40_turns"]),
                     int(c[s + "_test"]["cost_figures_of_the_earliest_deciding_orbits"]["n"])) for s in ("N2", "N3")}
        ih = [r for r in C.read_csv(INHAND) if r["in_scope"] == "1" and r["dlog_1000_2000"] not in ("", "nan")]
        _DATA = {"orbs": orbs, "probe": probe,
                 "inhand_change": np.array([float(r["dlog_1000_2000"]) for r in ih]),
                 "inhand_turns": np.array([float(r["turns_min_2000"]) for r in ih]),
                 "inhand_codes_inside": all(int(float(r["code_1000"])) == 0 and int(float(r["code_2000"])) == 0 for r in ih)}
    return _DATA


def n_short(size):
    """The whole number of orbits of a list with fewer than 40 turns, at the pooled share of the probes."""
    p = data()["probe"]
    return int(round(size * (p["N2"][0] + p["N3"][0]) / (p["N2"][1] + p["N3"][1])))


def draw_list(model, size, rng):
    """(change, kind, first, second) arrays of one simulated list."""
    d = data()
    orbs = d["orbs"]
    short = np.array([i for i, o in enumerate(orbs) if o["turns"] < 40.0])
    long_ = np.array([i for i, o in enumerate(orbs) if o["turns"] >= 40.0])
    n_zero = 0
    if model == "B":
        k = n_short(size)
        idx = np.concatenate([short[C.two_stage(rng, len(short), k)], long_[C.two_stage(rng, len(long_), size - k)]])
    elif model == "C":
        n_zero = size // 2
        idx = C.two_stage(rng, len(orbs), size - n_zero)
    else:
        idx = C.two_stage(rng, len(orbs), size)
    change = np.array([orbs[i]["change"] for i in idx] + [0.0] * n_zero)
    kind = [orbs[i]["kind"] for i in idx] + ["value"] * n_zero
    first = np.array([orbs[i]["first"] for i in idx] + [0] * n_zero, float)
    second = np.array([orbs[i]["second"] for i in idx] + [0] * n_zero, float)
    if model.startswith("D"):
        u = int(model[1:]) / 100.0
        left = rng.permutation(size)[: int(round(u * size))]
        for j in left:
            change[j] = orbs[idx[j]]["bound_below_if_it_left"]
            kind[j] = "bound_below"
    return change, kind, first, second


def run_case(args):
    model, size, n_lists, n_boot = args
    st = C.stats()
    mi = MODELS.index(model)
    rng = np.random.default_rng(SEED + [mi, size, 0])
    rng_boot = np.random.default_rng(SEED + [mi, size, 1])
    h1 = {"inside": 0, "beyond": 0}
    words = {None: 0, "at most": 0, "at least": 0, "neither side": 0}
    h2 = {"shrinking": 0, "not shrinking": 0, "not decided": 0, "not read": 0}
    M, q = np.zeros(n_lists), []
    for i in range(n_lists):
        change, kind, first, second = draw_list(model, size, rng)
        a = st.h1(change, kind)
        h1["inside" if a["met"] else "beyond"] += 1
        words[a["M_words"]] += 1
        M[i] = a["M"]
        b = st.h2(first, second, rng=rng_boot, n_boot=n_boot)
        h2[b["word"]] += 1
        if b["q"] is not None:
            q.append(b["q"])
    return {"model": model, "orbits": size, "lists": n_lists, "resamples_of_H2": n_boot, "H1": h1,
            "H1_median_printed": {("as it is" if k is None else k): v for k, v in words.items()},
            "M": {"median": float(np.median(M)), "lowest": float(M.min()), "highest": float(M.max())},
            "H2": h2, "q_of_the_lists_read": {"n": len(q), "median": float(np.median(q)) if q else None},
            "orbits_below_40_turns_in_a_list": n_short(size) if model == "B" else None}


def run_inhand(args):
    size, n_lists, mix = args
    st = C.stats()
    d = data()
    rng = np.random.default_rng(SEED + [99, size, int(mix)])
    ch, turns = d["inhand_change"], d["inhand_turns"]
    short, long_ = np.flatnonzero(turns < 40.0), np.flatnonzero(turns >= 40.0)
    inside = 0
    M = np.zeros(n_lists)
    for i in range(n_lists):
        if mix:
            k = n_short(size)
            idx = np.concatenate([short[C.two_stage(rng, len(short), k)], long_[C.two_stage(rng, len(long_), size - k)]])
        else:
            idx = C.two_stage(rng, len(ch), size)
        a = st.h1(ch[idx], ["value"] * size)
        inside += bool(a["met"])
        M[i] = a["M"]
    return {"orbits": size, "lists": n_lists, "mix_of_the_probes": bool(mix), "median_at_least_minus_0.05": int(inside),
            "M": {"median": float(np.median(M)), "lowest": float(M.min()), "highest": float(M.max())}}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(C.OUT / "S8"))
    ap.add_argument("--lists", type=int, default=N_LISTS)
    ap.add_argument("--resamples", type=int, default=N_BOOT)
    ap.add_argument("--processes", type=int, default=4)
    a = ap.parse_args()
    if a.processes > 4:
        sys.exit("at most 4 processes")
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    st = C.stats()
    d = data()
    orbs = d["orbs"]
    full_h1 = st.h1([o["change"] for o in orbs], [o["kind"] for o in orbs])
    full_h2 = st.h2([o["first"] for o in orbs], [o["second"] for o in orbs], rng=np.random.default_rng(SEED + [1000]), n_boot=a.resamples)
    tasks = [(m, s, a.lists, a.resamples) for m in MODELS for s in SIZES if not (m == "C" and s in (24, 16))]
    t0 = time.time()
    with Pool(a.processes) as pool:
        cases = pool.map(run_case, tasks, chunksize=1)
        inhand = pool.map(run_inhand, [(s, 10 * a.lists, mix) for s in SIZES for mix in (0, 1)], chunksize=1)
    wall = time.time() - t0

    def find(model, size):
        return next(c for c in cases if c["model"] == model and c["orbits"] == size)

    def shares(c, key, names):
        return {n: c[key][n] / c["lists"] for n in names}

    figures = {}
    for s in (48, 32):
        figures[str(s)] = {m: {"H1_inside": find(m, s)["H1"]["inside"] / a.lists,
                               "H2": shares(find(m, s), "H2", ("shrinking", "not shrinking", "not decided", "not read"))} for m in ("A", "B", "C")}
    js = {"simulation": "S8", "lists_per_case": a.lists, "resamples_of_H2_per_list": a.resamples,
          "development_orbits": orbs,
          "development_orbits_below_40_turns": [o["orbit"] for o in orbs if o["turns"] < 40.0],
          "development_orbits_that_left_their_planned_rungs": int(sum(o["kind"] != "value" for o in orbs)),
          "the_16_development_orbits_as_one_list": {"H1": full_h1, "H2": full_h2},
          "share_below_40_turns_of_the_probes": {"N2": d["probe"]["N2"], "N3": d["probe"]["N3"],
                                                 "pooled": (d["probe"]["N2"][0] + d["probe"]["N3"][0]) / (d["probe"]["N2"][1] + d["probe"]["N3"][1])},
          "cases": cases, "record_at_hand_1000_to_2000_periods": {"orbits": int(len(d["inhand_change"])),
                                                                  "orbits_below_40_turns": int((d["inhand_turns"] < 40.0).sum()),
                                                                  "every_radius_inside_the_ladder": d["inhand_codes_inside"], "lists": inhand},
          "figures_for_the_protocol": figures,
          "consequence": "the protocol sentences that state these chances (lock section 11, row S8); no bar and no word moves",
          "sha256_data": {str(p.relative_to(C.ROOT)): C.sha(p) for p in (LONG, INHAND, COUNTS)}}
    (out / "s8_summary.json").write_text(json.dumps(js, indent=1) + "\n")

    what = {"A": "A: drawn from the 16 development orbits", "B": "B: with the share below 40 turns of the probes", "C": "C: one family loses no neighbour"}
    what.update({f"D{int(100 * u)}": f"D: {int(100 * u)} % of the orbits made to leave their planned rungs below" for u in BOUND_SHARES})
    md = ["# Simulation S8: H1 with bounds and H2 on simulated horizon lists", "",
          "Written by `experiments/134_round4_sims/s8_horizon.py`. Development data and made-up orbits only; hindsight; no verdict attaches to any number.", "",
          "## The 16 orbits of the development horizon run", "",
          C.table(["Orbit", "Turns of the slower rhythm in 2,000 periods", "Planned rungs", "Change of log10 rho_50, 2,000 to 32,000 (dex)", "Enters as",
                   "Net neighbours lost, 2,000 to 8,000", "8,000 to 32,000", "Bound if it had left below (dex)"],
                  [[o["orbit"], f"{o['turns']:.1f}", o["planned_rungs"], f"{o['change']:+.4f}", o["kind"], o["first"], o["second"], f"{o['bound_below_if_it_left']:+.3f}"]
                   for o in orbs]), "",
          f"As one list of 16: H1 median {full_h1['M']:+.4f} dex, {'inside' if full_h1['met'] else 'beyond'} the limit; smaller {full_h1['smaller']}, equal {full_h1['equal']}, "
          f"larger {full_h1['larger']}. H2: {full_h2['N1']} net losses in the first step, {full_h2['N2']} in the second, ratio "
          + (f"{full_h2['q']:.3f}, interval [{full_h2['interval'][0]:.3f}, {full_h2['interval'][1]:.3f}], word \"{full_h2['word']}\"." if full_h2["read"] else "not read.")
          + f" No development orbit left its planned rungs. {sum(o['turns'] < 40.0 for o in orbs)} of the 16 have fewer than 40 turns.", "",
          f"Share of orbits below 40 turns among the 64 earliest deciding orbits of the lists (counts.json): N2 {d['probe']['N2'][0]} of {d['probe']['N2'][1]}, "
          f"N3 {d['probe']['N3'][0]} of {d['probe']['N3'][1]}; pooled {js['share_below_40_turns_of_the_probes']['pooled']:.3f}.", "",
          f"## Simulated lists: {a.lists:,} per case, {a.resamples:,} resamples for the interval of H2 in each", "",
          C.table(["Model", "Orbits in the list", "H1 inside the limit", "H1 beyond", "Median printed 'at most'", "Median M over the lists: median (lowest to highest)",
                   "H2 shrinking", "H2 not shrinking", "H2 not decided", "H2 not read (fewer than 30 net losses)"],
                  [[what[c["model"]], c["orbits"], f"{c['H1']['inside'] / c['lists']:.3f}", f"{c['H1']['beyond'] / c['lists']:.3f}",
                    f"{(c['H1_median_printed']['at most'] + c['H1_median_printed']['neither side']) / c['lists']:.3f}",
                    f"{c['M']['median']:+.4f} ({c['M']['lowest']:+.4f} to {c['M']['highest']:+.4f})"]
                   + [f"{c['H2'][w] / c['lists']:.3f}" for w in ("shrinking", "not shrinking", "not decided", "not read")] for c in cases]), "",
          "## The record at hand, 1,000 to 2,000 periods (one doubling below the registered horizon): the size reading only", "",
          C.table(["Orbits in the list", "Mix of turns", "Lists", "Median change at least -0.05 dex", "Median over the lists: median (lowest to highest)"],
                  [[c["orbits"], "that of the probes" if c["mix_of_the_probes"] else "as the record", f"{c['lists']:,}", f"{c['median_at_least_minus_0.05'] / c['lists']:.4f}",
                    f"{c['M']['median']:+.4f} ({c['M']['lowest']:+.4f} to {c['M']['highest']:+.4f})"] for c in inhand]), ""]
    (out / "s8_tables.md").write_text("\n".join(md))
    sums = C.write_sums(out, ["s8_summary.json", "s8_tables.md"])
    (out / "s8_run_log.json").write_text(json.dumps({"wall_seconds": round(wall, 1), "ended_utc": time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime()),
                                                       "r4_stats_version": st.VERSION, "sha256_r4_stats_when_loaded": C.stats_sha_when_loaded(),
                                                       "sha256_script": C.sha(__file__), "sha256_sims_common": C.sha(Path(__file__).parent / "sims_common.py"),
                                                       "numpy": np.__version__, "sha256_outputs": sums}, indent=1) + "\n")
    print("\n".join(md))
    print(json.dumps(sums, indent=1))


if __name__ == "__main__":
    main()

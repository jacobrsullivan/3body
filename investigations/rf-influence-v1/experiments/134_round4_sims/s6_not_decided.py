"""Round 4, simulation S6: how often a bar is "not decided within the recomputation tolerance".

STATUS: DEVELOPMENT PHASE of round 4 (27 December 2026); written by an AI research agent (task
label `simulations`). Development data only (the 855 in-scope orbits of rounds 1 to 3; forms R
and V with seed 1 and the seed-2 cloud from results/132_round4_rule/dev_per_orbit.csv; the
second code with the text's directions from results/136_round4_second_code/). No list, label or
pilot file of a round-4 family is read; no orbit is integrated.

PREPILOT_LOCK_ROUND4.md, section 11, row S6: "The share of simulated sets with a bar not decided
under the five evaluations, with second code and seed-2 cloud on development orbits | all |
whether 'not decided' is rare | nothing; a share above 0.20 is stated as a limit beside the bar".
The five evaluations (section 5, 4.8): library seed 1; second code seed 1; library times
1 - T_own; times 1 + T_own; library seed-2 cloud; T_own = 1.11 %.

Every statistic is formed by r4_stats.py (form_bars, t3_opponents, set_opponent, control_k,
bar_c, decide_over_five).

READINGS taken here (REPORT.md lists them with their reasons):
  R1  stand-in sets and samples as in simulation S1 (one development set on its stored ladder;
      at least 32 orbits; two-stage draws of 64 and of 48)
  R2  T3 is simulated on the two sets that have three labels and an opponent fixed by the lock
      (round-3 sets L and U, rule Q with 10 coefficients and rule N), with the band that
      simulation S3 gave for the quota. A sample drawn with replacement would hold an orbit
      twice, and the fit "without the scored orbit" would then hold its twin; T3 is therefore
      read on samples without replacement: 48 of the 64 (Generator.choice, sorted), and the 64
      themselves (one reading)
  R3  K and C as in simulation S5 (32 orbits, two-stage draws)
  R4  "a share above 0.20": read per bar, form, stand-in set and size; the largest share of
      each bar is the figure set against 0.20

Run (about 3 minutes on 4 processes; simulation S3 must have been run):
  PYTHONDONTWRITEBYTECODE=1 .env/bin/python -B experiments/134_round4_sims/s6_not_decided.py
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
import s5_controls as S5  # noqa: E402

SEED = [20270104, 134, 6]
N_SAMPLES = 20000
N_T3 = 2000
QUOTAS = (64, 48)
MIN_POOL = 32
LIMIT = 0.20
SET_ORDER = C.R3_SETS + C.DEV_SETS
S3_BAND = C.OUT / "S3" / "s3_band.json"
_SETS = None


def sets():
    global _SETS
    if _SETS is None:
        _SETS = C.stand_in_sets()
    return _SETS


def run_t1_t2(args):
    name, quota, n_samples = args
    st = C.stats()
    s = sets()[name]
    rng = np.random.default_rng(SEED + [0, SET_ORDER.index(name), quota])
    cnt = {f: {"T1": {"met": 0, "not met": 0, "not decided": 0, "uninformative": 0},
               "T2": {"met": 0, "not met": 0, "not decided": 0, "could not be tested": 0},
               "T1_not_decided_because_evaluations_3_or_4_differ_alone": 0} for f in C.FORMS}
    any_nd = 0
    for _ in range(n_samples):
        idx = C.two_stage(rng, s.n, quota)
        cv = s.subset_curves(idx)
        nd = False
        for f in C.FORMS:
            fb = st.form_bars(cv, s.radii_of(f, idx))
            cnt[f]["T1"][fb["T1"]["word"]] += 1
            cnt[f]["T2"][fb["T2"]["word"]] += 1
            o = [e["outcome"] for e in fb["T1"]["evaluations"]]
            cnt[f]["T1_not_decided_because_evaluations_3_or_4_differ_alone"] += (
                fb["T1"]["word"] == "not decided" and o[0] == o[1] == o[4])
            nd = nd or fb["T1"]["word"] == "not decided" or fb["T2"]["word"] == "not decided"
        any_nd += nd
    return {"set": name, "quota": quota, "samples": n_samples, "forms": cnt, "samples_with_T1_or_T2_of_a_form_not_decided": int(any_nd)}


def run_t3(args):
    name, quota, n_samples, band = args
    st = C.stats()
    s = sets()[name]
    rng = np.random.default_rng(SEED + [1, SET_ORDER.index(name), quota])
    words = ("ahead", "level", "behind", "not decided", "could not be tested", "not read")
    cnt = {f: {w: 0 for w in words} for f in C.FORMS}
    n = 1 if quota == s.n else n_samples
    for _ in range(n):
        idx = np.arange(s.n) if quota == s.n else np.sort(rng.choice(s.n, quota, replace=False))
        cv = s.subset_curves(idx)
        opp = st.set_opponent(cv, st.t3_opponents(cv.rho50, cv.code, s.lab[idx], s.lab[idx], "quadratic"))
        for f in C.FORMS:
            fb = st.form_bars(cv, s.radii_of(f, idx), opponent=opp, band=band)
            cnt[f][fb["T3"]["word"]] += 1
    return {"set": name, "quota": quota, "samples": n, "band": band, "forms": cnt}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(C.OUT / "S6"))
    ap.add_argument("--samples", type=int, default=N_SAMPLES)
    ap.add_argument("--t3-samples", type=int, default=N_T3)
    ap.add_argument("--processes", type=int, default=4)
    a = ap.parse_args()
    if a.processes > 4:
        sys.exit("at most 4 processes")
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    st = C.stats()
    s3 = json.loads(S3_BAND.read_text())
    if not s3.get("registered_number_of_samples"):
        sys.exit("results/134_round4_sims/S3/s3_band.json is not the registered run of simulation S3")
    bands = {q: s3["band_per_quota"][str(q)]["band"] for q in QUOTAS}
    S = sets()
    names = [n for n in SET_ORDER if S[n].n >= MIN_POOL]
    t0 = time.time()
    with Pool(a.processes) as pool:
        t12 = pool.map(run_t1_t2, [(n, q, a.samples) for n in names for q in QUOTAS], chunksize=1)
        t3 = pool.map(run_t3, [(n, q, a.t3_samples, bands[q]) for n in ("L", "U") for q in QUOTAS], chunksize=1)
    # K and C (one process)
    pools = {"L and devL": S["L"].all_records + S["devL"].all_records, "L": S["L"].all_records, "devL": S["devL"].all_records}
    K = {}
    for pi, (name, recs) in enumerate(pools.items()):
        K[name] = S5.simulate_k(S5.LagrangePool(recs), np.random.default_rng(SEED + [2, pi]), a.samples, C.two_stage)
    Cb = S5.simulate_c(S["U"], np.random.default_rng(SEED + [3, 0]), a.samples, C.two_stage)
    wall = time.time() - t0

    largest = {}

    def note(bar, share, where):
        if bar not in largest or share > largest[bar]["share"]:
            largest[bar] = {"share": share, "where": where}

    for c in t12:
        for f in C.FORMS:
            note("T1", c["forms"][f]["T1"]["not decided"] / c["samples"], f"set {c['set']}, {c['quota']} orbits, form {f}")
            note("T2", c["forms"][f]["T2"]["not decided"] / c["samples"], f"set {c['set']}, {c['quota']} orbits, form {f}")
    for c in t3:
        for f in C.FORMS:
            note("T3", c["forms"][f]["not decided"] / c["samples"], f"set {c['set']}, {c['quota']} orbits, form {f}, band {c['band']}")
    for n, k in K.items():
        for f in C.FORMS:
            note("K", k["words"][f]["not decided"] / k["samples"], f"pool {n}, form {f}")
    note("C", Cb["words"]["not decided"] / Cb["samples"], "set U")
    for b in largest.values():
        b["above_0.20"] = bool(b["share"] > LIMIT)
    js = {"simulation": "S6", "samples_per_case": a.samples, "samples_T3_at_48": a.t3_samples, "T_own": C.T_OWN, "bands_of_S3": {str(q): b for q, b in bands.items()},
          "sha256_s3_band_json": C.sha(S3_BAND), "T1_T2": t12, "T3": t3, "K": K, "C": Cb, "largest_share_not_decided_per_bar": largest,
          "limit": LIMIT, "bars_with_a_share_above_the_limit": [b for b, v in largest.items() if v["above_0.20"]],
          "consequence": "nothing; a share above 0.20 is stated as a limit beside the bar (lock section 11, row S6)",
          "sha256_data": {str(p.relative_to(C.ROOT)): C.sha(p) for p in (C.DEV_TABLE, C.SECOND_TABLE)}}
    (out / "s6_summary.json").write_text(json.dumps(js, indent=1) + "\n")

    def sh(n, tot):
        return f"{n / tot:.4f}"

    md = ["# Simulation S6: the share of simulated sets with a bar not decided under the five evaluations", "",
          "Written by `experiments/134_round4_sims/s6_not_decided.py`. Development data only; hindsight; no verdict attaches to any number.", "",
          "## The largest share per bar", "",
          C.table(["Bar", "Largest share 'not decided'", "Where", "Above 0.20"],
                  [[b, f"{v['share']:.4f}", v["where"], "YES" if v["above_0.20"] else "no"] for b, v in largest.items()]), ""]
    for q in QUOTAS:
        md += [f"## T1 and T2, {q} orbits, {a.samples:,} two-stage samples per set", "",
               "T1: met / not met / not decided / uninformative (evaluation 1 split). T2: met / not met / not decided / order could not be tested.", "",
               C.table(["Set", "T1 form R", "T1 form V", "T2 form R", "T2 form V", "T1 or T2 of a form not decided"],
                       [[c["set"]] + [" / ".join(sh(c["forms"][f]["T1"][w], c["samples"]) for w in ("met", "not met", "not decided", "uninformative")) for f in C.FORMS]
                        + [" / ".join(sh(c["forms"][f]["T2"][w], c["samples"]) for w in ("met", "not met", "not decided", "could not be tested")) for f in C.FORMS]
                        + [sh(c["samples_with_T1_or_T2_of_a_form_not_decided"], c["samples"])] for c in t12 if c["quota"] == q]), ""]
    md += ["## T3 on sets L and U with the band of simulation S3", "",
           "ahead / level / behind / not decided / could not be tested. At 64 orbits the sample is the set itself (one reading).", "",
           C.table(["Set", "Orbits", "Band", "Samples", "Form R", "Form V"],
                   [[c["set"], c["quota"], c["band"], c["samples"]]
                    + [" / ".join(sh(c["forms"][f][w], c["samples"]) for w in ("ahead", "level", "behind", "not decided", "could not be tested")) for f in C.FORMS]
                    for c in t3]), "",
           f"## The control check (32 Lagrange orbits) and bar C (32 orbits of set U), {a.samples:,} two-stage samples", "",
           C.table(["Bar", "Pool", "Form R: not decided", "Form V: not decided"],
                   [["K", n, sh(k["words"]["R"]["not decided"], k["samples"]), sh(k["words"]["V"]["not decided"], k["samples"])] for n, k in K.items()]
                   + [["C", "U", sh(Cb["words"]["not decided"], Cb["samples"]) + " (one bar for both forms)", ""]]), ""]
    (out / "s6_tables.md").write_text("\n".join(md))
    sums = C.write_sums(out, ["s6_summary.json", "s6_tables.md"])
    (out / "s6_run_log.json").write_text(json.dumps({"wall_seconds": round(wall, 1), "ended_utc": time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime()),
                                                       "r4_stats_version": st.VERSION, "sha256_r4_stats_when_loaded": C.stats_sha_when_loaded(),
                                                       "sha256_script": C.sha(__file__), "sha256_sims_common": C.sha(Path(__file__).parent / "sims_common.py"),
                                                       "sha256_s5_controls": C.sha(Path(__file__).parent / "s5_controls.py"),
                                                       "numpy": np.__version__, "sha256_outputs": sums}, indent=1) + "\n")
    print("\n".join(md))
    print(json.dumps(sums, indent=1))


if __name__ == "__main__":
    main()

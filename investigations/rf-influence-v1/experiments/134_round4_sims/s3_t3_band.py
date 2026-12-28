"""Round 4, simulation S3: the band of T3 per quota, by the rule of the pre-pilot lock.

STATUS: written in the DEVELOPMENT PHASE of round 4 (27 December 2026) by an AI research agent
(task label `simulations`). It reads development data only: the round-3 test sets L and U (since
LOGBOOK.md entry 24 development data) and the development table of experiment 132. It opens no
list, label or pilot file of a round-4 family and integrates no orbit.

What it computes is fixed by PREPILOT_LOCK_ROUND4.md, section 11, row S3 (PL-40; PL-50), and
LOGBOOK.md entry 27, decision 1:

  stand-in families   round-3 test sets L and U, 64 in-scope orbits each, as `load_set` of
                      `stat_review_cases.py` reads and pairs them (imported, not copied)
  opponents           rule Q, all terms of degree at most 2 in three labels (10 coefficients),
                      and rule N with 6 neighbours, each fitted without the scored orbit
  null (c)            a copy of rule Q fitted on a resample of the fitted orbits, against the
                      opponent; generator default_rng([20270104, 73, f, q])
  null (d)            each registered form (g = 0 form R, g = 1 form V) with the sign of every
                      orbit's difference to the opponent drawn at random; generator
                      default_rng([20270104, 73, f, q, g])
  f = 0 for L, 1 for U; q = 64 or 48; 20,000 samples per null, family and quota
  band of a quota     the smallest of 0.03, 0.04, 0.05, 0.06, 0.08 at which every null reads
                      "level" in at least 16,000 of 20,000 samples on both families; if there is
                      none, the words "ahead" and "behind" are withdrawn

The statistics are those of the pipeline's own module `experiments/137_round4_test/r4_stats.py`
(near_pairs, pairs_right, standardise, t3_design, t3_opponents, choose_opponent, t3_word). One
piece is not in that module and is written here, marked STAND-IN: the copy of rule Q of null (c),
which the lock solves "by `numpy.linalg.lstsq` without the fallback of 4.4".

`--check N` compares, on the first N samples of every stream, the whole numbers of this script
with those formed by the functions of `stat_review_cases.py` (fit_q, fit_n, right, near), the
computation that the lock names (`t3_block`).

Run (about 15 minutes on 4 processes):
  PYTHONDONTWRITEBYTECODE=1 .env/bin/python -B experiments/134_round4_sims/s3_t3_band.py
Other output folder (for a comparison run):  --out /some/folder
Fewer samples (not the registered number; the output says so):  --samples 500
"""
import argparse
import csv
import hashlib
import json
import os
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "experiments" / "137_round4_test"))

import r4_stats as st  # noqa: E402  (the pipeline's statistics module)
import stat_review_cases as src  # noqa: E402  (load_set and, for --check, the worked-case functions)

SEED_HEAD = [20270104, 73]
FAMILIES = {"L": 0, "U": 1}
LABELS = {"L": [("beta", float), ("q", np.log10), ("e", float)],
          "U": [("q_in", float), ("q_out", float), ("X", np.log10)]}
QUOTAS = (64, 48)
FORMS = {"R": 0, "V": 1}
N_SAMPLES = 20000
NEEDED = 16000
BANDS = st.T3_BANDS
DEFAULT_OUT = ROOT / "results" / "134_round4_sims" / "S3"
DATA = ["results/110_round3_test/test_run/L/orbit_table.csv", "results/110_round3_test/test_run/L/share_curves.csv",
        "results/110_round3_test/test_run/U/orbit_table.csv", "results/110_round3_test/test_run/U/share_curves.csv",
        "results/132_round4_rule/dev_per_orbit.csv"]
CODE = ["experiments/134_round4_sims/stat_review_cases.py", "experiments/137_round4_test/r4_stats.py",
        "experiments/134_round4_sims/s3_t3_band.py"]


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


# The checksums of the code are read when the modules are loaded, so that the log names the files
# that were run. They go into s3_run_log.json and not into the registered output: the output
# then has one checksum for as long as the code gives the same whole numbers.
CODE_SHA_AT_START = {p: sha(ROOT / p) for p in CODE}


class Family:
    """One stand-in family as `load_set` gives it, in the arrays that r4_stats reads."""

    def __init__(self, name):
        self.name = name
        self.orbs = src.load_set(name, LABELS[name])
        n = len(self.orbs)
        if n != 64:
            raise SystemExit(f"set {name}: {n} in-scope orbits, 64 expected")
        self.rungs = self.orbs[0]["rungs"]
        for o in self.orbs:
            if not np.array_equal(o["rungs"], self.rungs):
                raise SystemExit(f"set {name}: orbit {o['id']} is not on the stored ladder of the set")
        self.rho50 = np.array([o["rho50"] for o in self.orbs])
        self.code = np.array([o["code"] for o in self.orbs], int)
        self.lab = np.array([o["lab"] for o in self.orbs], float)
        self.yes = np.stack([o["yes"] for o in self.orbs])
        self.near = st.near_pairs(self.rungs, self.rho50)
        self.pairs = self.near.sum(axis=1).astype(np.int64)
        self.lr = np.log10(self.rho50)
        self.P = {"R": np.array([o["R"] for o in self.orbs]), "V": np.array([o["V"] for o in self.orbs])}

    def right(self, sub, radius):
        """Near pairs right, per orbit of the sample `sub`, of the radii `radius` (one per orbit)."""
        return st.pairs_right(self.rungs, self.yes[sub], self.near[sub], radius)

    def opponents(self, sub):
        """Rule Q and rule N for every orbit of the sample, fitted on the other orbits of the
        sample with a radius inside the ladder (r4_stats.t3_opponents, design "quadratic")."""
        opp = st.t3_opponents(self.rho50[sub], self.code[sub], self.lab[sub], self.lab[sub], "quadratic")
        if opp["q_took_n"].any():
            raise SystemExit(f"set {self.name}: rule Q fell back to rule N on a sample; the lock's S3 "
                             "computation (t3_block) has no fallback, so the two would differ")
        rq, rn = self.right(sub, opp["Q"]), self.right(sub, opp["N"])
        which = st.choose_opponent(rq.sum(), rn.sum())
        return rq, rn, which

    def copy_of_rule_q(self, fit_resampled, target):
        """STAND-IN (not in r4_stats.py): the copy of rule Q of null (c). Lock, row S3: "the copy
        of rule Q on a resample of them of the same number, drawn with replacement ...; each fit
        standardises the labels over the orbits it uses, and the copy is solved by
        `numpy.linalg.lstsq` without the fallback of 4.4."  Standardising and design are those of
        r4_stats; only the solve without the fallback is written here."""
        z = st.standardise(self.lab, fit_resampled)
        A = st.t3_design(z, "quadratic")
        coef = np.linalg.lstsq(A[fit_resampled], self.lr[fit_resampled], rcond=None)[0]
        return 10.0 ** float(A[target] @ coef)


def draw_sample(rng, quota):
    """Lock, row S3: "at 64 orbits the sample is the 64 orbits; at 48 orbits it is 48 of the 64,
    drawn without replacement (`Generator.choice(64, 48, replace=False)`, sorted)"."""
    if quota == 64:
        return np.arange(64)
    return np.sort(rng.choice(64, quota, replace=False))


def run_null_c(args):
    name, quota, n_samples = args
    fam = Family(name)
    rng = np.random.default_rng(SEED_HEAD + [FAMILIES[name], quota])
    full = fam.opponents(np.arange(64)) if quota == 64 else None
    num = np.zeros(n_samples, np.int64)
    den = np.zeros(n_samples, np.int64)
    opp_q = 0
    for s in range(n_samples):
        sub = draw_sample(rng, quota)
        rq, rn, which = full if quota == 64 else fam.opponents(sub)
        inside = fam.code[sub] == 0
        a = 0
        for k, i in enumerate(sub):
            oth = sub[inside & (sub != i)]
            res = oth[rng.integers(0, len(oth), len(oth))]
            a += int(fam.right(sub[k:k + 1], np.array([fam.copy_of_rule_q(res, i)]))[0])
        num[s] = a - int(rq.sum() if which == "Q" else rn.sum())
        den[s] = int(fam.pairs[sub].sum())
        opp_q += which == "Q"
    return {"null": "c", "family": name, "quota": quota, "form": None, "num": num, "den": den, "opponent_Q": int(opp_q)}


def run_null_d(args):
    name, quota, form, n_samples = args
    fam = Family(name)
    rng = np.random.default_rng(SEED_HEAD + [FAMILIES[name], quota, FORMS[form]])
    full = fam.opponents(np.arange(64)) if quota == 64 else None
    num = np.zeros(n_samples, np.int64)
    den = np.zeros(n_samples, np.int64)
    opp_q = 0
    rf_all = fam.right(np.arange(64), fam.P[form])
    for s in range(n_samples):
        sub = draw_sample(rng, quota)
        rq, rn, which = full if quota == 64 else fam.opponents(sub)
        c = rf_all[sub] - (rq if which == "Q" else rn)
        signs = 2 * rng.integers(0, 2, len(sub)) - 1
        num[s] = int((signs * c).sum())
        den[s] = int(fam.pairs[sub].sum())
        opp_q += which == "Q"
    return {"null": "d", "family": name, "quota": quota, "form": form, "num": num, "den": den, "opponent_Q": int(opp_q)}


def run_task(task):
    return run_null_c(task[1:]) if task[0] == "c" else run_null_d(task[1:])


# ------------------------------------------------------------------ the worked-case functions
def reference_sample_c(fam, rng, quota):
    """One sample of null (c) with the functions of stat_review_cases.py, written as the loop
    of `t3_block` (case (c)); returns (numerator, denominator)."""
    orbs, lab, lr = fam.orbs, fam.lab, fam.lr
    inside = np.array([o["code"] == 0 for o in orbs])
    pairs = np.array([int(src.near(o).sum()) for o in orbs])
    n = 64
    sub = np.arange(n) if quota == n else np.sort(rng.choice(n, quota, replace=False))
    tot = sum(pairs[i] for i in sub)
    a = b = bn = 0
    for i in sub:
        oth = np.array([j for j in sub if j != i and inside[j]])
        res = oth[rng.integers(0, len(oth), len(oth))]
        a += src.right(orbs[i], 10 ** src.fit_q(lab, lr, res, i))
        b += src.right(orbs[i], 10 ** src.fit_q(lab, lr, oth, i))
        bn += src.right(orbs[i], 10 ** src.fit_n(lab, lr, oth, i))
    return int(a - max(b, bn)), int(tot)


def reference_sample_d(fam, rng, quota, form):
    """One sample of null (d) with the functions of stat_review_cases.py: the sign-flip
    computation of `t3_block` on the orbits of the sample, signs drawn by one call
    integers(0, 2, m) (lock, row S3, PL-50)."""
    orbs, lab, lr = fam.orbs, fam.lab, fam.lr
    inside = np.array([o["code"] == 0 for o in orbs])
    pairs = np.array([int(src.near(o).sum()) for o in orbs])
    n = 64
    sub = np.arange(n) if quota == n else np.sort(rng.choice(n, quota, replace=False))
    rq, rn, rf = [], [], []
    for i in sub:
        oth = np.array([j for j in sub if j != i and inside[j]])
        rq.append(src.right(orbs[i], 10 ** src.fit_q(lab, lr, oth, i)))
        rn.append(src.right(orbs[i], 10 ** src.fit_n(lab, lr, oth, i)))
        rf.append(src.right(orbs[i], orbs[i][form]))
    rq, rn, rf = np.array(rq), np.array(rn), np.array(rf)
    opp = rq if rq.sum() >= rn.sum() else rn
    c = rf - opp
    signs = 2 * rng.integers(0, 2, len(sub)) - 1
    return int((signs * c).sum()), int(pairs[sub].sum())


def check(n_check):
    """The first n_check samples of every stream by both routes; the whole numbers must be equal."""
    out = []
    for name in FAMILIES:
        fam = Family(name)
        for quota in QUOTAS:
            mine = run_null_c((name, quota, n_check))
            rng = np.random.default_rng(SEED_HEAD + [FAMILIES[name], quota])
            ref = [reference_sample_c(fam, rng, quota) for _ in range(n_check)]
            eq = sum(int(mine["num"][k] == ref[k][0] and mine["den"][k] == ref[k][1]) for k in range(n_check))
            out.append({"null": "c", "family": name, "quota": quota, "form": None, "samples": n_check, "equal": eq})
            for form in FORMS:
                mine = run_null_d((name, quota, form, n_check))
                rng = np.random.default_rng(SEED_HEAD + [FAMILIES[name], quota, FORMS[form]])
                ref = [reference_sample_d(fam, rng, quota, form) for _ in range(n_check)]
                eq = sum(int(mine["num"][k] == ref[k][0] and mine["den"][k] == ref[k][1]) for k in range(n_check))
                out.append({"null": "d", "family": name, "quota": quota, "form": form, "samples": n_check, "equal": eq})
    return out


# ------------------------------------------------------------------------------------ reading
def read_levels(num, den):
    """The reading of every sample at every band by r4_stats.t3_word ("level" strictly between)."""
    counts = {str(b): {"level": 0, "ahead": 0, "behind": 0} for b in BANDS}
    for a, n in zip(num.tolist(), den.tolist()):
        for b in BANDS:
            counts[str(b)][st.t3_word(a, 0, n, b)[1]] += 1
    return counts


def band_of(results, quota, n_samples, needed):
    rows = [r for r in results if r["quota"] == quota]
    for b in BANDS:
        if all(r["counts"][str(b)]["level"] >= needed for r in rows):
            return b
    return None


def table(header, rows):
    out = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(DEFAULT_OUT))
    ap.add_argument("--samples", type=int, default=N_SAMPLES)
    ap.add_argument("--processes", type=int, default=4)
    ap.add_argument("--check", type=int, default=0, help="compare the first N samples of every stream with the worked-case functions and stop")
    a = ap.parse_args()
    if os.environ.get("RFI_UNSEAL_LOCKBOX"):
        sys.exit("RFI_UNSEAL_LOCKBOX is set; refusing to run")
    if a.processes > 4:
        sys.exit("at most 4 processes")
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    if a.check:
        res = check(a.check)
        ok = all(r["equal"] == r["samples"] for r in res)
        (out / "s3_check_against_t3_block.json").write_text(json.dumps(
            {"what": "the first N samples of every stream, formed (1) with r4_stats.py by s3_t3_band.py and (2) with fit_q, "
                     "fit_n, right, near of stat_review_cases.py in the loop of t3_block; 'equal' counts the samples whose "
                     "numerator and denominator are the same whole numbers",
             "all_equal": ok, "streams": res, "r4_stats_version": st.VERSION,
             "sha256_code_when_loaded": CODE_SHA_AT_START, "sha256_data": {p: sha(ROOT / p) for p in DATA}}, indent=1) + "\n")
        print(json.dumps(res, indent=1))
        sys.exit(0 if ok else 1)

    n_samples = a.samples
    registered = n_samples == N_SAMPLES
    needed = NEEDED if registered else int(np.ceil(0.8 * n_samples))
    tasks = []
    for q in (48, 64):                      # the long tasks first
        for name in FAMILIES:
            tasks.append(("c", name, q, n_samples))
            for form in FORMS:
                tasks.append(("d", name, q, form, n_samples))
    t0 = time.time()
    with Pool(a.processes) as pool:
        raw = pool.map(run_task, tasks, chunksize=1)
    wall = time.time() - t0
    order = {"c": 0, "d": 1}
    raw.sort(key=lambda r: (-r["quota"], FAMILIES[r["family"]], order[r["null"]], FORMS.get(r["form"], -1)))

    fams = {name: Family(name) for name in FAMILIES}
    full = {}
    for name, fam in fams.items():
        rq, rn, which = fam.opponents(np.arange(64))
        full[name] = {"orbits": 64, "inside_the_ladder": int((fam.code == 0).sum()), "near_pairs": int(fam.pairs.sum()),
                      "right_rule_Q": int(rq.sum()), "right_rule_N": int(rn.sum()), "opponent": which}
        for form in FORMS:
            rf = fam.right(np.arange(64), fam.P[form])
            c = rf - (rq if which == "Q" else rn)
            full[name]["form_" + form] = {"right": int(rf.sum()), "difference": int(c.sum()) / int(fam.pairs.sum()),
                                          "orbits_where_form_and_opponent_differ": int((c != 0).sum())}

    results = []
    with open(out / "s3_samples.csv", "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["null", "family", "quota", "form", "sample", "numerator", "near_pairs"])
        for r in raw:
            d = r["num"] / r["den"]
            results.append({"null": r["null"], "family": r["family"], "quota": r["quota"], "form": r["form"],
                            "generator": SEED_HEAD + [FAMILIES[r["family"]], r["quota"]] + ([] if r["form"] is None else [FORMS[r["form"]]]),
                            "samples": int(len(d)), "mean_difference": float(d.mean()), "sd_of_the_difference": float(d.std()),
                            "samples_with_opponent_rule_Q": r["opponent_Q"], "counts": read_levels(r["num"], r["den"])})
            for k in range(len(d)):
                w.writerow([r["null"], r["family"], r["quota"], r["form"] or "", k, int(r["num"][k]), int(r["den"][k])])

    bands = {}
    for q in QUOTAS:
        b = band_of(results, q, n_samples, needed)
        bands[str(q)] = {"band": b, "words_ahead_and_behind_withdrawn": b is None,
                         "reading": (f"band {b:.2f}" if b is not None else "words withdrawn")}
    js = {"simulation": "S3", "what": "the band of T3 per quota by PREPILOT_LOCK_ROUND4.md section 11, row S3 (PL-40, PL-50) and LOGBOOK.md entry 27, decision 1",
          "registered_number_of_samples": registered, "samples_per_stream": n_samples, "needed_level_per_stream": needed,
          "bands_tried": list(BANDS), "band_per_quota": bands, "full_sets": full, "streams": results,
          "sha256_data": {p: sha(ROOT / p) for p in DATA}}
    (out / "s3_band.json").write_text(json.dumps(js, indent=1) + "\n")

    # ------------------------------------------------------------------------- the tables
    def share(r, b, word="level"):
        return f"{r['counts'][str(b)][word]:,} ({r['counts'][str(b)][word] / r['samples']:.4f})"

    md = ["# Simulation S3: the band of T3 per quota", "",
          "Written by `experiments/134_round4_sims/s3_t3_band.py`. Development data only (round-3 test sets L and U; "
          "forms R and V from `results/132_round4_rule/dev_per_orbit.csv`). No orbit of a round-4 family was read.", ""]
    if not registered:
        md += [f"**NOT THE REGISTERED RUN: {n_samples:,} samples per stream in place of 20,000. No band follows from this file.**", ""]
    md += ["## The band", "",
           table(["Quota", "Band by the rule of row S3", "Set by"],
                 [[q, bands[str(q)]["reading"],
                   "; ".join(f"null ({r['null']}){' form ' + r['form'] if r['form'] else ''} on set {r['family']}: level at {b0:.2f} in {r['counts'][str(b0)]['level']:,}"
                             for r in results if r["quota"] == q
                             for b0 in [BANDS[max(0, BANDS.index(bands[str(q)]["band"]) - 1)] if bands[str(q)]["band"] else BANDS[-1]]
                             if r["counts"][str(b0)]["level"] < needed) or "every stream reads level at the smallest band"]
                  for q in QUOTAS]), "",
           f"Rule: the smallest of 0.03, 0.04, 0.05, 0.06, 0.08 at which every null reads \"level\" in at least {needed:,} of "
           f"{n_samples:,} samples on both stand-in families; if there is none, the words \"ahead\" and \"behind\" are withdrawn. "
           "The column \"Set by\" names the streams that read \"level\" in fewer samples than needed at the next smaller band "
           "(at 0.08 when the words are withdrawn).", "",
           "## The full sets", "",
           table(["Set", "Orbits", "Radii inside the ladder", "Near pairs", "Right: rule Q", "Right: rule N", "Opponent",
                  "Right: form R (difference)", "Right: form V (difference)", "Orbits where R and opponent differ", "Orbits where V and opponent differ"],
                 [[n, f["orbits"], f["inside_the_ladder"], f["near_pairs"], f["right_rule_Q"], f["right_rule_N"], f["opponent"],
                   f"{f['form_R']['right']} ({f['form_R']['difference']:+.4f})", f"{f['form_V']['right']} ({f['form_V']['difference']:+.4f})",
                   f["form_R"]["orbits_where_form_and_opponent_differ"], f["form_V"]["orbits_where_form_and_opponent_differ"]]
                  for n, f in full.items()]), "",
           "## Samples that read \"level\", per stream and band", "",
           f"Count of {n_samples:,} samples (share). A stream meets the rule at a band when the count is at least {needed:,}.", "",
           table(["Quota", "Set", "Null", "Generator", "Mean difference", "Standard deviation"] + [f"level at {b:.2f}" for b in BANDS],
                 [[r["quota"], r["family"], "(c) copy of rule Q" if r["null"] == "c" else f"(d) form {r['form']}, signs at random",
                   "default_rng(" + json.dumps(r["generator"]) + ")", f"{r['mean_difference']:+.4f}", f"{r['sd_of_the_difference']:.4f}"]
                  + [share(r, b) for b in BANDS] for r in results]), "",
           "## Samples that read \"ahead\" and \"behind\", per stream and band (reported; the rule reads \"level\" only)", "",
           table(["Quota", "Set", "Null"] + [f"ahead / behind at {b:.2f}" for b in BANDS],
                 [[r["quota"], r["family"], "(c)" if r["null"] == "c" else f"(d) form {r['form']}"]
                  + [f"{r['counts'][str(b)]['ahead'] / r['samples']:.4f} / {r['counts'][str(b)]['behind'] / r['samples']:.4f}" for b in BANDS]
                  for r in results]), "",
           "## Samples in which the opponent was rule Q", "",
           table(["Quota", "Set", "Null", "Samples with rule Q as the opponent"],
                 [[r["quota"], r["family"], "(c)" if r["null"] == "c" else f"(d) form {r['form']}", f"{r['samples_with_opponent_rule_Q']:,}"] for r in results]), ""]
    (out / "s3_tables.md").write_text("\n".join(md))
    sums = {f: sha(out / f) for f in ("s3_band.json", "s3_samples.csv", "s3_tables.md")}
    (out / "S3_SHA256.txt").write_text("".join(f"{v}  {k}\n" for k, v in sums.items()))
    code_end = {p: sha(ROOT / p) for p in CODE}
    (out / "s3_run_log.json").write_text(json.dumps({"wall_seconds": round(wall, 1), "processes": a.processes,
                                                       "ended_utc": time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime()),
                                                       "r4_stats_version": st.VERSION, "numpy": np.__version__,
                                                       "python": sys.version.split()[0],
                                                       "sha256_code_when_loaded": CODE_SHA_AT_START,
                                                       "code_changed_on_disk_during_the_run": code_end != CODE_SHA_AT_START,
                                                       "sha256_outputs": sums}, indent=1) + "\n")
    print("\n".join(md))
    print(json.dumps(sums, indent=1))


if __name__ == "__main__":
    main()

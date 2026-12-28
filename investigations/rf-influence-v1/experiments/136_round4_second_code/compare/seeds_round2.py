"""Round 4, round 2 of the comparison (agent label compare-2, 27 December 2026): further seeds on the
development orbits that carry a flag "ill-conditioned", run again with r4second 1.1.

Supplementary to the tolerance rule (T_own is fixed from the stored table of the second code, own
seed 136004). It repeats, with the second code as it now stands, the part of round 1 that bears on
the one orbit beyond 1 % (H#039):

  own generator   r4second.predict(row, clouds = own seeds 136004 (stored) and 136005 ... 136020)
  text generator  r4_rule.predict(orb, twist, K, m, seed = s, second_seed = None), s = 1 and 3 ... 18
                  (seed 2 is taken from the fresh library table lib_dev_round2.csv)

on the 11 development orbits that the library flags ill-conditioned for a form. The workers are those
of own_seeds.py and text_seeds.py of round 1 (imported, not edited). Every value is then set beside
the stored value of round 1 (own_seeds_per_orbit.csv, text_seeds_per_orbit.csv). The part of round 1
on every 14th other orbit is not run again.

Reference: the library's registered cloud (seed 1) of lib_dev_round2.csv.
Development orbits only; no neighbour is integrated. Neither code is edited.

    python -B seeds_round2.py --workers 3
"""
from __future__ import annotations

import argparse
import csv
import itertools
import json
import multiprocessing as mp
import os
import pathlib
import statistics
import sys
import time

os.environ.setdefault("PYTHONDONTWRITEBYTECODE", "1")
sys.dont_write_bytecode = True
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = ROOT / "results" / "136_round4_second_code" / "compare"
INP = ROOT / "results" / "136_round4_second_code" / "inputs" / "dev_prep.jsonl"
SECDIR = ROOT / "results" / "136_round4_second_code" / "second"
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
OWN_SEEDS = [136004] + list(range(136005, 136021))
TEXT_SEEDS = [1] + list(range(3, 19))


def own_work(job):
    if str(HERE) not in sys.path:
        sys.path.insert(0, str(HERE))
    import own_seeds
    return own_seeds.work(job)


def text_work(job):
    if str(HERE) not in sys.path:
        sys.path.insert(0, str(HERE))
    import text_seeds
    return text_seeds.work(job)


def table(p):
    with open(p, newline="") as fh:
        return list(csv.DictReader(fh))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=3)
    a = ap.parse_args()
    if a.workers > 3:
        raise SystemExit("at most 3 workers beside the parent")
    lines = {json.loads(l)["id"]: l for l in INP.read_text().splitlines() if l.strip()}
    lib = {r["id"]: r for r in table(OUT / "lib_dev_round2.csv")}
    sec = {r["id"]: r for r in table(SECDIR / "dev_second.csv")}
    ill = [i for i in lines if "1" in (lib[i]["ill_conditioned_R"], lib[i]["ill_conditioned_V"])]
    assert all("#" in i and not i.startswith("r4") for i in ill)          # development orbits only
    t0 = time.time()
    with mp.get_context("spawn").Pool(a.workers) as pool:
        own = [r for out in pool.imap(own_work, [(lines[i], OWN_SEEDS) for i in ill], chunksize=1) for r in out]
        text = list(pool.imap(text_work, [(lines[i], s) for i in ill for s in TEXT_SEEDS], chunksize=1))
    wall = time.time() - t0

    # ---- against the stored rows of round 1
    old_own = {(r["id"], int(r["own_seed"])): r for r in table(OUT / "own_seeds_per_orbit.csv")}
    old_text = {(r["id"], int(r["text_seed"])): r for r in table(OUT / "text_seeds_per_orbit.csv")}
    qs = ("P_R", "P_V", "rho_geo", "rho_res", "E_perp")
    own_same = sum(all(float(old_own[(r["id"], r["own_seed"])][q]) == float(r[q]) for q in qs) for r in own)
    text_same = sum(all(float(old_text[(r["id"], r["text_seed"])][q]) == float(r[q]) for q in qs) for r in text)
    stored_back = sum(all(float(sec[r["id"]][q + "_own"]) == float(r[q]) for q in qs) for r in own if r["own_seed"] == 136004)
    seed1_back = sum(all(float(lib[r["id"]][q]) == float(r[q]) for q in qs) for r in text if r["text_seed"] == 1)

    rows = []
    for r in own:
        l = lib[r["id"]]
        rows.append({"id": r["id"], "generator": "own (numpy PCG64)", "seed": r["own_seed"], "P_R": r["P_R"], "P_V": r["P_V"],
                     "E_perp": r["E_perp"], "library_seed_1_P_R": float(l["P_R"]), "library_seed_1_P_V": float(l["P_V"]),
                     "signed_P_R": float(r["P_R"]) / float(l["P_R"]) - 1.0, "signed_P_V": float(r["P_V"]) / float(l["P_V"]) - 1.0,
                     "ill_R": r["flag_ill_R"], "ill_V": r["flag_ill_V"]})
    for r in text:
        l = lib[r["id"]]
        rows.append({"id": r["id"], "generator": "text (step R4-6)", "seed": r["text_seed"], "P_R": r["P_R"], "P_V": r["P_V"],
                     "E_perp": r["E_perp"], "library_seed_1_P_R": float(l["P_R"]), "library_seed_1_P_V": float(l["P_V"]),
                     "signed_P_R": float(r["P_R"]) / float(l["P_R"]) - 1.0, "signed_P_V": float(r["P_V"]) / float(l["P_V"]) - 1.0,
                     "ill_R": r["ill_conditioned_R"], "ill_V": r["ill_conditioned_V"]})
    for i in ill:                                   # seed 2 of the text's generator, from the fresh library table
        l = lib[i]
        rows.append({"id": i, "generator": "text (step R4-6)", "seed": 2, "P_R": float(l["P_R_cloud2"]), "P_V": float(l["P_V_cloud2"]),
                     "E_perp": float(l["E_perp_cloud2"]), "library_seed_1_P_R": float(l["P_R"]), "library_seed_1_P_V": float(l["P_V"]),
                     "signed_P_R": float(l["P_R_cloud2"]) / float(l["P_R"]) - 1.0, "signed_P_V": float(l["P_V_cloud2"]) / float(l["P_V"]) - 1.0,
                     "ill_R": "", "ill_V": ""})
    with (OUT / "seeds_round2_per_orbit.csv").open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({k: (repr(v) if isinstance(v, float) else v) for k, v in r.items()})

    per = []
    for i in ill:
        for form in ("R", "V"):
            tv = {r["seed"]: float(r["P_" + form]) for r in rows if r["id"] == i and r["generator"].startswith("text")}
            ov = {r["seed"]: float(r["P_" + form]) for r in rows if r["id"] == i and r["generator"].startswith("own")}
            ref = float(lib[i]["P_" + form])
            ts = [v / ref - 1.0 for _s, v in sorted(tv.items())]
            os_ = [v / ref - 1.0 for _s, v in sorted(ov.items())]
            pairs = [max(x, y) / min(x, y) - 1.0 for x, y in itertools.combinations(tv.values(), 2)]     # larger over smaller, minus 1
            sd_t = statistics.stdev(ts)
            stored = ov[136004] / ref - 1.0
            per.append({"id": i, "form": form, "flag_of_the_form_library": int(lib[i]["ill_conditioned_" + form]),
                        "conditioning_factor": float(lib[i]["conditioning_factor_" + form]),
                        "text_seeds": len(ts), "text_mean": statistics.mean(ts), "text_sd": sd_t,
                        "own_seeds": len(os_), "own_mean": statistics.mean(os_), "own_sd": statistics.stdev(os_),
                        "own_largest_abs": max(abs(x) for x in os_), "own_seeds_beyond_1pct": sum(abs(x) > 0.01 for x in os_),
                        "own_largest_abs_without_the_stored_seed": max(abs(v / ref - 1.0) for s, v in ov.items() if s != 136004),
                        "stored_own_seed_signed": stored,
                        "stored_own_seed_in_sd_of_a_difference_of_two_text_clouds": abs(stored) / (sd_t * 2 ** 0.5),
                        "text_pairs": len(pairs), "text_pairs_above_1pct": sum(p > 0.01 for p in pairs), "text_largest_pair": max(pairs),
                        "difference_of_means_in_standard_errors": (statistics.mean(os_) - statistics.mean(ts)) /
                        ((statistics.stdev(os_) ** 2 / len(os_) + sd_t ** 2 / len(ts)) ** 0.5)})
    own_flagged_vals = [max(abs(r["signed_P_R"]), abs(r["signed_P_V"])) for r in rows if r["generator"].startswith("own")]
    summary = {"orbits": ill, "own_seeds": OWN_SEEDS, "text_seeds": [1, 2] + TEXT_SEEDS[1:], "wall_seconds": wall,
               "second_code_version_note": "r4second.py as it stands (version 1.1); library r4_rule.py as it stands",
               "own_rows": len(own), "own_rows_equal_to_round_1": own_same, "stored_own_seed_gives_the_stored_table_on": [stored_back, len(ill)],
               "text_rows": len(text), "text_rows_equal_to_round_1": text_same, "text_seed_1_gives_the_library_table_on": [seed1_back, len(ill)],
               "own_values (11 orbits x 17 seeds, larger of the two forms)": {"n": len(own_flagged_vals), "beyond_1pct": sum(v > 0.01 for v in own_flagged_vals),
                                                                             "largest": max(own_flagged_vals)},
               "per_orbit_and_form": per}
    (OUT / "seeds_round2.json").write_text(json.dumps(summary, indent=1) + "\n")
    print(json.dumps({k: v for k, v in summary.items() if k != "per_orbit_and_form"}, indent=1))
    for p in per:
        print("%-11s %s flag %d factor %.2f | text mean %+.3f %% sd %.3f %% | own mean %+.3f %% sd %.3f %% largest %.3f %% beyond %d | stored %+.3f %% = %.2f sd | pairs>1%% %d of %d, largest %.3f %%" % (
            p["id"], p["form"], p["flag_of_the_form_library"], p["conditioning_factor"], 100 * p["text_mean"], 100 * p["text_sd"], 100 * p["own_mean"],
            100 * p["own_sd"], 100 * p["own_largest_abs"], p["own_seeds_beyond_1pct"], 100 * p["stored_own_seed_signed"],
            p["stored_own_seed_in_sd_of_a_difference_of_two_text_clouds"], p["text_pairs_above_1pct"], p["text_pairs"], 100 * p["text_largest_pair"]))


if __name__ == "__main__":
    main()

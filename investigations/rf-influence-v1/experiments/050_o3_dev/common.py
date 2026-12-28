"""Shared constants and helpers of experiment 050 (O3 measurement tool, development tier only)."""
import json
import os
import pathlib
import sys

for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[_k] = "1"          # before numpy is imported: one thread per process

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
OUT = ROOT / "results" / "050_o3_dev"
OUT.mkdir(parents=True, exist_ok=True)

WORKERS = 5
RHOS = [1e-4, 3e-4, 1e-3, 3e-3, 1e-2, 3e-2, 1e-1]
N_NEIGHBOURS = 64


LABELS_FILE = ROOT / "results" / "labels_rung0" / "liliao_large__roadmap_case2.jsonl"

# Controls: key -> (catalogue source, subset, record id or selection rule, expectation)
BENCH_CONTROLS = {
    "figure8": "bench-figure8-refined",
    "lagrange_inside": "bench-lagrange-e0-m1_0.01_0.001",       # beta = 0.291, Routh-stable
    "lagrange_just_outside": "bench-lagrange-e0-m1_0.03_0.01",  # beta = 1.006
    "lagrange_far_outside": "bench-lagrange-e0-m1_1_1",         # beta = 9
    "euler": "bench-euler-e0-mid1-m1_1_1",
}


def load_controls():
    return json.loads((OUT / "controls.json").read_text())


def load_thresholds():
    return json.loads((OUT / "thresholds.json").read_text())["thresholds"]


def read_jsonl(path):
    path = pathlib.Path(path)
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]

RUNS = OUT / "runs.jsonl"
N_BASE = 2000
HORIZONS_BASE = [500, 1000, 2000]
BASE_CFG = {"n_periods": N_BASE, "horizons": HORIZONS_BASE}

# Calibration sets (subsets of the ladder; same job ids, so the ladder run does not repeat them)
CALIB_REGULAR = {"lagrange_inside": [0, 1, 2], "figure8": [0, 1]}            # rho indices
CALIB_CHAOTIC = {"euler": [0, 2, 4], "lagrange_far_outside": [0, 2, 4]}


def ladder_jobs(controls, key, rho_indices=None, n=N_NEIGHBOURS, cfg=None, tag="L"):
    from rfi import neighbourhood as nb
    orb = controls[key]["orb"]
    jobs = nb.make_jobs(orb, RHOS, n, cfg or BASE_CFG, tag=tag)
    if rho_indices is not None:
        jobs = [j for j in jobs if j["rho_index"] in rho_indices]
    return jobs


def by_control(controls, results):
    """results grouped by control key."""
    ids = {c["orb"]["id"]: k for k, c in controls.items()}
    out = {k: [] for k in controls}
    for r in results:
        if r.get("orbit") in ids:
            out[ids[r["orbit"]]].append(r)
    return out

# Longer runs of the two cheap Lagrange controls (script 08): control -> rho indices
LONG_SETS = {"lagrange_inside": [3, 4, 5], "lagrange_just_outside": [0, 1, 2, 3], "roadmap2_stable": [1, 2]}
N_LONG = 8000
HORIZONS_LONG = [2000, 4000, 8000]
RUNS_LONG = OUT / "runs_long.jsonl"

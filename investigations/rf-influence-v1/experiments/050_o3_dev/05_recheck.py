"""Convergence checks on subsets of the ladder (same neighbours, matched by orbit, rho index, k).

  tol      double precision with heyoka tolerance 1e-15 instead of 1e-18; neighbours k < 8 at every
           rho of every control; N = 2000.
  tangent  a different initial tangent vector (tangent_seed = 1); neighbours k < 4; N = 2000;
           only MEGNO changes, so one spectral line is extracted to save time.
  mp       113-bit arithmetic (heyoka real), tolerance 1e-30, from the same double-precision
           initial state; neighbours k < 4 at selected rho. N = 1000 for the two Lagrange controls
           (cheap), N = 500 for the figure-eight and the stable development orbit. Euler was
           started and dropped: its neighbours scatter chaotically at about 200 steps per period,
           which costs minutes of CPU each in 113-bit arithmetic and cannot change a share of 0.

Run:  .env/bin/python experiments/050_o3_dev/05_recheck.py [tol] [tangent] [mp]     (5 workers; resumable)
Out:  results/050_o3_dev/recheck_tol.jsonl, recheck_tangent.jsonl, recheck_mp.jsonl
"""
import sys

from common import BASE_CFG, OUT, WORKERS, ladder_jobs, load_controls
from rfi import jobs
from rfi import neighbourhood as nb

MP_SETS = {  # control: (rho indices, n_periods)
    "lagrange_inside": ([2, 4, 5], 1000), "lagrange_just_outside": ([0, 2, 3], 1000),
    "figure8": ([3, 4], 500), "roadmap2_stable": ([2, 3], 500),
}

if __name__ == "__main__":
    which = sys.argv[1:] or ["tol", "tangent", "mp"]
    controls = load_controls()
    if "tol" in which:
        todo = []
        for key in controls:
            todo += ladder_jobs(controls, key, n=8, cfg={**BASE_CFG, "tol": 1e-15}, tag="tol15")
        print("tol", jobs.run(nb.run_job, todo, OUT / "recheck_tol.jsonl", workers=WORKERS, chunksize=2, log_every=100), flush=True)
    if "tangent" in which:
        todo = []
        for key in controls:
            todo += ladder_jobs(controls, key, n=4, cfg={**BASE_CFG, "tangent_seed": 1, "n_lines": 1, "n_clean": 0}, tag="tan1")
        print("tangent", jobs.run(nb.run_job, todo, OUT / "recheck_tangent.jsonl", workers=WORKERS, chunksize=2, log_every=100), flush=True)
    if "mp" in which:
        todo = []
        for key, (idx, npd) in MP_SETS.items():
            cfg = {"n_periods": npd, "horizons": [h for h in (500, 1000) if h <= npd], "prec": 113, "tol": 1e-30}
            todo += ladder_jobs(controls, key, idx, n=4, cfg=cfg, tag="mp113")
        todo.sort(key=lambda j: j["orb"]["steps_per_period"])       # cheap ones first
        print("mp", jobs.run(nb.run_job, todo, OUT / "recheck_mp.jsonl", workers=WORKERS, chunksize=1, log_every=10), flush=True)

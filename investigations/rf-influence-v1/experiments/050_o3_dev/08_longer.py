"""Longer runs in cells where the share still changed between N = 1000 and N = 2000: the two
circular Lagrange controls (rho = 3e-3 to 3e-2 inside, 1e-4 to 3e-3 just outside the Routh range)
and the stable development orbit (rho = 3e-4, 1e-3); cells in common.LONG_SETS. The same 64
neighbours per rho as in the ladder, N = 8000 periods, horizons 2000, 4000, 8000.

Run:  .env/bin/python experiments/050_o3_dev/08_longer.py      (5 workers; resumable)
Out:  results/050_o3_dev/runs_long.jsonl
"""
from common import HORIZONS_LONG, LONG_SETS, N_LONG, RUNS_LONG, WORKERS, ladder_jobs, load_controls
from rfi import jobs
from rfi import neighbourhood as nb

if __name__ == "__main__":
    controls = load_controls()
    todo = []
    for key, idx in LONG_SETS.items():
        todo += ladder_jobs(controls, key, idx, cfg={"n_periods": N_LONG, "horizons": HORIZONS_LONG}, tag="long")
    print(jobs.run(nb.run_job, todo, RUNS_LONG, workers=WORKERS, chunksize=2, log_every=50), flush=True)

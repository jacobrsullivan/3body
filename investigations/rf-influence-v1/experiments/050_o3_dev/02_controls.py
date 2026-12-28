"""Select and prepare the control orbits (development tier only).

Benchmarks: figure-eight; circular Lagrange inside, just outside and far outside the Routh range;
circular Euler. Development family liliao_large/roadmap_case2, selection rules fixed here:
  * stable:            the orbit with the largest rung-0 margin in results/labels_rung0;
  * unstable (median): the linearly unstable orbit whose margin is the median of the unstable ones;
  * unstable (weak):   the linearly unstable orbit at the 95th percentile of margin (closest to 0
                       is the 100th), an extra control with a slow instability.
Margins are READ from the label file of experiment 003; nothing is recomputed here.

Run:  .env/bin/python experiments/050_o3_dev/02_controls.py     (a few seconds)
Out:  results/050_o3_dev/controls.json
"""
import json

from common import BENCH_CONTROLS, LABELS_FILE, OUT
from rfi import catalog
from rfi import neighbourhood as nb

bench = {r["id"]: r for r in catalog.load("benchmarks")}
controls = {}
for key, rid in BENCH_CONTROLS.items():
    rec = bench[rid]
    orb = nb.prepare_orbit(rec)
    m = rec["masses"]
    info = {"source": "benchmarks", "record": rid}
    if "lagrange" in key:
        info["beta"] = 27 * (m[0] * m[1] + m[1] * m[2] + m[2] * m[0]) / sum(m) ** 2
    controls[key] = {"orb": orb, "info": info}

labs = [json.loads(line) for line in LABELS_FILE.read_text().splitlines() if line.strip()]
stable = sorted((l for l in labs if l["verdict"] == "stable"), key=lambda l: -l["margin"])
unstable = sorted((l for l in labs if l["verdict"] == "unstable"), key=lambda l: l["margin"])
picks = {"roadmap2_stable": stable[0], "roadmap2_unstable": unstable[len(unstable) // 2],
         "roadmap2_weakly_unstable": unstable[int(0.95 * len(unstable))]}
recs = {r["id"]: r for r in catalog.load("liliao_large", "roadmap_case2")}
for key, lab in picks.items():
    run = lab["runs"][-1]
    controls[key] = {"orb": nb.prepare_orbit(recs[lab["id"]]),
                     "info": {"source": "liliao_large/roadmap_case2", "record": lab["id"],
                              "margin_rung0_read": lab["margin"], "verdict_rung0_read": lab["verdict"],
                              "stability_indices_read": [r[0] for r in run["rho"]],
                              "spectral_radius_read": run["spectral_radius"],
                              "n_stable_in_family": len(stable), "n_unstable_in_family": len(unstable)}}

(OUT / "controls.json").write_text(json.dumps(controls, indent=1))
for key, c in controls.items():
    o = c["orb"]
    print(f"{key:26s} {o['id']:45s} T*={o['scale_free_period']:.4f} ell={o['ell']:.4f} u={o['u']:.4f} "
          f"dmin={o['d_min']:.4f} rmax={o['r_max']:.4f} steps/T={o['steps_per_period']} S={o['samples_per_period']} "
          f"closure={o['closure']:.1e} rigid={o['rigid']} " + " ".join(f"{k}={v}" for k, v in c["info"].items()
                                                                     if k in ("beta", "margin_rung0_read")))

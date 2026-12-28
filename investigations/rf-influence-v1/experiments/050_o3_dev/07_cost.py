"""Cost model of the O3 tool.

Part A (from the stored control runs): CPU seconds per integrator step and per stored sample.
Part B (development-tier catalogues, one period of plain integration per orbit, no stability
quantity): integrator steps per period against the scale-free period T* = T |E|^(3/2) / M^(5/2),
for seeded random samples of 60 orbits from liliao_large/roadmap_case1, roadmap_case2,
liliao_planar/equal695 and hristov/fig8sat821.

Model:  CPU per orbit = n_rho * n_neighbours * N * ( f_alive * steps_per_period * k_step + S * h * k_sample )
        h = (sum of horizons) / N   (1.75 for horizons N/4, N/2, N; 1.5 for N/2, N)

Run:  .env/bin/python experiments/050_o3_dev/07_cost.py      (about 1 minute, one core)
Out:  results/050_o3_dev/cost_model.json
"""
import json

import numpy as np

from common import HORIZONS_BASE, N_BASE, OUT, RUNS, by_control, load_controls, read_jsonl
from rfi import catalog
from rfi import neighbourhood as nb

controls = load_controls()
res = by_control(controls, read_jsonl(RUNS))
out = {"per_control": {}, "catalogue_samples": {}}
ks, ki = [], []
for k, rs in res.items():
    rs = [r for r in rs if r.get("status") in ("completed", "escape", "close")]
    if not rs:
        continue
    done = [r for r in rs if r["status"] == "completed"]
    steps = sum(r["steps"] for r in rs)
    k_step = sum(r["cpu_integrate"] for r in rs) / max(steps, 1)
    samples = sum(sum(int(h) for h, v in r["horizons"].items() if v.get("alive")) * r["samples_per_period"] for r in rs)
    k_samp = sum(r["cpu_indicators"] for r in rs) / max(samples, 1)
    orb = controls[k]["orb"]
    out["per_control"][k] = {
        "runs": len(rs), "steps_per_period_reference": orb["steps_per_period"],
        "steps_per_period_completed_median": float(np.median([r["steps"] / N_BASE for r in done])) if done else None,
        "f_alive": float(np.mean([min(r["t_end"], N_BASE) / N_BASE for r in rs])),
        "k_step_microseconds": 1e6 * k_step, "k_sample_microseconds": 1e6 * k_samp,
        "cpu_seconds_total": float(sum(r["cpu_integrate"] + r["cpu_indicators"] for r in rs)),
        "cpu_seconds_per_neighbour_mean": float(np.mean([r["cpu_integrate"] + r["cpu_indicators"] for r in rs])),
        "cpu_seconds_per_completed_neighbour_median": float(np.median([r["cpu_integrate"] + r["cpu_indicators"] for r in done])) if done else None,
    }
    if not orb["rigid"]:
        ks.append(k_step)
    if samples:
        ki.append(k_samp)
out["k_step_microseconds_nonrigid_mean"] = 1e6 * float(np.mean(ks)) if ks else None
out["k_sample_microseconds_median"] = 1e6 * float(np.median(ki)) if ki else None

rng = np.random.default_rng(50007)
allx, ally = [], []
for src, sub in (("liliao_large", "roadmap_case1"), ("liliao_large", "roadmap_case2"), ("liliao_planar", "equal695"),
                 ("hristov", "fig8sat821")):
    recs = catalog.load(src, sub)
    pick = sorted(rng.choice(len(recs), 60, replace=False))
    rows = []
    for i in pick:
        try:
            o = nb.prepare_orbit(recs[i], n_grid=4096)
            rows.append({"id": o["id"], "scale_free_period": o["scale_free_period"], "steps_per_period": o["steps_per_period"],
                         "samples_per_period": o["samples_per_period"], "d_min_over_ell": o["d_min"] / o["ell"],
                         "closure": o["closure"]})
        except Exception as exc:  # noqa: BLE001
            rows.append({"id": recs[i]["id"], "error": repr(exc)[:200]})
    good = [r for r in rows if "error" not in r]
    x = np.array([r["scale_free_period"] for r in good])
    y = np.array([r["steps_per_period"] for r in good])
    allx += list(x)
    ally += list(y)
    out["catalogue_samples"][f"{src}/{sub}"] = {
        "n": len(good), "errors": len(rows) - len(good),
        "scale_free_period_quantiles_0_50_100": [float(a) for a in np.quantile(x, [0, 0.5, 1])],
        "steps_per_period_quantiles_0_50_90_100": [float(a) for a in np.quantile(y, [0, 0.5, 0.9, 1])],
        "steps_per_unit_scale_free_period_quantiles_0_50_100": [float(a) for a in np.quantile(y / x, [0, 0.5, 1])],
        "samples_per_period_counts": {str(s): int(sum(1 for r in good if r["samples_per_period"] == s))
                                      for s in sorted({r["samples_per_period"] for r in good})},
        "closure_max": float(max(r["closure"] for r in good)), "rows": rows}
allx, ally = np.array(allx), np.array(ally)
slope = float(np.sum(allx * ally) / np.sum(allx * allx))
out["steps_per_period_fit"] = {"model": "steps_per_period = a * T*", "a": slope,
                               "median_ratio_measured_over_fit": float(np.median(ally / (slope * allx))),
                               "ratio_quantiles_5_95": [float(a) for a in np.quantile(ally / (slope * allx), [0.05, 0.95])]}


def cpu_per_orbit(steps_per_period, n_periods=2000, n_rho=7, n_nb=64, s=32, horizons=(1000, 2000), f_alive=1.0):
    k_step, k_samp = out["k_step_microseconds_nonrigid_mean"] * 1e-6, out["k_sample_microseconds_median"] * 1e-6
    return n_rho * n_nb * (f_alive * n_periods * steps_per_period * k_step + s * sum(horizons) * k_samp)


if ks and ki:
    out["examples_cpu_seconds_per_orbit"] = {
        f"steps_per_period={spp}, N={n}, n_rho={nr}, n_nb={nn}": cpu_per_orbit(spp, n, nr, nn, horizons=(n // 2, n))
        for spp in (80, 120, 300, 1000, 3000) for n, nr, nn in ((2000, 7, 64), (2000, 5, 32), (1000, 5, 32))}
    # predicted CPU per orbit for the sampled catalogue orbits under the recommended set
    # (5 rho x 32 neighbours, N = 2000 periods, horizons 1000 and 2000, every neighbour run to the end)
    for name, v in out["catalogue_samples"].items():
        c = [cpu_per_orbit(r["steps_per_period"], 2000, 5, 32, r["samples_per_period"], (1000, 2000)) for r in v["rows"] if "error" not in r]
        v["predicted_cpu_seconds_per_orbit_recommended_set_quantiles_0_50_90_100"] = [float(a) for a in np.quantile(c, [0, 0.5, 0.9, 1])]
        # same neighbours, horizon fixed in scale-free time instead: N = 1000 / T* periods (at least 100)
        c2 = []
        for r in v["rows"]:
            if "error" not in r:
                n = max(100, int(round(1000 / r["scale_free_period"])))
                c2.append(cpu_per_orbit(r["steps_per_period"], n, 5, 32, r["samples_per_period"], (n // 2, n)))
        v["predicted_cpu_seconds_per_orbit_scale_free_horizon_1000_quantiles_0_50_90_100"] = [float(a) for a in np.quantile(c2, [0, 0.5, 0.9, 1])]
(OUT / "cost_model.json").write_text(json.dumps(out, indent=1))
print(json.dumps({k: v for k, v in out.items() if k != "catalogue_samples"}, indent=1))
for k, v in out["catalogue_samples"].items():
    print(k, {a: b for a, b in v.items() if a != "rows"})

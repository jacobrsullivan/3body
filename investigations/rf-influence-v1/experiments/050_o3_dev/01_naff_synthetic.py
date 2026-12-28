"""Control 1: the NAFF-type frequency routine on synthetic signals with known content.

Run:  .env/bin/python experiments/050_o3_dev/01_naff_synthetic.py      (about 1 minute, one core)
Out:  results/050_o3_dev/naff_synthetic.json
"""
import json

import numpy as np

from common import OUT
from rfi import neighbourhood as nb

rng = np.random.default_rng(50001)
out = {}

# (a) one real line: error against the number of samples
rows = []
f = 0.0712345678912345
for m in (512, 1024, 2048, 4096, 8192, 16384, 32768, 65536):
    n = np.arange(m)
    errs = []
    for _ in range(20):
        r = nb.naff(1.3 * np.cos(2 * np.pi * f * n + rng.uniform(0, 2 * np.pi)), 1)
        errs.append(abs(r["freq"][0] - f))
    rows.append({"m": m, "median_abs_err": float(np.median(errs)), "max_abs_err": float(np.max(errs))})
sl = np.polyfit(np.log([r["m"] for r in rows[:5]]), np.log([max(r["max_abs_err"], 1e-17) for r in rows[:5]]), 1)[0]
out["a_single_line"] = {"f": f, "rows": rows, "loglog_slope_first5": float(sl)}

# (b) quasi-periodic: 3 base frequencies, 9 lines over 3 decades of amplitude, m = 16000
m = 16000
n = np.arange(m)
w = np.array([1 / 32.0 * 2.0000137, 0.2980925 / 32, 0.0084227 * 5 / 32])
lines = [((1, 0, 0), 1.0), ((2, 0, 0), 0.4), ((1, 1, 0), 0.1), ((0, 1, 0), 0.05), ((1, -1, 0), 0.03),
         ((0, 0, 1), 0.01), ((1, 0, 1), 0.004), ((3, 0, 0), 0.002), ((2, 1, 0), 0.001)]
worst_f, worst_a = np.zeros(len(lines)), np.zeros(len(lines))
for _ in range(20):
    x = sum(a * np.cos(2 * np.pi * np.dot(k, w) * n + rng.uniform(0, 2 * np.pi)) for k, a in lines)
    r = nb.naff(x, len(lines))
    for i, (k, a) in enumerate(lines):
        ft = float(np.dot(k, w))
        j = int(np.argmin([abs(ff - ft) for ff in r["freq"]]))
        worst_f[i] = max(worst_f[i], abs(r["freq"][j] - ft) / ft)
        worst_a[i] = max(worst_a[i], abs(r["amp"][j] - a) / a)
out["b_quasi_periodic"] = {"m": m, "base_frequencies_cycles_per_sample": w.tolist(),
                           "lines": [{"k": list(k), "amp": a, "max_rel_freq_err": float(e), "max_rel_amp_err": float(g)}
                                     for (k, a), e, g in zip(lines, worst_f, worst_a)]}

# (c) two close lines, amplitude ratio 0.1: error of the leading line against separation in bins
rows = []
m = 16000
n = np.arange(m)
for sep in (1.0, 1.5, 2.0, 3.0, 4.0, 6.0, 10.0, 20.0):
    errs = []
    for _ in range(40):
        f1 = 0.0625 + rng.uniform(-0.2, 0.2) / m
        x = np.cos(2 * np.pi * f1 * n + rng.uniform(0, 6.28)) + 0.1 * np.cos(2 * np.pi * (f1 + sep / m) * n + rng.uniform(0, 6.28))
        errs.append(abs(nb.naff(x, 1)["freq"][0] - f1) / f1)
    rows.append({"separation_bins": sep, "median_rel_err": float(np.median(errs)), "max_rel_err": float(np.max(errs))})
out["c_close_lines"] = {"m": m, "amp_ratio": 0.1, "rows": rows}

# (d) drift indicator on stationary signals shaped like the application: strong harmonics of the
# orbital frequency, weak sidebands at the offsets nu1 = 0.0084 and nu2 = 0.298 (cycles per period),
# S = 32 samples per period. Value reported: |f_B - f_A| / f_A of the leading line (the indicator),
# without cleaning and with the tool's default (5 lines extracted, leading line cleaned).
rows = []
S = 32
for nper in (250, 500, 1000, 2000, 4000):
    for eps in (1e-4, 1e-2, 1e-1):
        m = nper * S
        n = np.arange(m)
        ds, dc = [], []
        for _ in range(24 if nper <= 2000 else 8):
            om = 1.0 / S * (1 + 1e-6 * rng.standard_normal())
            x = (0.8 * np.cos(2 * np.pi * 2 * om * n + rng.uniform(0, 6.28)) + 0.02 * np.cos(2 * np.pi * 4 * om * n + rng.uniform(0, 6.28))
                 + eps * np.cos(2 * np.pi * (2 + 0.0084) * om * n + rng.uniform(0, 6.28))
                 + eps * np.cos(2 * np.pi * (2 - 0.0084) * om * n + rng.uniform(0, 6.28))
                 + eps * np.cos(2 * np.pi * (1 + 0.298) * om * n + rng.uniform(0, 6.28)))
            fd = nb.frequency_drift(x, 1, n_clean=0)          # leading line alone, no cleaning
            ds.append(abs(fd["fb"][0] - fd["fa"][0]) / fd["fa"][0])
            fd = nb.frequency_drift(x)                         # tool default: 5 lines, leading line cleaned
            dc.append(abs(fd["fb"][0] - fd["fa"][0]) / fd["fa"][0])
        rows.append({"periods": nper, "sideband_amp": eps, "one_line_median": float(np.median(ds)), "one_line_max": float(np.max(ds)),
                     "default_median": float(np.median(dc)), "default_max": float(np.max(dc))})
out["d_stationary_floor"] = {"samples_per_period": S, "rows": rows}

# (e) known drift: frequency of the leading line changes linearly by a total relative amount D over
# the run (the two half-window means then differ by D / 2), plus the same weak sidebands.
rows = []
nper = 1000
m = nper * S
n = np.arange(m)
for D in (1e-9, 1e-8, 1e-7, 1e-6, 1e-5, 1e-4):
    rec = []
    for _ in range(20):
        om = 1.0 / S
        ph = 2 * np.pi * 2 * om * (n + 0.5 * D * n * n / m)
        x = 0.8 * np.cos(ph + rng.uniform(0, 6.28)) + 1e-3 * np.cos(2 * np.pi * (1 + 0.298) * om * n + rng.uniform(0, 6.28))
        fd = nb.frequency_drift(x, 1)
        rec.append((fd["fb"][0] - fd["fa"][0]) / fd["fa"][0])
    rows.append({"total_relative_change": D, "expected_indicator": D / 2, "median_measured": float(np.median(rec)),
                 "min_measured": float(np.min(rec)), "max_measured": float(np.max(rec))})
out["e_known_drift"] = {"periods": nper, "rows": rows}

# (f) frequency random walk (diffusion): relative frequency performs a random walk with standard
# deviation sigma after the whole run; indicator against sigma.
rows = []
for sigma in (1e-8, 1e-6, 1e-4):
    rec = []
    for _ in range(40):
        steps = rng.standard_normal(m) * sigma / np.sqrt(m)
        fr = 2.0 / S * (1 + np.cumsum(steps))
        x = 0.8 * np.cos(2 * np.pi * np.cumsum(fr))
        fd = nb.frequency_drift(x, 1)
        rec.append(abs(fd["fb"][0] - fd["fa"][0]) / fd["fa"][0])
    rows.append({"sigma": sigma, "median_indicator": float(np.median(rec)), "share_above_sigma_over_10": float(np.mean(np.array(rec) > sigma / 10))})
out["f_random_walk"] = {"periods": nper, "rows": rows}

(OUT / "naff_synthetic.json").write_text(json.dumps(out, indent=1))
for k, v in out.items():
    print(k)
    for r in v.get("rows", v.get("lines", [])):
        print("   ", {a: (f"{b:.3g}" if isinstance(b, float) else b) for a, b in r.items()})
print("slope (a):", out["a_single_line"]["loglog_slope_first5"])

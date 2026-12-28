"""Step 4: frequencies of motion NEXT TO the periodic orbit, measured from a finite-amplitude
neighbouring trajectory (no linearised equations), for a sample of linearly stable orbits of
roadmap_case2, and comparison with (a) the stability angles of labeller A, (b) quadrupole
secular precession angles computed from the orbit's own mean elements.

Method. The starting state of the catalogue orbit is displaced (x1 -> x1 (1 + EPS), body 1 gets
a velocity component along x of EPS |v1|, total momentum re-zeroed), the motion is followed for
NPER catalogue periods and sampled NSAMP times per period. Signals: a_in / a_out, e_in, e_out
and sin(pomega_out - pomega_in) (osculating elements; inner = bodies 2, 3; outer = body 1 about
their centre of mass). Each signal is Hann-windowed and Fourier transformed. Lines at multiples
of the neighbour's own basic frequency f0 are masked; the remaining peaks are reduced to
frac = |f / f0 - nearest integer| (in [0, 0.5]). The two strongest distinct values of frac,
taken blind (without using the stability angles), are compared with phi_j / (2 pi).

Run:  .env/bin/python experiments/032_boundary_physics/04_neighbour_frequencies.py
Out:  results/032_boundary_physics/neighbour_freq.jsonl / .csv
"""
import json

import numpy as np

import common as C

EPS = 3.0e-5
NPER = 1024
NSAMP = 128      # dense enough that harmonics aliased from above the Nyquist frequency are negligible
MASK = 5          # bins masked on each side of a harmonic line
SEED = 32


def refine_peak(mag, k):
    """Parabolic interpolation of log-magnitude around bin k (Hann window)."""
    a, b, c = np.log(mag[k - 1] + 1e-300), np.log(mag[k] + 1e-300), np.log(mag[k + 1] + 1e-300)
    den = a - 2 * b + c
    d = 0.5 * (a - c) / den if den < 0 else 0.0
    d = float(np.clip(d, -0.5, 0.5))
    return k + d, float(np.exp(b - 0.25 * (a - c) * d))


def work(rec):
    from rfi import dynamics as dyn
    m = np.array(rec["masses"], float)
    m1, m2, m3 = m
    T = float(rec["period"])
    s0 = dyn.flatten(rec["q0"], rec["v0"]).copy()
    q, v = s0[:6].reshape(3, 2).copy(), s0[6:].reshape(3, 2).copy()
    q[0, 0] *= 1.0 + EPS
    v[0, 0] += EPS * abs(v[0, 1])
    q -= (m[:, None] * q).sum(0) / m.sum()
    v -= (m[:, None] * v).sum(0) / m.sum()
    N = NPER * NSAMP
    g = np.arange(N) * (T / NSAMP)
    tr = dyn.propagate(np.concatenate([q.ravel(), v.ravel()]), m, g[-1], 2, grid=g, tol=1e-16)
    Q, V = tr[:, :6].reshape(-1, 3, 2), tr[:, 6:].reshape(-1, 3, 2)
    mu_in, M = m2 + m3, m.sum()
    ai, ei, pi_, _ = C.kepler_elements(Q[:, 1] - Q[:, 2], V[:, 1] - V[:, 2], mu_in)
    cm, vcm = (m2 * Q[:, 1] + m3 * Q[:, 2]) / mu_in, (m2 * V[:, 1] + m3 * V[:, 2]) / mu_in
    ao, eo, po, _ = C.kepler_elements(Q[:, 0] - cm, V[:, 0] - vcm, M)
    sig = {"a_ratio": ai / ao, "e_in": ei, "e_out": eo, "sin_dpomega": np.sin(po - pi_)}
    E0, E1 = dyn.energy(tr[0], m, 2), dyn.energy(tr[-1], m, 2)
    out = {"id": rec["id"], "m1": m1, "m2": m2, "energy_drift": abs(E1 - E0) / abs(E0),
           "bounded": bool(np.all(np.isfinite(ai)) and ai.max() < 3 * ai[0] and ao.max() < 3 * ao[0])}
    w = np.hanning(N)
    peaks = []
    f0 = None
    for name, s in sig.items():
        mag = np.abs(np.fft.rfft((s - s.mean()) * w)) / N
        if f0 is None:
            # basic frequency of the neighbour, in cycles per catalogue period: strongest line
            # near NPER * k for small k, refined
            k0 = int(np.argmax(mag[2:]) + 2)
            kk, _ = refine_peak(mag, k0)
            f0 = kk / round(kk / NPER) if round(kk / NPER) > 0 else kk
        bins = np.arange(len(mag))
        harm = np.abs(bins / f0 - np.round(bins / f0)) * f0 < MASK
        # local maxima of the spectrum itself, then drop those inside the masked bands (so the
        # skirt of a harmonic line at the edge of a mask is not taken for a line)
        loc = np.where((mag[1:-1] > mag[:-2]) & (mag[1:-1] >= mag[2:]))[0] + 1
        loc = loc[~harm[loc] & (loc > MASK)]
        mm = mag
        loc = loc[np.argsort(mm[loc])[::-1][:40]]
        for k in loc:
            kk, amp = refine_peak(mag, int(k))
            gk = kk / f0
            peaks.append((name, gk, amp / np.max(mag)))
    out["f0_cycles_per_T"] = f0 / NPER
    # blind clustering of fractional frequencies, weighted by relative amplitude
    fr = np.array([abs(p[1] - round(p[1])) for p in peaks])
    amp = np.array([p[2] for p in peaks])
    tol = 2.5 / NPER
    clusters = []
    order = np.argsort(amp)[::-1]
    for i in order:
        for c in clusters:
            if abs(fr[i] - c["frac"]) < tol:
                c["members"].append(i)
                break
        else:
            clusters.append({"frac": float(fr[i]), "members": [i]})
    for c in clusters:
        c["weight"] = float(np.sum(amp[c["members"]]))
    clusters = sorted(clusters, key=lambda c: -c["weight"])[:4]
    out["clusters"] = []
    for c in clusters:
        best = {}
        for name in sig:
            mem = [i for i in c["members"] if peaks[i][0] == name]
            if mem:
                j = max(mem, key=lambda i: amp[i])
                best[name] = [float(peaks[j][1]), float(amp[j])]
        out["clusters"].append({"frac": c["frac"], "weight": c["weight"], "strongest_line": best})
    return out


def sample(df):
    """Fixed stratified sample of linearly stable orbits: a coarse grid in the mass plane."""
    pick = []
    for m2 in (0.5, 1.0, 2.0, 3.0, 5.0, 8.0, 12.0, 16.0, 20.0, 25.0, 30.0, 35.0):
        row = df[(np.abs(df.m2 - m2) < 1e-9) & df.stable].sort_values("m1")
        if len(row) == 0:
            continue
        idx = np.unique(np.round(np.linspace(0, len(row) - 1, 6)).astype(int))
        pick += list(row.id.values[idx])
    return pick


if __name__ == "__main__":
    import pandas as pd
    from rfi import jobs
    lab = {}
    for line in open(C.LABELS_CASE2):
        d = json.loads(line)
        a, b = d["runs"][-1]["coeffs"]
        s = np.sqrt(a * a - 4 * (b - 2))
        lab[d["id"]] = {"rho1": (a + s) / 2, "rho2": (a - s) / 2, "stable": d["verdict"] == "stable"}
    recs = C.load_dev("roadmap_case2")
    meta = pd.DataFrame([{"id": r["id"], "m1": r["masses"][0], "m2": r["masses"][1], **lab[r["id"]]} for r in recs])
    ids = set(sample(meta))
    slim = [{k: r[k] for k in ("id", "masses", "q0", "v0", "period")} for r in recs if r["id"] in ids]
    outp = C.RES / "neighbour_freq.jsonl"
    print(len(slim), "orbits;", jobs.run(work, slim, outp, workers=4, chunksize=1, log_every=20))
    rows = []
    for d in jobs.read(outp):
        l = lab[d["id"]]
        p1, p2 = np.arccos(l["rho1"] / 2) / (2 * np.pi), np.arccos(l["rho2"] / 2) / (2 * np.pi)
        fr = [c["frac"] for c in d["clusters"]]
        row = {"id": d["id"], "m1": d["m1"], "m2": d["m2"], "phi1_turns": p1, "phi2_turns": p2,
               "bounded": d["bounded"], "energy_drift": d["energy_drift"], "f0": d["f0_cycles_per_T"]}
        for j, c in enumerate(d["clusters"][:3]):
            row[f"frac{j}"] = c["frac"]
            row[f"w{j}"] = c["weight"]
        # nearest measured line to each angle (among the blind top 4 clusters)
        for nm, p in (("1", p1), ("2", p2)):
            if fr:
                j = int(np.argmin([abs(f - p) for f in fr]))
                row[f"near{nm}"] = fr[j]
                row[f"rank{nm}"] = j
                row[f"err{nm}"] = fr[j] - p
                sl = d["clusters"][j]["strongest_line"]
                for sname, (gk, amp) in sl.items():
                    row[f"mode{nm}_{sname}_line"] = gk
                    row[f"mode{nm}_{sname}_amp"] = amp
        rows.append(row)
    df = pd.DataFrame(rows).sort_values(["m2", "m1"])
    df.to_csv(C.RES / "neighbour_freq.csv", index=False)
    pd.set_option("display.width", 250)
    print(df[["m1", "m2", "phi1_turns", "phi2_turns", "frac0", "frac1", "frac2", "err1", "err2", "rank1", "rank2", "bounded"]].to_string())
    res = 1.5 * MASK / NPER           # slow lines closer than this to a harmonic cannot be separated
    ok1 = df[(df.phi1_turns > res) & df.bounded]
    summ = {"n_orbits": int(len(df)), "n_bounded": int(df.bounded.sum()), "resolution_turns": res,
            "mode1_n_resolvable": int(len(ok1)),
            "mode1_abs_err_median": float(ok1.err1.abs().median()), "mode1_abs_err_max": float(ok1.err1.abs().max()),
            "mode1_n_within_1e-3": int((ok1.err1.abs() < 1e-3).sum()),
            "mode2_abs_err_median": float(df.err2.abs().median()), "mode2_abs_err_max": float(df.err2.abs().max()),
            "mode2_n_within_5e-3": int((df.err2.abs() < 5e-3).sum())}
    for nm in ("1", "2"):
        sub = ok1 if nm == "1" else df[df.err2.abs() < 5e-3]
        for sname in ("a_ratio", "e_in", "e_out", "sin_dpomega"):
            col = f"mode{nm}_{sname}_line"
            if col in sub:
                k = np.round(sub[col].dropna()).astype(int)
                summ[f"mode{nm}_{sname}_harmonic_counts"] = {int(a): int(b) for a, b in zip(*np.unique(k, return_counts=True))}
                summ[f"mode{nm}_{sname}_median_rel_amp"] = float(sub[f"mode{nm}_{sname}_amp"].median())
    json.dump(summ, open(C.RES / "neighbour_freq_summary.json", "w"), indent=1)
    print(json.dumps(summ, indent=1))

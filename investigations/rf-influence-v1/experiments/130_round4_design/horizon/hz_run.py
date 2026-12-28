"""Experiment 130, scout "horizon": the neighbour worker of the long-horizon development run.

DEVELOPMENT PHASE of round 4. Exploratory. Development orbits only (measured orbits of round 3).

`run_state_no_spectra` is a COPY of the frozen `rfi.neighbourhood.run_state` (src/rfi/
neighbourhood.py, lines 711 to 823 on 27 December 2026) with ONE change: the block that extracts
spectral lines at every horizon (`frequency_drift`; fields fa, fb, aa, ab, ok, drift) is left
out. Label v2 reads none of those fields (label_v2.base_label and near read: status, alive,
energy_err, megno, excursion). The integration, the chunking, the stop conditions, MEGNO, the
excursion and the energy error are the frozen code, line for line, and call the frozen helper
functions of the module. Reason for the change: at 32,000 periods the spectral part would cost
about as much CPU as the integration (in the stored records of set U the indicator part is the
larger of the two).

`work(job)` draws the neighbour with the frozen sampler (same base seed, orbit id, rung index and
draw index as round 3: the same starting state), runs it, and adds the linear excursion of label
v2 at every horizon where the label needs it (frozen `label_v2.neighbour_linear`).

The record that is written names the orbit by its set and row ("D#017"); the id of the orbit is
used in memory only (the sampler seeds the draw with it) and is NOT written.
"""
from __future__ import annotations

import math
import time

import hz_lib as H  # noqa: F401  (paths)
from hz_lib import np


def run_state_no_spectra(orb, x, cfg=None, tangent=None):
    """Copy of rfi.neighbourhood.run_state without the spectral-line block (see module text)."""
    import zlib
    from rfi import neighbourhood as nb
    c = dict(nb.DEFAULT_CONFIG)
    c.update(cfg or {})
    dim, masses, period = orb["dim"], orb["masses"], orb["period"]
    ell, u = orb["ell"], orb["u"]
    n = nb.NB * dim
    s = int(c["samples_per_period"] or orb["samples_per_period"])
    npd, chunk = int(c["n_periods"]), int(c["chunk_periods"])
    prec = int(c["prec"])
    if prec:
        raise NotImplementedError("the copy is for double precision only")
    g = nb.metric_diagonal(masses, dim, ell, u)
    d_close = c["close_factor"] * orb["d_min"]
    r_esc = c["escape_factor"] * orb["r_max"]
    x = np.asarray(x, dtype=float)
    if tangent is None:
        rng = nb._rng(c["base_seed"], orb["id"], 987654321, int(c["tangent_seed"]),
                      zlib.crc32(np.asarray(x).tobytes()))
        tangent = rng.standard_normal(2 * n) / np.sqrt(g)
    tangent = nb.tangent_projection(tangent, x, masses, dim, ell, u)
    tangent = tangent / nb.norm(tangent, g)
    e0 = nb.energy(x, masses, dim)
    l0 = nb.angular_momentum(x, masses, dim)
    ta = nb.tangent_integrator(dim, float(c["tol"]), prec)
    nb._set(ta, masses, d_close, x, tangent, prec)
    grid = period * np.arange(chunk * s + 1) / s
    max_steps = int(c["max_steps_factor"] * max(1, orb["steps_per_period"]) * chunk)
    rs, lams = [], []
    logacc = 0.0
    status, t_end, ev_pair = "completed", float(npd), None
    e_err = l_err = 0.0
    e_hist = []
    steps = 0
    r_lo, r_hi = np.inf, 0.0
    t_cpu = time.process_time()
    for ic in range(int(math.ceil(npd / chunk))):
        ev, st, arr, limit = nb._grid(ta, grid, prec, max_steps)
        steps += st
        if len(arr) == 0:
            status, t_end = "fail", ic * chunk
            break
        r = nb.pair_distances(arr[:, :n].reshape(-1, nb.NB, dim))
        lam = logacc + 0.5 * np.log(np.sum(g[None, :] * arr[:, 2 * n:] ** 2, axis=1))
        iesc = nb._escape_time_index(arr, masses, dim, r_esc)
        r_lo, r_hi = min(r_lo, float(r.min())), max(r_hi, float(r.max()))
        complete = ev is None and not limit and len(arr) == len(grid)
        if iesc >= 0:
            status, t_end = "escape", ic * chunk + iesc / s
            rs.append(r[:iesc])
            lams.append(lam[:iesc])
            break
        if not complete:
            status = "close" if ev is not None else ("steplimit" if limit else "fail")
            ev_pair = ev
            if ev is not None:
                r_lo = min(r_lo, d_close)
            t_end = ic * chunk + float(ta.time) / period
            rs.append(r)
            lams.append(lam)
            break
        rs.append(r[:-1])
        lams.append(lam[:-1])
        xe = np.array([float(a) for a in ta.state[:2 * n]])
        e_err = max(e_err, abs(nb.energy(xe, masses, dim) - e0) / abs(e0))
        e_hist.append(e_err)
        l_err = max(l_err, float(np.max(np.abs(nb.angular_momentum(xe, masses, dim) - l0))))
        de = np.array([float(a) for a in ta.state[2 * n:]])
        nrm = nb.norm(de, g)
        logacc += math.log(nrm)
        ta.state[2 * n:] = de / nrm
    cpu_int = time.process_time() - t_cpu
    rs = np.concatenate(rs) if rs else np.zeros((0, 3))
    lams = np.concatenate(lams) if lams else np.zeros(0)
    t_cpu = time.process_time()
    hz = {}
    _, ybar = nb.megno_from_lognorm(lams, 1.0 / s) if len(lams) > 1 else (None, np.zeros(1))
    stride = max(1, s // 16)
    exc = (np.maximum.accumulate(nb.shape_excursion(rs[::stride] / ell, nb.reference_shape_curve(orb)))
           if len(rs) else np.zeros(1))
    for nh in c["horizons"]:
        nh = int(nh)
        if nh > npd:
            continue
        m = nh * s
        if len(rs) < m:
            hz[str(nh)] = {"alive": False}
            continue
        hz[str(nh)] = {"alive": True, "megno": float(ybar[m - 1]), "lnd": float(lams[m - 1]),
                       "megno_half": float(ybar[m // 2 - 1]), "excursion": float(exc[(m - 1) // stride]),
                       "energy_err": float(e_hist[min(len(e_hist), int(math.ceil(nh / chunk))) - 1]) if e_hist else 0.0}
    return {
        "status": status, "t_end": float(t_end), "event_pair": ev_pair, "energy_err": float(e_err),
        "angmom_err": float(l_err), "r_min_over_dmin": float(r_lo / orb["d_min"]),
        "r_max_over_rmax": float(r_hi / orb["r_max"]), "steps": int(steps), "cpu_integrate": cpu_int,
        "cpu_indicators": time.process_time() - t_cpu, "samples_per_period": s, "horizons": hz,
        "tol": float(c["tol"]), "prec": prec, "excursion_end": float(exc[-1]),
        "excursion_first_period": float(exc[min(len(exc) - 1, (s - 1) // stride)]),
    }


def work(job):
    """job: {id (label-based), label, orb, rho, rho_index, k, cfg, mu}. Returns the record."""
    from rfi import neighbourhood as nb
    import label_v2 as V2
    t_wall, t_cpu = time.time(), time.process_time()
    orb, c = job["orb"], dict(nb.DEFAULT_CONFIG)
    c.update(job["cfg"])
    try:
        x, info = nb.sample_neighbour(orb, job["rho"], job["rho_index"], job["k"], c["base_seed"], c["phase_mode"])
        out = run_state_no_spectra(orb, x, c)
        out.update(info)
    except Exception as exc:  # noqa: BLE001
        out = {"status": "error", "error": repr(exc)[:300].replace(str(orb.get("id")), job["label"]), "horizons": {}}
    out.update({"rho": job["rho"], "rho_index": job["rho_index"], "k": job["k"]})
    if out["status"] != "error":
        t_lin = time.process_time()
        try:
            need = [int(h) for h in c["horizons"] if V2.base_label(out, h) == "regular"]
            out["linear"] = V2.neighbour_linear(orb, out, int(c["base_seed"]), need, float(job["mu"])) if need else {}
        except Exception as exc:  # noqa: BLE001
            out["linear"] = {}
            out["linear_error"] = repr(exc)[:300].replace(str(orb.get("id")), job["label"])
        out["cpu_linear"] = time.process_time() - t_lin
    out.update({"id": job["id"], "orbit": job["label"]})
    out["wall_seconds"] = time.time() - t_wall
    out["cpu_total"] = time.process_time() - t_cpu
    return out

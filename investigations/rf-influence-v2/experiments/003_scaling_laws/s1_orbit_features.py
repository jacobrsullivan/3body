"""Campaign 2, phase 0, lens "classical scalings with the mass ratio": orbit-derived quantities.

DEVELOPMENT DATA. Reads the stored repeating orbits of campaign 1 (read only) and integrates each
REFERENCE ORBIT ITSELF over one period (no neighbour, no measurement of regularity) to form
classical two-body quantities that the development table lacks. Writes
results/003_scaling_laws/orbit_features.csv.

Run (from anywhere):
  env -u RFI_UNSEAL_LOCKBOX PYTHONDONTWRITEBYTECODE=1 <V1>/.env/bin/python -B s1_orbit_features.py

Nothing is imported from campaign 1; only its JSON-lines files named in column `src_orbit` of the
development table are read. Integrator: scipy DOP853, rtol 1e-12, atol 1e-14, 2048 samples.
"""
import json, math, os, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import pandas as pd
from scipy.integrate import solve_ivp

HERE = os.path.dirname(os.path.abspath(__file__))
V2 = os.path.dirname(os.path.dirname(HERE))
V1 = os.path.join(os.path.dirname(V2), "rf-influence-v1")
OUT = os.path.join(V2, "results", "003_scaling_laws")
SEALED = ("spatial10059", "pianotrio", "unequal1349", "free24582", "free_selfdual236", "/sealed/")
NS = 2048


def rhs(t, x, m):
    q = x[:6].reshape(3, 2); v = x[6:]
    a = np.zeros((3, 2))
    for i in range(3):
        for j in range(3):
            if i != j:
                d = q[j] - q[i]
                a[i] += m[j] * d / (d @ d) ** 1.5
    return np.concatenate([v, a.ravel()])


def kepler(r, v, mt):
    """Osculating semi-major axis and eccentricity of a relative motion (arrays over time)."""
    rr = np.linalg.norm(r, axis=1); v2 = np.sum(v * v, axis=1)
    eps = 0.5 * v2 - mt / rr
    h = r[:, 0] * v[:, 1] - r[:, 1] * v[:, 0]
    a = np.where(eps < 0, -mt / (2 * eps), np.nan)
    e = np.sqrt(np.maximum(0.0, 1 + 2 * eps * h * h / mt ** 2))
    return a, e, h


def features(job):
    uid, masses, state0, period, theta = job
    m = np.asarray(masses, float); M = m.sum()
    x0 = np.asarray(state0, float)
    t = period * np.arange(NS + 1) / NS
    sol = solve_ivp(rhs, (0.0, period), x0, method="DOP853", t_eval=t, rtol=1e-12, atol=1e-14, args=(m,))
    if not sol.success or sol.y.shape[1] != NS + 1:
        return {"uid": uid, "feat_error": "integration"}
    X = sol.y.T
    q = X[:, :6].reshape(-1, 3, 2); v = X[:, 6:].reshape(-1, 3, 2)
    # closure up to the stored rotation
    c, s = math.cos(-theta), math.sin(-theta)
    R = np.array([[c, -s], [s, c]])
    xT = np.concatenate([(q[-1] @ R.T).ravel(), (v[-1] @ R.T).ravel()])
    out = {"uid": uid, "feat_error": "", "closure_here": float(np.max(np.abs(xT - x0)))}
    q = q[:-1]; v = v[:-1]
    cm = (m[None, :, None] * q).sum(1) / M
    qc = q - cm[:, None, :]
    out["ell_here"] = float(np.sqrt(np.mean(np.sum(m[None, :, None] * qc ** 2, axis=(1, 2))) / M))
    order = np.argsort(-m, kind="stable")           # heavy, mid, light
    ih, im, il = [int(i) for i in order]
    names = {(ih, im): "hm", (ih, il): "hl", (im, il): "ml"}
    dist = {}
    for (i, j), nm in names.items():
        r = np.linalg.norm(q[:, i] - q[:, j], axis=1)
        dist[nm] = r
        out[f"r_{nm}_min"] = float(r.min()); out[f"r_{nm}_max"] = float(r.max()); out[f"r_{nm}_mean"] = float(r.mean())
    out["d_min_here"] = float(min(out[f"r_{n}_min"] for n in ("hm", "hl", "ml")))
    out["r_max_here"] = float(max(out[f"r_{n}_max"] for n in ("hm", "hl", "ml")))
    # (a) closest-pair decomposition: inner pair = pair with the smallest mean separation
    inner = min(names.items(), key=lambda kv: out[f"r_{kv[1]}_mean"])
    (i, j), nm = inner
    k = 3 - i - j
    mb = m[i] + m[j]
    r_in = q[:, j] - q[:, i]; v_in = v[:, j] - v[:, i]
    cmb = (m[i] * q[:, i] + m[j] * q[:, j]) / mb; vcb = (m[i] * v[:, i] + m[j] * v[:, j]) / mb
    r_out = q[:, k] - cmb; v_out = v[:, k] - vcb
    a_in, e_in, h_in = kepler(r_in, v_in, mb)
    a_out, e_out, h_out = kepler(r_out, v_out, M)
    rin = np.linalg.norm(r_in, axis=1); rout = np.linalg.norm(r_out, axis=1)
    out.update({
        "inner_pair": nm, "m_inner_pair": float(mb), "m_outer": float(m[k]),
        "rin_min": float(rin.min()), "rin_max": float(rin.max()), "rin_mean": float(rin.mean()),
        "rout_min": float(rout.min()), "rout_max": float(rout.max()), "rout_mean": float(rout.mean()),
        "a_in": float(np.nanmean(a_in)), "e_in": float(np.mean(e_in)), "e_in_max": float(e_in.max()),
        "a_out": float(np.nanmean(a_out)), "e_out": float(np.mean(e_out)), "e_out_max": float(e_out.max()),
        "bound_in_share": float(np.mean(np.isfinite(a_in))), "bound_out_share": float(np.mean(np.isfinite(a_out))),
        "sense": float(np.sign(np.mean(h_in)) * np.sign(np.mean(h_out))),
    })
    # (b) heavy-centred elements of the two lighter bodies
    for tag, b in (("m", im), ("l", il)):
        a_b, e_b, h_b = kepler(q[:, b] - q[:, ih], v[:, b] - v[:, ih], m[ih] + m[b])
        out[f"a_h{tag}"] = float(np.nanmean(a_b)); out[f"e_h{tag}"] = float(np.mean(e_b))
        out[f"e_h{tag}_max"] = float(e_b.max()); out[f"bound_h{tag}_share"] = float(np.mean(np.isfinite(a_b)))
        out[f"h_h{tag}_sign"] = float(np.sign(np.mean(h_b)))
    return out


def load_jobs():
    d = pd.read_csv(os.path.join(V2, "data", "dev_table", "dev_orbits.csv"), low_memory=False)
    d = d[d.role.isin(["in_scope", "hierarchical_in_scope"])]
    want = {}
    for uid, oid, src in zip(d.uid, d.orbit_id, d.src_orbit):
        f = src.split(";")[0]
        if any(s in f for s in SEALED):
            raise SystemExit("refusing a sealed path: " + f)
        want.setdefault(f, {})[oid] = uid
    jobs = []
    for f, ids in sorted(want.items()):
        found = 0
        with open(os.path.join(V1, f)) as fh:
            for line in fh:
                r = json.loads(line)
                if r.get("id") in ids and r.get("orb"):
                    o = r["orb"]
                    if int(o["dim"]) != 2:
                        continue
                    jobs.append((ids[r["id"]], o["masses"], o["state0"], o["period"], o.get("relative_rotation", 0.0) or 0.0))
                    found += 1
        print(f"{f}: wanted {len(ids)}, found {found}", flush=True)
    return jobs, len(d)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    jobs, n = load_jobs()
    # one record id can occur in two files of a set (pilot rows): keep the first
    seen = set(); uniq = []
    for j in jobs:
        if j[0] not in seen:
            seen.add(j[0]); uniq.append(j)
    print(f"in-scope rows {n}; orbits to integrate {len(uniq)}", flush=True)
    with ProcessPoolExecutor(max_workers=2) as ex:
        rows = list(ex.map(features, uniq, chunksize=8))
    f = pd.DataFrame(rows).sort_values("uid")
    f.to_csv(os.path.join(OUT, "orbit_features.csv"), index=False, float_format="%.12g")
    print("written", len(f), "rows; errors:", int((f.feat_error != "").sum()))

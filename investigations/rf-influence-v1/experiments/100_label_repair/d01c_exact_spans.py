"""DEVELOPMENT, exploratory. Step 1c: linear excursions at the exact spans P* of candidate (c).

d01b_linear_obs.py stores the linear excursion on a grid of spans. Candidate (c) takes it over
P* = label_v2.span_periods(mu, N, g) periods, a whole number that is on the grid only when
P* = N. This script computes it at the exact P* with the function that a later pipeline would
import (label_v2.linear_excursion), for every orbit whose P* is below the horizon for at least
one g of GLIST, i.e. mu ** N > min(GLIST): the linearly unstable orbits, in practice. mu is the
largest eigenvalue modulus of the reduced monodromy matrix at the orbit's reference state
(linear_all.npz, key lam_red; label_v2.orbit_context gives the same number).

Modes: main (neighbours_all.npz, horizons N/2 and N) and long (neighbours_long.npz, horizons
1,000 to 8,000). Writes results/100_label_repair/linear_exact_<mode>.npz. Run:
    nice -n 5 .env/bin/python experiments/100_label_repair/d01c_exact_spans.py main --workers 6
"""
import argparse
import multiprocessing as mp
import time

import numpy as np

import lr_lib as L
import label_v2 as V2

GLIST = np.array([3.0 ** (1.0 / 3.0), 1.5, 2.0, 3.0, 5.0, 9.0, 27.0])
LONG_HZ = (1000, 2000, 4000, 8000)


def work(item):
    from rfi import neighbourhood as nb
    orb, rows, spans = item["orb"], item["rows"], item["spans"]          # spans: (nG, nH) ints
    want = sorted(set(int(p) for p in np.asarray(spans).ravel()))
    out = np.full((len(rows),) + np.asarray(spans).shape, np.nan)
    for a, r in enumerate(rows):
        x, info = nb.sample_neighbour(orb, r["rho"], r["rho_index"], r["k"], r["base_seed"], "uniform")
        assert info["phase"] == r["phase"], r
        lin = V2.linear_excursion(orb, x, info["phase"], want)
        out[a] = np.vectorize(lambda p: lin[int(p)])(np.asarray(spans))
    return item["index"], [r["nidx"] for r in rows], out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=("main", "long"))
    ap.add_argument("--workers", type=int, default=6)
    a = ap.parse_args()
    assert 1 <= a.workers <= 6
    orbits = L.load_orbits()
    mu = np.load(L.OUT / "linear_all.npz")["lam_red"].max(axis=1)
    if a.mode == "main":
        n = L.load_neigh()
        alive = n["alive_m"]
        hz_of = lambda o: (o["n_mid"], o["n_final"])  # noqa: E731
    else:
        n = dict(np.load(L.OUT / "neighbours_long.npz", allow_pickle=False))
        alive = n["alive_1000"]
        hz_of = lambda o: LONG_HZ  # noqa: E731
    prep = {}
    for name in L.SETS:
        for r in L.read_jsonl(L.SETS[name] / "prep.jsonl"):
            if r.get("status") == "ok":
                prep[(name, r["id"])] = r["orb"]
    by = {}
    for i in np.nonzero(alive)[0]:
        by.setdefault(int(n["orbit"][i]), []).append(int(i))
    items, span_of = [], {}
    for o in orbits:
        if o["index"] not in by:
            continue
        hz = hz_of(o)
        spans = np.array([[V2.span_periods(mu[o["index"]], h, g) for h in hz] for g in GLIST])
        if (spans == np.array(hz)[None, :]).all():
            continue                                    # P* = N for every g: the grid value is exact
        span_of[o["index"]] = spans
        rows = [{"nidx": i, "rho": float(n["rho"][i]), "rho_index": int(n["rho_index"][i]), "k": int(n["k"][i]),
                 "base_seed": int(o["seeds"][str(int(n["seed_tag"][i]))]), "phase": float(n["phase"][i])}
                for i in by[o["index"]]]
        items.append({"index": o["index"], "orb": prep[(o["set"], o["id"])], "rows": rows, "spans": spans})
    print(len(items), "orbits,", sum(len(it["rows"]) for it in items), "neighbours", flush=True)
    nh = 2 if a.mode == "main" else len(LONG_HZ)
    nidx, Lx, sp = [], [], []
    t0 = time.time()
    with mp.get_context("spawn").Pool(a.workers) as pool:
        for j, (idx, ids, out) in enumerate(pool.imap_unordered(work, items, chunksize=2)):
            nidx += ids
            Lx.append(out)
            sp.append(np.broadcast_to(span_of[idx], (len(ids),) + span_of[idx].shape))
            if (j + 1) % 50 == 0:
                print(j + 1, "orbits", round(time.time() - t0), "s", flush=True)
    np.savez_compressed(L.OUT / f"linear_exact_{a.mode}.npz", glist=GLIST, nidx=np.array(nidx, dtype=np.int64),
                        L=np.concatenate(Lx) if Lx else np.zeros((0, len(GLIST), nh)),
                        span=np.concatenate(sp) if sp else np.zeros((0, len(GLIST), nh), int), mu=mu)
    print("done", len(nidx), "neighbours", round(time.time() - t0), "s")


if __name__ == "__main__":
    main()

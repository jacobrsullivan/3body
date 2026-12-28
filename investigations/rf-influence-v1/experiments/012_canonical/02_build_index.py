"""Step 2: orbit identities, families and the catalogue index.

Run from the investigation root (after 01_fingerprints.py):
    .env/bin/python experiments/012_canonical/02_build_index.py

Reads   every subset of every tier through rfi.catalog.load, passed through
        rfi.canonical.identity_view (whitelist: no stability field is read);
        results/012_canonical/fp/*.jsonl (step 1).
Writes  data/derived/orbit_index.csv.gz       one row per catalogue record (views included)
        data/derived/orbit_index.parquet      the same table
        data/derived/orbit_index_schema.md    column definitions
        results/012_canonical/index_summary.json   counts, overlap matrices, tolerances evidence,
                                                   unresolved cases
The family rules are written in experiments/012_canonical/README.md (section "Family rules",
frozen before any stability flag was looked at) and implemented in `assign_families` below.
"""
import collections
import hashlib
import json
import math
import pathlib
import sys
import time

import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from rfi import canonical as cn  # noqa: E402
from rfi import catalog  # noqa: E402

RES = ROOT / "results" / "012_canonical"
FP_DIR = RES / "fp"
DERIVED = ROOT / "data" / "derived"

# ----- tolerances (see README "Tolerances") ---------------------------------------------------
TSTAR_GUARD = 4            # Sofia strings: digits given up at the end of the shorter number
TOL_TSTAR = cn.TOL_TSTAR   # 1e-6 relative on the primitive T* (fingerprint clustering)
TOL_FP = cn.TOL_FP         # 1e-5 fingerprint distance
TOL_FP_UNDECIDED = 1e-3    # distances between TOL_FP and this are listed as unresolved
TWIN_TSTAR_SOFIA = 1e-12   # Sofia: distinct orbits whose T* agree better than this are twin candidates
TOL_STATE = 1e-6           # equal-mass Euler state (vx, vy) or free-fall triangle shape
TOL_TSTAR_STATE = 1e-5     # relative T* agreement required together with a state match
FP_GOOD_VIRIAL = 1e-6      # a double-precision fingerprint is "good" below this virial residual
FP_GOOD_CLOSURE = 1e-3     # ... and below this normalised closure error
CAND_TSTAR = 1e-5          # T*-only coincidences listed as unresolved candidates

# ----- frozen region grids for the equal-mass families ----------------------------------------
N_RHO, N_PHI = 4, 6        # Euler plane: rho = (vx^2 + vy^2) / (5/6) in 4 bands, phi in 6 sectors of 15 deg
FREE_X_EDGES = (0.25,)     # free-fall plane: x in [0, 0.25), [0.25, 0.5]
FREE_Y_EDGES = (0.3, 0.6)  # y in [0, 0.3), [0.3, 0.6), [0.6, 1]

SUBSETS = [  # (source, subset, view_of)
    ("benchmarks", None, None),
    ("liliao_large", "roadmap_case1", None), ("liliao_large", "roadmap_case2", None),
    ("liliao_large", "nonhier135445", None), ("liliao_large", "spatial10059", None),
    ("liliao_large", "pianotrio", "spatial10059"),
    ("liliao_planar", "equal695", None), ("liliao_planar", "freefall316", None),
    ("liliao_planar", "unequal1349", None),
    ("hristov", "stab971", None), ("hristov", "sym4860_euler", None), ("hristov", "sym4860_free", None),
    ("hristov", "euler12431", None), ("hristov", "euler_add332", None), ("hristov", "free24582", None),
    ("hristov", "fig8sat821", None), ("hristov", "chor164_nontriv", None),
    ("hristov", "chor164_triv259", None), ("hristov", "chor462", None), ("hristov", "new123", None),
    ("hristov", "euler421562", None),
    ("hristov", "euler_stable8", "euler12431"), ("hristov", "euler_free35", "euler12431"),
    ("hristov", "free_selfdual236", "free24582"),
]
# The name of view euler_stable8 states a stability property of its 8 rows.  Its MEMBERSHIP is
# therefore not used for any identity or family decision (views inherit everything from the
# parent record of the same id); it only appears as a row label in the index.


class UnionFind:
    def __init__(self):
        self.p = {}

    def find(self, x):
        self.p.setdefault(x, x)
        r = x
        while self.p[r] != r:
            r = self.p[r]
        while self.p[x] != r:
            self.p[x], x = r, self.p[x]
        return r

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            if rb < ra:
                ra, rb = rb, ra
            self.p[rb] = ra
        return ra


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


# =============================================================================================
# A. load identity fields
# =============================================================================================
def load_rows():
    rows = []
    for source, subset, view_of in SUBSETS:
        recs = catalog.load(source, subset)
        tier = catalog.tier(source, subset or "*")
        sub = subset or "benchmarks21"
        for r in recs:
            v = cn.identity_view(r)
            g, ic = v["given"], v.get("ic_strings") or {}
            m = [float(x) for x in v["masses"]]
            sf = cn.scale_free(m, v["q0"], v["v0"], v["period"], v.get("relative_rotation") or 0.0)
            row = {
                "record_id": v["id"], "source": source, "subset": sub, "tier": tier,
                "is_view": bool(view_of), "view_of": view_of or "", "dim": int(v["dim"]),
                "m1": m[0], "m2": m[1], "m3": m[2],
                "mass_ratio_min": sf["mass_ratios"][0], "mass_ratio_mid": sf["mass_ratios"][1],
                "mass_key": cn.mass_key(m), "period": float(v["period"]),
                "rel_rotation_stated": float(v.get("relative_rotation") or 0.0),
                "tstar": sf["tstar"], "tstar_source_units": sf["tstar_source_units"],
                "lstar": sf["lstar"], "energy": sf["energy"],
                "theta_canonical": sf["theta_canonical"],
                "word": g.get("free_group_word") or "", "syzygy": "", "topo_power_given": g.get("topological_power"),
                "name": g.get("name") or "", "index_n": g.get("index_n"),
                "bench_family": g.get("family") if source == "benchmarks" else "",
                "param": ic.get("parametrisation") or ic.get("convention", "")[:40],
                "p1": float("nan"), "p2": float("nan"), "tstar_str": "",
                "chor_kind": g.get("choreography_kind") or "",
                "spatial_seq": g.get("topological_sequence") or "" if source == "liliao_large" else "",
            }
            if source == "hristov":
                row["tstar_str"] = ic["T_star"]
                if ic["parametrisation"] == "euler_half_twist":
                    row["p1"], row["p2"] = float(ic["vx"]), float(ic["vy"])
                else:
                    row["p1"], row["p2"] = float(ic["x"]), float(ic["y"])
                    q = np.asarray(v["q0"], dtype=float)
                    row["_tri"] = _triangle_shape(q)
                syz = g.get("syzygy_sequence") or ""
                if syz and r.get("subset", "").startswith("euler12431"):
                    syz = syz[:-1]          # that file writes the syzygy at t = 0 and again at t = T
                row["syzygy"] = syz
            elif source == "liliao_planar":
                if sub == "freefall316":
                    row["param"] = "free_fall"
                    row["_tri"] = _triangle_shape(np.asarray(v["q0"], dtype=float))
                else:
                    row["param"] = "euler_half_twist"
                    row["p1"], row["p2"] = abs(float(ic["v1"])), abs(float(ic["v2"]))
            rows.append(row)
        log(f"loaded {source}/{sub}: {len(recs)} records (tier {tier})")
        del recs
    return rows


def _triangle_shape(q):
    """(b/a, c/a) of a triangle with sides a >= b >= c."""
    s = sorted((float(np.linalg.norm(q[i] - q[j])) for i, j in cn.PAIRS), reverse=True)
    return (s[1] / s[0], s[2] / s[0])


def load_fingerprints():
    fps = {}
    for path in sorted(FP_DIR.glob("*.jsonl")):
        n = 0
        with path.open() as fh:
            for line in fh:
                try:
                    d = json.loads(line)
                except Exception:  # noqa: BLE001
                    continue
                fps[d["id"]] = d
                n += 1
        log(f"fingerprints {path.name}: {n}")
    return fps


def fp_good(fp):
    return bool(fp and fp.get("ok") and fp.get("moments") is not None
                and fp.get("virial") is not None and abs(fp["virial"]) < FP_GOOD_VIRIAL
                and fp.get("closure") is not None and fp["closure"] < FP_GOOD_CLOSURE)


# =============================================================================================
# B. orbit identities
# =============================================================================================
def build_identities(rows, fps, summary):
    uf = UnionFind()
    basis = {}                       # record_id -> how its identity was decided
    by_id = {}
    for r in rows:
        if not r["is_view"]:
            by_id[r["record_id"]] = r
            uf.find(r["record_id"])
    unresolved = []

    # ---- B1. Sofia: published T* strings ---------------------------------------------------
    from decimal import Decimal, localcontext
    hr = [r for r in rows if r["source"] == "hristov" and not r["is_view"]]
    by_id_all = by_id
    nominal = collections.defaultdict(int)
    for r in hr:
        nominal[r["subset"]] = max(nominal[r["subset"]], cn.sig_digits(r["tstar_str"]))
    labels, gaps, spread = cn.cluster_tstar_strings(
        [(r["record_id"], r["tstar_str"], nominal[r["subset"]]) for r in hr], guard=TSTAR_GUARD)
    first = {}
    for r in hr:
        c = labels[r["record_id"]]
        if c in first:
            uf.union(first[c], r["record_id"])
        else:
            first[c] = r["record_id"]
        basis[r["record_id"]] = "sofia_tstar_string"
    g = np.sort(np.array(gaps))
    summary["sofia_tstar_rule"] = {
        "nominal_digits": dict(nominal), "guard_digits": TSTAR_GUARD,
        "clusters": len(first), "largest_relative_difference_inside_a_cluster": spread,
        "smallest_relative_gaps_between_clusters": [float(x) for x in g[:12]],
        "gap_histogram_log10": {f"[{a},{a + 2})": int(((np.log10(g) >= a) & (np.log10(g) < a + 2)).sum())
                                for a in range(-62, 0, 2) if ((np.log10(g) >= a) & (np.log10(g) < a + 2)).sum()},
    }
    log(f"B1 Sofia T* strings: {len(first)} orbits; inside spread {spread:.1e}; smallest gap {g[0]:.1e}")
    # twin candidates among Sofia orbits: successive distinct clusters with nearly equal T*
    with localcontext() as ctx:
        ctx.prec = 220
        reps_d = sorted((Decimal(by_id_all[first[c]]["tstar_str"]), first[c]) for c in first)
        sofia_twins = []
        for (da, ia), (db, ib) in zip(reps_d[:-1], reps_d[1:]):
            rel = (db - da) / db
            if rel < Decimal(TWIN_TSTAR_SOFIA):
                sofia_twins.append((ia, ib, float(rel)))
    summary["sofia_tstar_rule"]["twin_candidate_pairs_gap_below_1e-12"] = len(sofia_twins)
    build_identities.sofia_twins = sofia_twins
    sofia_cluster = {r["record_id"]: labels[r["record_id"]] for r in hr}
    # states per cluster (check: at most two Euler and two free-fall states)
    st = collections.defaultdict(set)
    for r in hr:
        st[labels[r["record_id"]]].add((r["param"], f"{r['p1']:.12e}", f"{r['p2']:.12e}"))
    cnt = collections.Counter()
    for c, s in st.items():
        e = sum(1 for x in s if x[0] == "euler_half_twist")
        f = len(s) - e
        cnt[f"{e}_euler_{f}_free"] += 1
        if e > 2 or f > 2:
            unresolved.append({"kind": "sofia_cluster_with_more_than_two_states", "cluster": int(c)})
    summary["sofia_tstar_rule"]["clusters_by_number_of_distinct_states"] = dict(cnt)

    # diagnostic: is any Sofia T* an integer multiple of another one (a listed multiple cover)?
    rep_rows = sorted(((float(by_id[first[c]]["tstar"]), first[c]) for c in first))
    reps = np.array([t for t, _ in rep_rows])
    mult = []
    with localcontext() as ctx:
        ctx.prec = 200
        for k in range(2, 24):
            tgt = reps / k
            j = np.clip(np.searchsorted(reps, tgt), 1, len(reps) - 1)
            for jj in (j - 1, j):
                rel = np.abs(reps[jj] - tgt) / tgt
                for i in np.nonzero(rel < 1e-9)[0]:
                    da = Decimal(by_id[rep_rows[i][1]]["tstar_str"])
                    db = Decimal(by_id[rep_rows[int(jj[i])][1]]["tstar_str"])
                    mult.append({"record": rep_rows[i][1], "k": k, "shorter_record": rep_rows[int(jj[i])][1],
                                 "relative_difference_from_exact_multiple": float(abs(da - k * db) / da)})
    summary["sofia_tstar_rule"]["tstar_within_1e-9_of_an_integer_multiple_of_another"] = mult
    summary["sofia_tstar_rule"]["exact_multiples_below_1e-50"] = sum(
        1 for mm in mult if mm["relative_difference_from_exact_multiple"] < 1e-50)

    # ---- B2. fingerprints: every non-Sofia record against everything with a good fingerprint
    items = []
    for rid, r in by_id.items():
        fp = fps.get(rid)
        if fp_good(fp):
            cn.attach_masses(fp, [r["m1"], r["m2"], r["m3"]])
            items.append((r["dim"], r["mass_key"], fp["tstar_prim"], rid))
        elif r["source"] != "hristov":
            basis[rid] = "singleton_no_good_fingerprint"
    items.sort()
    n_cmp = n_link = 0
    near = []                                   # pairs close in T* with their distances (evidence)
    twins = []                                  # averaged part equal, extrema different
    sofia_links = collections.defaultdict(list)  # non-Sofia rid -> [(dist, sofia rid)]
    topo_row = {rid: topo_of_row(r) for rid, r in by_id.items() if r["source"] != "liliao_large" and (r["word"] or r["syzygy"])}
    i0 = 0
    for i, (dim, mk, ts, rid) in enumerate(items):
        while (items[i0][0], items[i0][1]) != (dim, mk) or ts - items[i0][2] > 10 * TOL_TSTAR * ts:
            i0 += 1
        ra, fa = by_id[rid], fps[rid]
        for j in range(i0, i):
            rid2 = items[j][3]
            rb, fb = by_id[rid2], fps[rid2]
            if ra["source"] == "hristov" and rb["source"] == "hristov":
                continue                         # Sofia pairs are decided by B1 (audited in step 3)
            n_cmp += 1
            dt = abs(fa["tstar_prim"] - fb["tstar_prim"]) / ts
            dl = abs(fa["lstar"] - fb["lstar"])
            d = cn.fp_distance(fa, fb)
            d0 = cn.fp_distance(fa, fb, use_extrema=False)
            near.append((rid2, rid, dt, dl, d, d0))
            if not (dt <= TOL_TSTAR and dl <= 10 * TOL_TSTAR * max(1.0, fa["lstar"])):
                continue
            if d < TOL_FP:
                ta, tb = topo_row.get(rid), topo_row.get(rid2)
                if ta is not None and tb is not None and ta[0] != tb[0]:
                    # two sources (or one source twice) give different topological classes:
                    # not the same orbit, whatever the fingerprints say at this accuracy
                    unresolved.append({"kind": "fingerprints_equal_but_topological_classes_differ",
                                       "a": rid2, "b": rid, "fp_dist": float(d), "dtstar_rel": float(dt)})
                    twins.append((rid2, rid, dt, d, d0, "different_topological_class"))
                    continue
                if "hristov" in (ra["source"], rb["source"]):
                    s_id, o_id = (rid, rid2) if ra["source"] == "hristov" else (rid2, rid)
                    sofia_links[o_id].append((d, s_id))
                else:
                    uf.union(rid, rid2)
                    n_link += 1
            elif d0 < TOL_FP:
                twins.append((rid2, rid, dt, d, d0, "extrema_differ"))
            elif d < TOL_FP_UNDECIDED:
                unresolved.append({"kind": "fingerprint_distance_between_tolerance_and_1e-3", "a": rid2, "b": rid,
                                   "fp_dist": float(d), "fp_dist_no_extrema": float(d0), "dtstar_rel": float(dt)})
    for o_id, lst in sofia_links.items():
        lst.sort()
        cl = {}
        for d, s_id in lst:
            cl.setdefault(sofia_cluster[s_id], (d, s_id))
        best = min(cl.values())
        uf.union(o_id, best[1])
        basis[o_id] = "fingerprint_match_to_sofia"
        n_link += 1
        if len(cl) > 1:
            unresolved.append({"kind": "fingerprint_matches_more_than_one_sofia_orbit", "record": o_id,
                               "candidates": [[s, float(d)] for d, s in sorted(cl.values())]})
    pd.DataFrame(twins, columns=["a", "b", "dtstar_rel", "fp_dist", "fp_dist_no_extrema", "why"]).to_csv(
        RES / "twin_candidates_fingerprint.csv", index=False)
    summary["twin_candidates_fingerprint"] = {
        "pairs": len(twins),
        "by_subset_of_a": dict(collections.Counter(by_id[t[0]]["subset"] for t in twins))}
    build_identities.twins = twins
    for rid, r in by_id.items():
        if r["source"] != "hristov" and rid not in basis:
            basis[rid] = "fingerprint"
    log(f"B2 fingerprints: {len(items)} good, {n_cmp} comparisons, {n_link} links")
    near_df = pd.DataFrame(near, columns=["a", "b", "dtstar_rel", "dlstar", "fp_dist", "fp_dist_no_extrema"])
    near_df.to_csv(RES / "fingerprint_near_pairs.csv", index=False)
    d = near_df["fp_dist"].to_numpy()
    summary["fingerprint_rule"] = {
        "good_fingerprints": len(items), "pairs_compared_within_10x_tol_tstar": int(n_cmp),
        "links": int(n_link),
        "fp_distance_histogram_log10": {f"[{a},{a + 1})": int(((np.log10(np.maximum(d, 1e-300)) >= a) & (np.log10(np.maximum(d, 1e-300)) < a + 1)).sum())
                                        for a in range(-17, 2) if ((np.log10(np.maximum(d, 1e-300)) >= a) & (np.log10(np.maximum(d, 1e-300)) < a + 1)).sum()},
    }

    # ---- B3. Shanghai equal-mass rows against Sofia by starting state -----------------------
    hr_e = [r for r in hr if r["param"] == "euler_half_twist"]
    tree = cKDTree(np.array([(r["p1"], r["p2"]) for r in hr_e]))
    n3 = 0
    dist3 = []
    for r in rows:
        if r["subset"] != "equal695":
            continue
        dd, ii = tree.query((r["p1"], r["p2"]), k=4)
        hit = None
        for dq, iq in zip(dd, ii):
            s = hr_e[iq]
            dts = abs(s["tstar"] - r["tstar"]) / r["tstar"]
            if dq < TOL_STATE and dts < TOL_TSTAR_STATE:
                hit = (dq, dts, s)
                break
        dist3.append(float(dd[0]))
        if hit:
            uf.union(r["record_id"], hit[2]["record_id"])
            basis[r["record_id"]] = "start_state_match_to_sofia"
            n3 += 1
    dist3 = np.array(dist3)
    summary["equal695_vs_sofia_state_match"] = {
        "matched": n3, "nearest_state_distance_counts": {f"<{t:g}": int((dist3 < t).sum()) for t in (1e-9, 1e-8, 1e-7, 1e-6, 1e-5, 1e-4, 1e-3)}}
    log(f"B3 equal695 matched to a Sofia Euler state: {n3} of 695")

    hr_f = [r for r in hr if r["param"] == "free_fall"]
    treef = cKDTree(np.array([r["_tri"] for r in hr_f]))
    n4 = 0
    dist4 = []
    for r in rows:
        if r["subset"] != "freefall316" or r["mass_key"] != cn.mass_key([1, 1, 1]):
            continue
        dd, ii = treef.query(r["_tri"], k=4)
        hit = None
        for dq, iq in zip(dd, ii):
            s = hr_f[iq]
            if dq < TOL_STATE and abs(s["tstar"] - r["tstar"]) / r["tstar"] < TOL_TSTAR_STATE:
                hit = s
                break
        dist4.append(float(dd[0]))
        if hit:
            uf.union(r["record_id"], hit["record_id"])
            basis[r["record_id"]] = "start_state_match_to_sofia"
            n4 += 1
    summary["freefall316_equal_mass_vs_sofia_state_match"] = {
        "matched": n4, "of": len(dist4), "nearest_shape_distances": sorted(dist4)}
    log(f"B4 freefall316 (1,1,1) matched to a Sofia stop triangle: {n4} of {len(dist4)}")

    # ---- B5. T*-only coincidences with Sofia that nothing above confirmed: listed, not merged
    ts_sorted = sorted((r["tstar"], r["record_id"]) for r in hr)
    tsv = np.array([t for t, _ in ts_sorted])
    eqm = cn.mass_key([1, 1, 1])
    rejected = []
    cluster_members = collections.defaultdict(list)
    for r in hr:
        cluster_members[sofia_cluster[r["record_id"]]].append(r["record_id"])
    sofia_roots = {uf.find(r["record_id"]) for r in hr}
    for rid, r in by_id.items():
        if r["source"] == "hristov" or r["mass_key"] != eqm or r["dim"] != 2 or r["lstar"] > 1e-9:
            continue
        if uf.find(rid) in sofia_roots:
            continue
        fp = fps.get(rid) or {}
        tsr = r["tstar"] / max(int(fp.get("prim_mult") or 1), 1) if fp_good(fp) else r["tstar"]
        j = int(np.searchsorted(tsv, tsr))
        for jj in (j - 1, j):
            if 0 <= jj < len(tsv) and abs(tsv[jj] - tsr) / tsr < CAND_TSTAR:
                srid = ts_sorted[jj][1]
                case = {"record": rid, "sofia_record": srid, "dtstar_rel": float(abs(tsv[jj] - tsr) / tsr)}
                # any record of that Sofia orbit with a good fingerprint
                mates = [x for x in cluster_members[sofia_cluster[srid]] if fp_good(fps.get(x))]
                if fp_good(fp) and mates:
                    for x in mates:
                        cn.attach_masses(fps[x], [1.0, 1.0, 1.0])
                    cn.attach_masses(fp, [1.0, 1.0, 1.0])
                    case["fp_dist"] = float(min(cn.fp_distance(fp, fps[x]) for x in mates))
                    case["fp_dist_no_extrema"] = float(min(cn.fp_distance(fp, fps[x], False) for x in mates))
                    rejected.append(case)
                else:
                    unresolved.append(dict(kind="tstar_coincidence_with_sofia_not_confirmed",
                                           fingerprint_good=[fp_good(fp), bool(mates)], **case))
    summary["tstar_coincidences_with_sofia_rejected_by_fingerprint"] = len(rejected)
    (RES / "tstar_coincidences_rejected.json").write_text(json.dumps(rejected, indent=1))
    return uf, basis, unresolved


# =============================================================================================
# C. families (rules frozen in README.md before any flag was read)
# =============================================================================================
def euler_cell(vx, vy):
    rho = (vx * vx + vy * vy) / (5.0 / 6.0)
    phi = math.degrees(math.atan2(abs(vy), abs(vx)))
    i = min(int(rho * N_RHO), N_RHO - 1)
    j = min(int(phi / (90.0 / N_PHI)), N_PHI - 1)
    return f"EQ-E-r{i}p{j}"


def free_cell(x, y):
    i = sum(1 for e in FREE_X_EDGES if abs(x) >= e)
    j = sum(1 for e in FREE_Y_EDGES if abs(y) >= e)
    return f"EQ-F-x{i}y{j}"


def topo_of_row(r):
    """(class, root, power) from a word (preferred) or a syzygy sequence of the row, else None."""
    if r["source"] == "liliao_large":
        return None
    if r["word"] and r["subset"] != "freefall316":
        return cn.topological_class(word=r["word"])
    if r["syzygy"] and r["subset"] in ("stab971", "euler12431"):
        return cn.topological_class(syzygy=r["syzygy"])
    return None


def topo_label(t, root_only=False):
    """Short printable label of a topological class (class, root, power)."""
    if t is None:
        return "" if not root_only else "?"
    c, root, power = t
    if c == "":
        return "0"
    lab = root if len(root) <= 24 else f"L{len(root)}-" + hashlib.sha1(root.encode()).hexdigest()[:10]
    return lab if root_only else f"{lab}^{power}"


def assign_families(rows, orbit_of, summary):
    eqm = cn.mass_key([1, 1, 1])
    members = collections.defaultdict(list)
    for r in rows:
        if not r["is_view"]:
            members[orbit_of[r["record_id"]]].append(r)

    # topological class per orbit (from any record that gives a word or a syzygy sequence)
    topo = {}
    topo_conflicts = []
    n_multi = n_multi_word_and_syz = 0
    for oid, rs in members.items():
        seen = {}
        kinds, subs = set(), set()
        for r in rs:
            t = topo_of_row(r)
            if t is not None:
                seen.setdefault(t[0], []).append(r["record_id"])
                subs.add(r["subset"])
                kinds.add("word" if (r["word"] and r["subset"] != "freefall316") else "syzygy")
        if seen:
            if len(subs) > 1:
                n_multi += 1
                n_multi_word_and_syz += len(kinds) > 1
            if len(seen) > 1:
                topo_conflicts.append({"orbit": oid, "classes": {k[:60]: v[:3] for k, v in seen.items()}})
            c = sorted(seen)[0]
            root, power = cn.primitive_root(c)
            topo[oid] = (c, root, power)
    summary["topological_class_conflicts_within_one_orbit"] = len(topo_conflicts)
    summary["topological_class_check"] = {
        "orbits_with_a_class_from_two_or_more_subsets": n_multi,
        "of_which_one_from_a_word_and_one_from_a_syzygy_sequence": n_multi_word_and_syz,
        "conflicts": len(topo_conflicts), "orbits_with_a_class": len(topo) + 0}
    (RES / "topo_conflicts.json").write_text(json.dumps(topo_conflicts, indent=1))

    # word -> family of the equal-mass orbit with that word (for unequal1349)
    fam, rule = {}, {}
    fuf = UnionFind()
    PREC = ["mass_sheet", "spatial_name", "bench_construction", "fig8_source", "fig8_topology",
            "euler_cell", "freefall_cell", "unequal_word_link", "unequal_word", "freefall_mass_triple"]

    def candidates(oid, rs):
        out = []
        for r in rs:
            s, sub = r["source"], r["subset"]
            if s == "liliao_large" and sub in ("nonhier135445", "roadmap_case1", "roadmap_case2"):
                out.append(("mass_sheet", {"nonhier135445": "LL-NH", "roadmap_case1": "LL-RM1",
                                           "roadmap_case2": "LL-RM2"}[sub]))
            elif s == "liliao_large":
                out.append(("spatial_name", f"LL3D-O{int(r['index_n'])}"))
            elif s == "benchmarks" and r["bench_family"] != "figure_eight":
                out.append(("bench_construction", f"BENCH-{r['bench_family']}"))
            elif s == "benchmarks":
                out.append(("fig8_source", "EQ-FIG8"))   # the figure-eight itself
            elif sub in ("fig8sat821", "chor462", "chor164_triv259"):
                out.append(("fig8_source", "EQ-FIG8"))
        t = topo.get(oid)
        equal_planar_zero_l = all(r["mass_key"] == eqm and r["dim"] == 2 and r["lstar"] < 1e-9 for r in rs)
        if equal_planar_zero_l:
            if t and t[1] == "123":
                out.append(("fig8_topology", "EQ-FIG8"))
            eul = sorted((r["period"], r["p1"], r["p2"]) for r in rs if r["param"] == "euler_half_twist")
            fre = sorted((r["period"], r["p1"], r["p2"]) for r in rs
                         if r["param"] == "free_fall" and r["source"] == "hristov")
            if eul:
                # canonical Euler state of the orbit: the listed state with the shortest period T
                out.append(("euler_cell", euler_cell(eul[0][1], eul[0][2])))
            elif fre:
                out.append(("freefall_cell", free_cell(fre[0][1], fre[0][2])))
            else:
                ff = sorted((r["period"], r["record_id"]) for r in rs if r["subset"] == "freefall316")
                if ff:
                    q = by_param_free[ff[0][1]]
                    out.append(("freefall_cell", free_cell(q[0], q[1])))
        return out

    # free-fall (x, y) of Shanghai equal-mass free-fall rows, in the Sofia fundamental region
    by_param_free = {}
    for r in rows:
        if r["subset"] == "freefall316" and r["mass_key"] == eqm:
            b, c = r["_tri"]                       # sides 1 >= b >= c: P at distance b from (-1/2, 0)
            x = (b * b - c * c) / 2.0
            y = math.sqrt(max(b * b - (x + 0.5) ** 2, 0.0))
            by_param_free[r["record_id"]] = (x, y)

    pending_unequal = []
    for oid, rs in members.items():
        cands = candidates(oid, rs)
        if cands:
            cands.sort(key=lambda c: PREC.index(c[0]))
            top = [c for c in cands if c[0] == cands[0][0]]
            fam[oid], rule[oid] = top[0][1], top[0][0]
            for c in top[1:]:
                fuf.union(top[0][1], c[1])          # same precedence class: merge the families
            fuf.find(top[0][1])
        else:
            pending_unequal.append(oid)

    # class of the word -> the equal695 orbit with that class (used only when it is unique)
    word_orbits = collections.defaultdict(set)
    for oid, rs in members.items():
        if oid in fam and oid in topo and any(r["subset"] == "equal695" for r in rs):
            word_orbits[topo[oid][0]].add(oid)
    n_amb = 0
    for oid in pending_unequal:
        rs = members[oid]
        r0 = rs[0]
        if r0["subset"] == "unequal1349":
            t = topo.get(oid)
            c = t[0] if t else ""
            if c and len(word_orbits.get(c, ())) == 1:
                fam[oid], rule[oid] = fam[next(iter(word_orbits[c]))], "unequal_word_link"
            else:
                n_amb += len(word_orbits.get(c, ())) > 1
                h = hashlib.sha1(c.encode()).hexdigest()[:10]
                fam[oid], rule[oid] = f"LLU-W-{h}", "unequal_word"
        elif r0["subset"] == "freefall316":
            fam[oid] = "LLF-m" + "_".join(f"{x:g}" for x in (r0["m1"], r0["m2"], r0["m3"]))
            rule[oid] = "freefall_mass_triple"
        else:
            fam[oid], rule[oid] = f"UNASSIGNED-{oid}", "none"
    summary["unequal_orbits_whose_class_matches_several_equal695_orbits"] = int(n_amb)
    merged = collections.defaultdict(set)
    for f in list(fuf.p):
        merged[fuf.find(f)].add(f)
    summary["families_merged_by_shared_orbits_or_words"] = {k: sorted(v) for k, v in merged.items() if len(v) > 1}
    fam = {oid: fuf.find(f) if f in fuf.p else f for oid, f in fam.items()}
    return fam, rule, topo


SCHEMA = r"""# data/derived/orbit_index: columns

Written by `experiments/012_canonical/02_build_index.py` on {when}. {n} rows: one per catalogue
record of every subset of every tier, views included (`is_view`). Files: `orbit_index.csv.gz`
and `orbit_index.parquet` (same content). **No column was derived from a stability field**, and
none may be used as a predictor input without the leak audit
(`experiments/012_canonical/LEAK_AUDIT_DESIGN.md`). Empty text cells (`view_of`, `twin_group`,
`topo_class`) are read as missing values by pandas from the CSV; the parquet file keeps them
as empty strings.

| column | meaning |
|---|---|
| `record_id` | the loader's record id (views repeat the id of their parent record) |
| `source`, `subset`, `tier` | as in `rfi.catalog` (`benchmarks21` = the 21 benchmark orbits) |
| `is_view`, `view_of` | the subset is a view of another subset; do not count its rows twice |
| `dim` | 2 or 3 |
| `orbit_id` | same value = same primitive orbit up to scale, mass unit, body order, phase, rotation, reflection, time reversal; across subsets and sources |
| `orbit_n_records` | number of non-view records with this `orbit_id` |
| `identity_basis` | how the identity of this record was decided: `sofia_tstar_string`, `fingerprint`, `fingerprint_match_to_sofia`, `start_state_match_to_sofia`, `singleton_no_good_fingerprint` |
| `family_id`, `family_rule` | family and the rule that assigned it (`experiments/012_canonical/FAMILY_RULES.md`) |
| `subfamily_id` | for the equal-mass cells: cell plus primitive root of the reduced syzygy class (`?` unknown, `0` trivial). Not a safe split unit |
| `family_alt` | alternative family; differs from `family_id` only for `spatial10059`: canonical topological sequence of the source instead of the name `O_n` |
| `twin_group` | non-empty for orbits linked as twin candidates: distinct orbits with equal scale-free period and time averages (fingerprint rule), or Sofia orbits whose T* agree to better than 1e-12. Keep a twin group on one side of a split |
| `tstar` | T \|E\|^(3/2) / mbar^(5/2) of the STATED period, mbar = (m1+m2+m3)/3 (equals the Sofia T* for unit masses) |
| `tstar_prim` | the same for the primitive period (`tstar / prim_mult`) |
| `tstar_source_units` | T \|E\|^(3/2) with the masses as given (the Shanghai tables' T*) |
| `lstar` | \|L\| \|E\|^(1/2) / mbar^(5/2) |
| `prim_mult` | k if the record is k circuits of a shorter (relative) periodic orbit, else 1; 0 for a relative equilibrium. `prim_mult_basis`: `integration` (state at T/k compared up to a rotation, tolerance 1e-4), `source_statement` (Sofia rows not integrated: the source states the full period), `not_determined` |
| `prim_mismatch` | normalised mismatch at T/prim_mult (apply a stricter threshold if needed) |
| `nearest_other_subperiod_mismatch` | smallest mismatch at T/k over the k that were NOT accepted |
| `rel_rotation` | rotation over the primitive period in canonical form: theta x sign(L_z) in (-pi, pi] for planar orbits with L != 0, \|theta\| otherwise |
| `rel_rotation_stated` | the record's `relative_rotation` |
| `m1`, `m2`, `m3` | masses as given |
| `mass_ratio_min`, `mass_ratio_mid` | m_min / m_max, m_mid / m_max |
| `period` | T as given |
| `fp_quality` | `good` (double-precision or multiprecision fingerprint with virial residual < 1e-6 and closure < 1e-3), `poor`, `none` (not integrated). A numerical diagnostic: never a feature |
| `topo_class` | reduced cyclic syzygy class from a given word or syzygy sequence, as root^power (`0` trivial; empty if none given) |
"""


# =============================================================================================
# main
# =============================================================================================
def main():
    summary = {"created": time.strftime("%Y-%m-%d %H:%M:%S"), "tolerances": {
        "TSTAR_GUARD": TSTAR_GUARD, "TOL_TSTAR": TOL_TSTAR, "TOL_FP": TOL_FP, "TOL_SUB": cn.TOL_SUB,
        "TOL_STATE": TOL_STATE, "TOL_TSTAR_STATE": TOL_TSTAR_STATE, "FP_GOOD_VIRIAL": FP_GOOD_VIRIAL,
        "FP_GOOD_CLOSURE": FP_GOOD_CLOSURE, "K_HARM": cn.K_HARM, "SUB_KMAX": cn.SUB_KMAX}}
    rows = load_rows()
    fps = load_fingerprints()
    uf, basis, unresolved = build_identities(rows, fps, summary)

    # ---- orbit ids: numbered in the order (mass key, dim, primitive T*, first record id)
    by_id = {r["record_id"]: r for r in rows if not r["is_view"]}
    groups = collections.defaultdict(list)
    for rid in by_id:
        groups[uf.find(rid)].append(rid)

    def tprim(rid):
        fp = fps.get(rid)
        r = by_id[rid]
        if fp_good(fp):
            return fp["tstar_prim"]
        return r["tstar"]
    keyed = []
    for root, ids in groups.items():
        ids.sort()
        r = by_id[ids[0]]
        keyed.append((r["dim"], r["mass_key"], min(tprim(x) for x in ids), ids[0], root))
    keyed.sort()
    orbit_of = {}
    for n, (_, _, _, _, root) in enumerate(keyed, 1):
        oid = f"orb-{n:06d}"
        for rid in groups[root]:
            orbit_of[rid] = oid
    log(f"orbits: {len(keyed)} from {len(by_id)} primary records")

    fam, rule, topo = assign_families(rows, orbit_of, summary)

    # ---- twin candidates (distinct orbits that time averages cannot tell apart)
    tw_uf = UnionFind()
    tw_pairs = [(orbit_of[a], orbit_of[b]) for a, b, *_ in build_identities.twins] \
        + [(orbit_of[a], orbit_of[b]) for a, b, _ in build_identities.sofia_twins]
    for a, b in tw_pairs:
        if a != b:
            tw_uf.union(a, b)
    twin_group = {o: "tw-" + tw_uf.find(o)[4:] for o in tw_uf.p}

    # ---- spatial: merge name families that share an orbit (duplicates, multiple covers)
    #      or are linked by a twin pair
    sp_uf = UnionFind()
    sp_orb = collections.defaultdict(set)
    for r in rows:
        if r["subset"] == "spatial10059":
            sp_orb[orbit_of[r["record_id"]]].add(f"LL3D-O{int(r['index_n'])}")
    for oid, names in sp_orb.items():
        names = sorted(names)
        for nme in names[1:]:
            sp_uf.union(names[0], nme)
        sp_uf.find(names[0])
    n_sp_tw = 0
    for a, b in tw_pairs:
        if a in sp_orb and b in sp_orb:
            sp_uf.union(sorted(sp_orb[a])[0], sorted(sp_orb[b])[0])
            n_sp_tw += 1
    for oid in sp_orb:
        fam[oid] = sp_uf.find(sorted(sp_orb[oid])[0])
    summary["spatial_twin_pairs_used_to_merge_names"] = n_sp_tw
    split = [(a, b) for a, b in tw_pairs if a != b and fam[a] != fam[b]]
    summary["twin_pairs_in_different_families"] = {"count": len(split), "pairs": [
        [a, fam[a], b, fam[b]] for a, b in split[:50]]}
    summary["spatial_name_families"] = {"names": len({n for s in sp_orb.values() for n in s}),
                                        "after_merging_shared_orbits": len({sp_uf.find(n) for n in sp_uf.p})}

    # ---- alternative family for the spatial catalogue: canonical topological sequence
    alt, alt_raw = {}, {}
    for r in rows:
        if r["subset"] == "spatial10059":
            oid = orbit_of[r["record_id"]]
            seq = r["spatial_seq"]
            has = bool(seq) and seq.upper() != "NULL"
            alt.setdefault(oid, set()).add(cn.canonical_syzygy(seq, reduce=True) if has else None)
            alt_raw.setdefault(oid, set()).add(cn.canonical_syzygy(seq, reduce=False) if has else None)
    multi = [oid for oid, n in collections.Counter(
        orbit_of[r["record_id"]] for r in rows if r["subset"] == "spatial10059").items() if n > 1]
    summary["spatial_sequence_check_on_orbits_listed_more_than_once"] = {
        "orbits": len(multi),
        "same_canonical_sequence_unreduced": sum(1 for o in multi if len(alt_raw[o]) == 1),
        "same_canonical_sequence_reduced": sum(1 for o in multi if len(alt[o]) == 1)}
    alt_uf = UnionFind()
    n_alt_conf = 0
    for oid, cs in alt.items():
        cs = sorted(x if x is not None else "NULL" for x in cs)
        if len(cs) > 1:
            n_alt_conf += 1
        for c in cs[1:]:
            alt_uf.union(cs[0], c)
        alt_uf.find(cs[0])
    alt_fam = {}
    for oid, cs in alt.items():
        c = alt_uf.find(sorted(x if x is not None else "NULL" for x in cs)[0])
        alt_fam[oid] = "LL3D-T-" + (hashlib.sha1(c.encode()).hexdigest()[:10] if c != "NULL" else "NULL")
    summary["spatial_alt_families"] = {
        "orbits_listed_twice_with_different_canonical_reduced_sequence": n_alt_conf,
        "families": len(set(alt_fam.values()))}

    # ---- assemble the table
    n_rec = collections.Counter(orbit_of.values())
    out = []
    for r in rows:
        rid = r["record_id"]
        oid = orbit_of[rid]
        fp = fps.get(rid) or {}
        good = fp_good(fp)
        t = topo.get(oid)
        prim = int(fp["prim_mult"]) if good else 1
        if r["source"] == "hristov":
            prim_basis = "integration" if good else "source_statement"
        else:
            prim_basis = "integration" if good else "not_determined"
        tprim_v = fp["tstar_prim"] if good else r["tstar"]
        sm = fp.get("sub_mismatch") or []
        mis_prim = sm[prim - 2] if (good and prim >= 2 and prim - 2 < len(sm)) else float("nan")
        mis_next = min([x for k, x in enumerate(sm, 2) if x is not None and not (prim >= 2 and prim % k == 0)],
                       default=float("nan")) if good else float("nan")
        relrot = fp["theta_prim"] if good else r["theta_canonical"]
        f = fam[oid]
        sub_f = f + "|" + topo_label(t, root_only=True) \
            if rule[oid] in ("euler_cell", "freefall_cell") else f
        out.append({
            "record_id": rid, "source": r["source"], "subset": r["subset"], "tier": r["tier"],
            "is_view": r["is_view"], "view_of": r["view_of"], "dim": r["dim"],
            "orbit_id": oid, "orbit_n_records": n_rec[oid], "identity_basis": basis.get(rid, ""),
            "family_id": f, "family_rule": rule[oid], "subfamily_id": sub_f,
            "family_alt": alt_fam.get(oid, f), "twin_group": twin_group.get(oid, ""),
            "tstar": r["tstar"], "tstar_prim": tprim_v, "tstar_source_units": r["tstar_source_units"],
            "lstar": r["lstar"], "prim_mult": prim, "prim_mult_basis": prim_basis,
            "prim_mismatch": mis_prim, "nearest_other_subperiod_mismatch": mis_next,
            "rel_rotation": relrot, "rel_rotation_stated": r["rel_rotation_stated"],
            "m1": r["m1"], "m2": r["m2"], "m3": r["m3"],
            "mass_ratio_min": r["mass_ratio_min"], "mass_ratio_mid": r["mass_ratio_mid"],
            "period": r["period"],
            "fp_quality": "good" if good else ("poor" if fp else "none"),
            "topo_class": topo_label(t),
        })
    df = pd.DataFrame(out)
    DERIVED.mkdir(parents=True, exist_ok=True)
    df.to_csv(DERIVED / "orbit_index.csv.gz", index=False, float_format="%.15g")
    df.to_parquet(DERIVED / "orbit_index.parquet", index=False)
    log(f"wrote {len(df)} rows")
    (DERIVED / "orbit_index_schema.md").write_text(SCHEMA.format(n=len(df), when=summary["created"]))

    # ---- summary tables
    prim_df = df[~df["is_view"]]
    per = []
    for (src, sub), g in df.groupby(["source", "subset"], sort=False):
        per.append({"source": src, "subset": sub, "tier": g["tier"].iloc[0], "view": bool(g["is_view"].iloc[0]),
                    "records": len(g), "orbits": g["orbit_id"].nunique(), "families": g["family_id"].nunique(),
                    "subfamilies": g["subfamily_id"].nunique(), "families_alt": g["family_alt"].nunique(),
                    "fp_good": int((g["fp_quality"] == "good").sum()),
                    "prim_mult_gt1": int((g["prim_mult"] > 1).sum())})
    summary["per_subset"] = per
    summary["overall"] = {
        "rows_including_views": len(df), "primary_records": len(prim_df),
        "orbits": prim_df["orbit_id"].nunique(), "families": prim_df["family_id"].nunique(),
        "subfamilies": prim_df["subfamily_id"].nunique(),
        "by_source": {s: {"records": len(g), "orbits": g["orbit_id"].nunique(), "families": g["family_id"].nunique()}
                      for s, g in prim_df.groupby("source")},
        "by_tier": {s: {"records": len(g), "orbits": g["orbit_id"].nunique(), "families": g["family_id"].nunique()}
                    for s, g in prim_df.groupby("tier")},
        "family_rule_counts_orbits": prim_df.drop_duplicates("orbit_id")["family_rule"].value_counts().to_dict(),
    }
    subs = [s for s in df["subset"].unique()]
    orbs = {s: set(df.loc[df["subset"] == s, "orbit_id"]) for s in subs}
    summary["overlap_orbits"] = {a: {b: len(orbs[a] & orbs[b]) for b in subs} for a in subs}
    fams = {s: set(df.loc[df["subset"] == s, "family_id"]) for s in subs}
    summary["overlap_families"] = {a: {b: len(fams[a] & fams[b]) for b in subs} for a in subs}
    # Sofia against Shanghai, equal masses
    sof = set(prim_df.loc[prim_df["source"] == "hristov", "orbit_id"])
    cross = {}
    for sub in ("equal695", "freefall316", "nonhier135445", "roadmap_case1", "roadmap_case2", "benchmarks21"):
        g = prim_df[(prim_df["subset"] == sub)]
        ge = g[(g["mass_ratio_min"] > 1 - 1e-9)]
        cross[sub] = {"equal_mass_records": len(ge), "equal_mass_orbits": ge["orbit_id"].nunique(),
                      "orbits_also_in_sofia": len(set(ge["orbit_id"]) & sof)}
    summary["sofia_vs_shanghai_equal_mass"] = cross
    # tiers sharing an orbit (leak channel: a sealed record whose orbit is listed in an open tier)
    tiers_of = prim_df.groupby("orbit_id")["tier"].agg(lambda s: tuple(sorted(set(s))))
    summary["orbits_by_tier_combination"] = {"+".join(k): int(v) for k, v in tiers_of.value_counts().items()}
    lock = prim_df[prim_df["tier"] == "lockbox"]
    open_orbs = set(prim_df.loc[prim_df["tier"] != "lockbox", "orbit_id"])
    leak = lock[lock["orbit_id"].isin(open_orbs)]
    summary["lockbox_records_whose_orbit_is_in_an_open_tier"] = {
        "records": len(leak), "orbits": leak["orbit_id"].nunique(),
        "by_subset": leak["subset"].value_counts().to_dict()}
    leak_ids = df[df["orbit_id"].isin(set(leak["orbit_id"]))][["orbit_id", "record_id", "subset", "tier"]]
    leak_ids.sort_values(["orbit_id", "tier"]).to_csv(RES / "lockbox_orbits_in_open_tiers.csv", index=False)
    lock_fams = set(lock["family_id"])
    open_fams = set(prim_df.loc[prim_df["tier"] != "lockbox", "family_id"])
    summary["lockbox_families_shared_with_open_tiers"] = sorted(lock_fams & open_fams)[:200]
    summary["lockbox_families_shared_with_open_tiers_count"] = len(lock_fams & open_fams)
    summary["n_unresolved"] = collections.Counter(u["kind"] for u in unresolved)
    (RES / "unresolved_cases.json").write_text(json.dumps(unresolved, indent=1))
    # multiplicities and sub-period statistics
    summary["prim_mult_counts"] = {s: g["prim_mult"].value_counts().sort_index().to_dict()
                                   for s, g in prim_df[prim_df["fp_quality"] == "good"].groupby("subset")}
    summary["fp_quality_counts"] = {s: g["fp_quality"].value_counts().to_dict() for s, g in prim_df.groupby("subset")}
    (RES / "index_summary.json").write_text(json.dumps(summary, indent=1, default=str))
    log("summary written")


if __name__ == "__main__":
    main()

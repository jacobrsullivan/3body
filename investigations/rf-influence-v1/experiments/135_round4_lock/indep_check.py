"""Round 4, experiment 135 (the pre-pilot lock): independent check of the candidate lists.

DEVELOPMENT PHASE of round 4, before the round-4 freeze. Reads list files, label files, the
pilot selection and parameter files; forms the draws again with numpy alone; integrates nothing
and computes nothing on an orbit. No neighbour, no sampler draw, no radius.

Written for the first pre-pilot lock by the agent `prepilot-lock`; changed by the agent
`lock-rebuild` for the label files as formed again after LOGBOOK.md entry 26, decision 1 (a
record is used when it closes to 1e-12 after the frozen preparation: field `closure_state`).
Changed by the agent `lock-final` in one line: the largest multiplier moduli of the linearly
unstable orbits that each walk takes are stored in full (LOGBOOK.md entry 27, decision 9).

Run from the campaign folder, with PYTHONDONTWRITEBYTECODE=1 exported:
    .env/bin/python -B experiments/135_round4_lock/indep_check.py
Writes experiments/135_round4_lock/indep_check.json. Exit status 1 when a check fails.
"""
import json, math, csv, itertools, collections, pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
R = ROOT / "results/131_round4_families"
out = {"status": "DEVELOPMENT PHASE of round 4, before the round-4 freeze: parameters, labels and scope flags only; no neighbour and no radius"}
fail = []
def rows(k, n, w):
    rng = np.random.default_rng([20270104, k]); return [rng.random(w) for _ in range(n)]
def lu(lo, hi, u): return float(math.exp(math.log(lo) + float(u) * (math.log(hi) - math.log(lo))))
def un(lo, hi, u): return float(lo + float(u) * (hi - lo))
def close(a, b, tol=1e-13): return abs(a - b) <= tol * max(abs(a), abs(b), 1e-300)
def load(s, kind): return json.loads((R / "lists" / f"{s}_{kind}_records.json").read_text())
def labels(s, kind): return [json.loads(l) for l in (R / "labels" / f"{s}_{kind}_labels.jsonl").read_text().splitlines()]
USED = ("closed_as_generated", "closed_by_preparation")

# ---- 1. draws against the stated streams and regions
bad = collections.Counter()
def n1(u): return {"mu_in": lu(3e-5, 3e-4, u[0]), "mu_out": lu(3e-5, 3e-4, u[1]), "c": un(0.15, 0.60, u[2])}
def n2(u): return {"m_in": lu(0.005, 0.05, u[0]), "m_out": lu(0.005, 0.05, u[1]), "eps_in": (1 if u[3] < 0.5 else -1) * un(0.25, 0.60, u[2])}
def n3(u, res):
    p, q = ((2, 1), (3, 1), (3, 2))[res]; lo, hi = ((0.003, 0.03), (0.003, 0.03), (0.001, 0.006))[res]
    return {"p": p, "q": q, "m_in": lu(lo, hi, u[0]), "m_out": lu(lo, hi, u[1]), "eps_in": (1 if u[3] < 0.5 else -1) * un(0.02, 0.45, u[2]),
            "sign_out": 1 if u[4] < 0.5 else -1, "side": 1 if u[5] < 0.5 else -1}
def kk(u): return {"beta": un(0.08, 1.25, u[0]), "q": 10.0 ** un(-1.5, 0.0, u[1]), "e": un(0.10, 0.60, u[2])}
def u4(u): return {"q_in": un(0.20, 0.60, u[0]), "q_out": un(0.20, 0.80, u[1]), "X": math.exp(un(math.log(3.0), math.log(9.0), u[2]))}
spec = {"N1": (11, 21, 3, lambda u, j, e: n1(u)), "N2": (12, 22, 4, lambda u, j, e: n2(u)),
        "N3": (13, 23, 6, lambda u, j, e: n3(u, ((j + j // 6) % 3) if e else j % 3)),
        "K": (14, None, 3, lambda u, j, e: kk(u)), "U4": (15, None, 3, lambda u, j, e: u4(u))}
lens = {}; ncand = 0
for s, (kt, kp, w, f) in spec.items():
    d = load(s, "test"); cs = d["candidates"]; lens[s + "_test"] = len(cs); ncand += len(cs)
    assert d["seed"] == [20270104, kt], (s, d["seed"])
    for i, (c, u) in enumerate(zip(cs, rows(kt, len(cs), w))):
        want = f(u, i, False)
        assert c["index"] == i and c["id"].endswith("-T%04d" % i)
        for key, v in want.items():
            if not close(float(c[key]), float(v)): bad[s + " test " + key] += 1
    if kp is not None:
        d = load(s, "pilot"); cs = d["candidates"]; lens[s + "_pilot"] = len(cs); ncand += len(cs)
        assert d["seed"] == [20270104, kp]
        rr = rows(kp, len(cs), w)
        for pos, c in enumerate(cs):
            j, edge = pos // 2, pos % 2 == 1
            u = np.array(rr[pos], float)
            assert c["pilot_kind"] == ("edge" if edge else "plain") and c["index"] == j, (s, pos, c["id"])
            if edge:
                k = (j // 2) % 3; u[k] = 0.05 if j % 2 == 0 else 0.95
            want = f(u, j, edge)
            for key, v in want.items():
                if not close(float(c[key]), float(v)): bad[s + " pilot " + key] += 1
out["list_lengths"] = lens; out["candidates_formed_again"] = ncand
out["draws_not_reproduced"] = dict(bad)
print("lengths", lens, "candidates", ncand)
print("draws not reproduced by numpy.random.default_rng([20270104, k]) with the stated regions (relative 1e-13):", dict(bad))
if bad: fail.append("draws")

# ---- 2. exclusions by the 259 scout orbits, shared masses
with open(ROOT / "results/130_round4_design/families/all_orbits_with_stability_computed.csv", newline="") as fh:
    sc = list(csv.DictReader(fh))
print("scout orbits:", len(sc)); out["scout_orbits"] = len(sc)
scm = np.array([[float(r["m1"]), float(r["m2"]), float(r["m3"])] for r in sc])
scm_n = np.sort(scm / scm.sum(axis=1, keepdims=True), axis=1)   # normalised and sorted: also catches a rescaled or reordered triple
def rel(a, B): return float(np.min(np.max(np.abs(B - a) / np.maximum(np.abs(B), np.abs(a)), axis=1)))
masses = {}
for name in lens:
    s, kind = name.split("_"); d = load(s, kind)
    recm = {r["id"]: r["masses"] for r in d["records"] + d["not_closed"]}
    ms = []
    for c in d["candidates"]:
        if s in ("N1",): m = [c["mu_out"], c["mu_in"], 1.0]
        elif s in ("N2", "N3"): m = [c["m_out"], c["m_in"], 1.0]
        elif c["id"] in recm: m = recm[c["id"]]
        else: raise SystemExit("no masses for " + c["id"])
        if c["id"] in recm: assert all(close(a, b, 1e-14) for a, b in zip(m, recm[c["id"]])), c["id"]
        ms.append(m)
    masses[name] = np.array(ms, float)
res = {}
for name, M in masses.items():
    raw = min(rel(m, scm) for m in M)
    Mn = np.sort(M / M.sum(axis=1, keepdims=True), axis=1)
    nrm = min(rel(m, scm_n) for m in Mn)
    res[name] = (raw, nrm)
    print("%-9s nearest scout orbit: masses as given %.4g; normalised and sorted %.4g" % (name, raw, nrm))
out["nearest_scout"] = res
if not all(min(v) > 1e-9 for v in res.values()): fail.append("scout masses")
pairs = {}
for a, b in itertools.combinations(sorted(masses), 2):
    A = np.sort(masses[a] / masses[a].sum(axis=1, keepdims=True), axis=1); B = np.sort(masses[b] / masses[b].sum(axis=1, keepdims=True), axis=1)
    pairs[a + "|" + b] = min(rel(m, B) for m in A)
print("smallest relative distance of normalised mass triples between two lists: %.4g (%s)" % (min(pairs.values()), min(pairs, key=pairs.get)))
out["nearest_pair_of_lists"] = [min(pairs, key=pairs.get), min(pairs.values())]
if not min(pairs.values()) > 1e-9: fail.append("lists share a mass triple")
inside = {}
for name, M in masses.items():
    Ms = np.sort(M, axis=1); dmin = 1.0
    for i in range(len(Ms)):
        if i + 1 < len(Ms): dmin = min(dmin, rel(Ms[i], Ms[i + 1:]))
    inside[name] = dmin
    print("%-9s smallest distance of two mass triples inside the list: %.3g" % (name, dmin))
out["nearest_inside_a_list"] = inside
light = {n: np.sort(masses[n][:, :2].ravel()) for n in masses if n[:2] in ("N1", "N2", "N3")}
lm = {}
for a, b in itertools.combinations(sorted(light), 2):
    x, y = light[a], light[b]
    j = np.clip(np.searchsorted(y, x), 1, len(y) - 1)
    dd = np.minimum(np.abs(y[j] - x), np.abs(y[j - 1] - x)) / x
    lm[a + "|" + b] = float(dd.min())
    if not dd.min() > 1e-9: fail.append("light mass shared " + a + " " + b)
print("single light masses, smallest relative difference between two lists of N1, N2, N3: %.3g (%s)" % (min(lm.values()), min(lm, key=lm.get)))
out["nearest_single_light_mass"] = [min(lm, key=lm.get), min(lm.values())]
ids = [c["id"] for n in lens for c in load(*n.split("_"))["candidates"]]
if len(ids) != len(set(ids)): fail.append("ids")
print("ids:", len(ids), "all different:", len(ids) == len(set(ids)))

# ---- 2b. the stand-in draws of experiment 132 (entry 26, decision 11), formed here with other code than check_exclusions.py
sd = json.loads((ROOT / "results/132_round4_rule/standin_parameters.json").read_text())["every_draw_examined"]
kc = load("K", "test")["candidates"]
box = lambda b, q, e: np.array([(b - 0.08) / (1.25 - 0.08), (math.log10(q) + 1.5) / 1.5, (e - 0.10) / 0.50])
best_rel, best_box, in_region = 1e9, 1e9, 0
for d in sd:
    if 0.08 <= d["beta"] <= 1.25 and -1.5 <= math.log10(d["q"]) <= 0 and 0.10 <= d["e"] <= 0.60: in_region += 1
    for c in kc:
        r = max(abs(d[k] - c[k]) / max(abs(d[k]), abs(c[k])) for k in ("beta", "q", "e"))
        best_rel = min(best_rel, r)
        best_box = min(best_box, float(np.linalg.norm(box(d["beta"], d["q"], d["e"]) - box(c["beta"], c["q"], c["e"]))))
sm = np.sort(np.array([[d["m2"], d["m3"], 1.0 - d["m2"] - d["m3"]] for d in sd]), axis=1)
st = {}
for name, M in masses.items():
    Mn = np.sort(M / M.sum(axis=1, keepdims=True), axis=1)
    st[name] = min(rel(m, sm) for m in Mn)
out["standin_draws"] = dict(n=len(sd), inside_region_of_K=in_region, nearest_to_K_relative=best_rel, nearest_to_K_unit_box=best_box, nearest_by_mass_shares=st)
print("stand-in draws: %d; inside the region of K: %d; nearest to a K candidate: relative %.4g, in the unit box %.4g" % (len(sd), in_region, best_rel, best_box))
print("stand-in draws against every list by mass shares, nearest relative distance:", {k: float("%.3g" % v) for k, v in st.items()})
if not (best_rel > 1e-9 and min(st.values()) > 1e-9): fail.append("stand-in draw equals a candidate")

# ---- 3. counts and the walks of the lock from the label files
quota = {"N1": (64, 8, 320), "N2": (64, 8, 400), "N3": (64, 16, 100), "K": (32, 8, 40), "U4": (32, 8, 160)}
cnt = {}
def flags(s, l):
    used = l.get("closure_state") in USED
    sc_ = l.get("scope") or {}
    ins = used and bool(sc_.get("in_scope")); h = bool((l.get("hierarchy") or {}).get("hierarchical"))
    uns = used and l.get("verdict") == "unstable"
    return used, ins, h, uns
for s, (qd, qu, lim) in quota.items():
    L = labels(s, "test"); cands = load(s, "test")["candidates"]
    assert [l["id"] for l in L] == [c["id"] for c in cands], s
    g = collections.Counter(l["group"] for l in L); cst = collections.Counter(l.get("closure_state") for l in L)
    dec = uns = hier = 0; taken = {"deciding": [], "unstable": [], "hier": []}
    pos_dec = pos_uns = stop = None; n_uns_all = n_dec_all = n_hier_all = 0; lin_stable = 0
    for i, l in enumerate(L, 1):
        used, ins, h, un_ = flags(s, l)
        if used and l.get("verdict") == "stable": lin_stable += 1
        deciding = ins and not (s == "N2" and h)
        n_dec_all += deciding; n_uns_all += un_; n_hier_all += (ins and s == "N2" and h)
        if stop is None:
            if deciding and len(taken["deciding"]) < qd:
                taken["deciding"].append(l["id"])
                if len(taken["deciding"]) == qd: pos_dec = i
            if ins and s == "N2" and h and len(taken["hier"]) < 16: taken["hier"].append(l["id"])
            if un_ and len(taken["unstable"]) < qu:
                taken["unstable"].append(l["id"])
                if len(taken["unstable"]) == qu: pos_uns = i
            dec_full = len(taken["deciding"]) == qd
            uns_done = len(taken["unstable"]) == qu or i >= lim
            if dec_full and uns_done: stop = i
        else:
            if deciding and pos_dec is None: pass
    # positions at which each quota alone is full, over the whole list
    d2 = u2 = 0; p_dec = p_uns = None
    for i, l in enumerate(L, 1):
        used, ins, h, un_ = flags(s, l)
        if ins and not (s == "N2" and h):
            d2 += 1
            if d2 == qd and p_dec is None: p_dec = i
        if un_:
            u2 += 1
            if u2 == qu and p_uns is None: p_uns = i
    mus = {l["id"]: l.get("lam_max") for l in L}
    tk_mu = sorted(float(mus[i]) for i in taken["unstable"])
    cbp = [i for i in taken["deciding"] + taken["unstable"] if next(l for l in L if l["id"] == i).get("closure_state") == "closed_by_preparation"]
    cnt[s] = dict(groups=dict(g), closure_states=dict(cst), used=cst["closed_as_generated"] + cst["closed_by_preparation"], linearly_stable=lin_stable,
                  deciding=n_dec_all, deciding_ratio=round(n_dec_all / qd, 3), unstable=n_uns_all, in_scope_hierarchical=n_hier_all,
                  deciding_quota_full_at=p_dec, unstable_quota_full_at=p_uns, walk_stops_at=stop,
                  taken=dict(deciding=len(taken["deciding"]), unstable=len(taken["unstable"]), hierarchical_in_scope=len(taken["hier"])),
                  taken_closed_by_preparation=cbp, multiplier_of_taken_unstable_smallest_to_largest=[tk_mu[0], tk_mu[-1]] if tk_mu else None,
                  multipliers_below_1p03_among_taken_unstable=[m for m in tk_mu if m < 1.03],
                  multipliers_of_taken_unstable_sorted=tk_mu,   # added by the agent `lock-final` for the W figures of the mix (entry 27, decision 9)
                  horizon_list=taken["deciding"][:8 if s == "N1" else 24] if s in ("N1", "N2", "N3") else None)
    print(s, json.dumps({k: v for k, v in cnt[s].items() if k != "horizon_list"}))
out["counts"] = cnt
# N2 hierarchy figures
L = labels("N2", "test")
U = [l for l in L if l.get("closure_state") in USED]
H = [l for l in U if (l.get("hierarchy") or {}).get("hierarchical")]
out["N2_hierarchy"] = dict(used=len(U), hierarchical=len(H), hierarchical_in_scope=sum(1 for l in H if (l.get("scope") or {}).get("in_scope")),
    hierarchical_unstable=sum(1 for l in H if l.get("verdict") == "unstable"), unstable=sum(1 for l in U if l.get("verdict") == "unstable"),
    not_hierarchical=len(U) - len(H), not_hierarchical_unstable=sum(1 for l in U if l.get("verdict") == "unstable" and not (l.get("hierarchy") or {}).get("hierarchical")),
    h_of_unstable=[min(l["hierarchy"]["h_min_outer_over_inner"] for l in H if l.get("verdict") == "unstable"), max(l["hierarchy"]["h_min_outer_over_inner"] for l in H if l.get("verdict") == "unstable")],
    in_scope_hier_swinging=sum(1 for l in H if (l.get("scope") or {}).get("in_scope") and l["hierarchy"]["light_pair_swings_only"]),
    in_scope_within_0p05_of_threshold=[(l["id"], l["hierarchy"]["h_min_outer_over_inner"]) for l in U if (l.get("scope") or {}).get("in_scope") and l["hierarchy"]["near_threshold"]],
    h_of_deciding=[min(l["hierarchy"]["h_min_outer_over_inner"] for l in U if (l.get("scope") or {}).get("in_scope") and not l["hierarchy"]["hierarchical"]),
                   max(l["hierarchy"]["h_min_outer_over_inner"] for l in U if (l.get("scope") or {}).get("in_scope") and not l["hierarchy"]["hierarchical"])])
print("N2 hierarchy", json.dumps(out["N2_hierarchy"]))
# no label row of a record that is not used carries a stability quantity or a scope flag
STAB = ("verdict", "margin", "omega", "sigma", "lam_max", "mu", "scope", "K", "m", "twist_status", "label_angles", "hierarchy", "tau_err_rel")
leak = []
for name in lens:
    s, kind = name.split("_")
    for l in labels(s, kind):
        if l.get("closure_state") not in USED and any(l.get(k) is not None for k in STAB): leak.append(l["id"])
out["rows_of_unused_records_with_a_stability_quantity"] = leak
print("label rows of records that are not used and carry a stability quantity:", len(leak))
if leak: fail.append("label of an unused record")
# pilot selection
psf = json.loads((R / "pilot_selection.json").read_text())["sets"]
for s in ("N1", "N2", "N3"):
    L = labels(s, "pilot"); take = {"plain": [], "edge": [], "unstable": []}; walked = None; hier = []; order = []
    for i, l in enumerate(L, 1):
        used, ins, h, un_ = flags(s, l)
        k = l["pilot_kind"]
        if ins and not (s == "N2" and h) and len(take[k]) < 8: take[k].append(l["id"]); order.append(l["id"])
        elif ins and s == "N2" and h and len(hier) < 4: hier.append(l["id"])
        if un_ and len(take["unstable"]) < 2: take["unstable"].append(l["id"])
        if all(len(take[k]) == n for k, n in (("plain", 8), ("edge", 8), ("unstable", 2))): walked = i; break
    want = dict(psf[s]["taken"]); want_h = want.pop("hierarchical_in_scope", [])
    same = take == want and hier == want_h and walked == psf[s]["candidates_walked"] and order == psf[s]["deciding_orbits_taken_in_walk_order"]
    gate = order[:2]
    gate_same = (s != "N1") or gate == [g["id"] for g in psf[s]["gate_orbits"]]
    cs = collections.Counter(l.get("closure_state") for l in L)
    grp = dict(used=cs["closed_as_generated"] + cs["closed_by_preparation"], in_scope=sum(flags(s, l)[1] for l in L), unstable=sum(flags(s, l)[3] for l in L),
               in_scope_not_hierarchical=sum(flags(s, l)[1] and not flags(s, l)[2] for l in L))
    print(s, "pilot: walked", walked, "| equal to pilot_selection.json:", same, "| first two in-scope in walk order:", gate, "| equal to gate_orbits:", gate_same, "| hierarchical in scope met:", hier, "|", grp)
    out["pilot_" + s] = dict(walked=walked, same=same, gate=gate, gate_same=gate_same, hier=hier, taken=take, order=order, counts=grp,
                             closed_by_preparation=[i for i in order + take["unstable"] if next(l for l in L if l["id"] == i).get("closure_state") == "closed_by_preparation"])
    if not (same and gate_same): fail.append("pilot selection " + s)
out["failed"] = fail
(HERE / "indep_check.json").write_text(json.dumps(out, indent=1, default=str) + "\n")
print("FAILED:" if fail else "all checks of this script hold", fail if fail else "")
sys.exit(1 if fail else 0)

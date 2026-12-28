"""Round 4, rule library: stand-in orbits with light masses (judge "owner", change 8).

DEVELOPMENT ORBITS OF A SEEN FAMILY. These are elliptic Lagrange solutions, a family measured in
round 3. They are not test orbits of round 4, no neighbour of them is integrated here, and
nothing here is a test result. Their purpose: to put the prediction library through orbits with
the mass ratios of the round-4 test families (one heavy body and two light ones) before the
freeze, and to see whether it runs, how long it takes and what tolerance holds.

Two classes, 12 orbits each (heavy mass 1 - m2 - m3, total mass 1):
    class "light"   m2, m3 log-uniform in [3e-5, 3e-4]   (the masses of the horseshoe list N1)
    class "medium"  m2, m3 log-uniform in [0.005, 0.05]  (the masses of the quasi-satellite list N2)
    both: eccentricity e uniform in [0.05, 0.50]; m2 >= m3.
Draws: numpy.random.default_rng([20261227, 132, c]) with c = 0 (light) or 1 (medium); draw i gives
(log10 m2', log10 m3', e) from three uniform numbers; m2 = max, m3 = min. The draws are walked in
order and the earliest 12 of a class are kept that the frozen preparation labels linearly stable
with twist status "ok"; at most 160 draws per class are examined.

Generator: the frozen module experiments/111_lagrange_rehearsal/lagrange_family.py, function
`record(beta, q, e)`, imported unchanged. Its parameter box REGION is used by its seeded lists
only; `record` accepts any 0 < beta < 6.75, so no copy with an extended region was needed. The
light class lies outside that box (beta 0.002 to 0.016, box from 0.08), the medium class partly
inside it. The parameters of every stand-in are written to standin_parameters.json so that a test
list of round 4 (control K) can exclude them.

Preparation: the frozen workers of experiment 080 through experiments/111_lagrange_rehearsal/
l_lib.py (labeller A at rung 0, closure, twist with the frozen thresholds, the scales ell and u),
imported read-only. K and m: the three calculations of the round-3 pipeline
(experiments/110_round3_test/r3_predict.py, function `primitive`), imported read-only.

For each stand-in the library is run
    twice with the registered cloud (determinism: every number must come out equal),
    with the directions written in three bases (r4_bases.py),
    with the integrator tolerance 1e-15, with the starting state changed by a relative 1e-13,
    with a third seed (the own-directions spread; seed 2 is part of every call),
    with 256 directions per phase,
    with 1,024 and 4,096 phases at the same number of rays (how the number of phases matters),
    and with 64 and 32 phases (4,096 directions each): a Lagrange record is one revolution, a
    horseshoe record of round 4 is 33 to 66 revolutions on the same 2,048 phases, that is 31 to 62
    phases per revolution; this variant gives a Lagrange orbit as few phases per revolution.

The code words `stable` and `unstable` below are the labeller's codes for "linearly stable" and
"linearly unstable".

Run:  ../../.env/bin/python -B r4_standins.py --workers 4
Writes results/132_round4_rule/standin_prep.jsonl, standin_parameters.json, standin_per_orbit.csv,
standin_summary.json, standin_tables.md.
"""
from __future__ import annotations

import argparse
import json
import math
import multiprocessing as mp
import os
import pathlib
import sys
import time

os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
sys.dont_write_bytecode = True
if os.environ.get("RFI_UNSEAL_LOCKBOX"):
    raise SystemExit("REFUSED: RFI_UNSEAL_LOCKBOX is set.")

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "results" / "132_round4_rule"
for _p in (ROOT / "src", ROOT / "experiments" / "111_lagrange_rehearsal", ROOT / "experiments" / "110_round3_test", HERE):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import numpy as np  # noqa: E402

import r4_rule as R  # noqa: E402
import r4_bases as B  # noqa: E402

CLASSES = {"light": (3e-5, 3e-4, 0), "medium": (0.005, 0.05, 1)}
E_RANGE = (0.05, 0.50)
N_KEEP, N_DRAWS = 12, 160
HORIZON = 2000
RADII = ("P_R", "P_V", "rho_geo", "rho_res", "E_perp")


def draws(cls):
    lo, hi, c = CLASSES[cls]
    u = np.random.default_rng([20261227, 132, c]).random((N_DRAWS, 3))
    lm = math.log10(lo) + u[:, :2] * (math.log10(hi) - math.log10(lo))
    m = 10.0 ** lm
    e = E_RANGE[0] + u[:, 2] * (E_RANGE[1] - E_RANGE[0])
    return [(float(max(a, b)), float(min(a, b)), float(ee)) for (a, b), ee in zip(m, e)]


def prepare(item):
    """Frozen label and preparation of one draw; K and m by the three calculations; scope flags."""
    import l_lib as L
    import lagrange_family as lf
    import r3_predict as P3
    cls, i, m2, m3, e = item
    masses = (1.0 - m2 - m3, m2, m3)
    beta, q = lf.beta_of(masses), m3 / m2
    rid = "r4standin-%s-%02d" % (cls, i)
    t0 = time.process_time()
    row = {"class": cls, "draw": i, "id": rid, "m2": m2, "m3": m3, "e": e, "beta": beta, "q": q}
    try:
        cfg, _sha = L.frozen_config()
        p = L.prepare(lf.record(beta, q, e, rid=rid), cfg)
        lab = p.get("label_record") or {}
        tw = p.get("twist") or {}
        row.update({"prep_status": p.get("status"), "verdict": lab.get("verdict"), "margin": lab.get("margin"),
                    "twist_status": tw.get("status"), "closure": (p.get("orb") or {}).get("closure")})
        if p.get("status") == "ok" and lab.get("verdict") == "stable" and tw.get("status") == "ok":
            omega = [float(x) for x in tw["omega"]]
            pr = P3.primitive(p["orb"], omega)
            K, m = (pr["K"], (pr["m_1"], pr["m_2"])) if pr["km_agree"] else (None, None)
            sc = P3.scope_flags(True, True, omega, K, m, HORIZON)
            row.update({"omega_1": omega[0], "omega_2": omega[1], "sigma_1": int(tw["sigma"][0]), "sigma_2": int(tw["sigma"][1]),
                        "K": K, "m_1": None if m is None else m[0], "m_2": None if m is None else m[1], "km_agree": pr["km_agree"],
                        "in_scope": sc["in_scope"], "scope_off_line": sc["scope_off_line"], "scope_angle_margin": sc["scope_angle_margin"],
                        "scope_turns": sc["scope_turns"], "angle_distance_min": sc["angle_distance_min"], "turns_min": sc["turns_min"]})
            row["prep"] = {"id": rid, "orb": p["orb"], "twist": {k: tw[k] for k in ("status", "omega", "sigma", "tau", "action_unit")},
                           "K": K, "m": None if m is None else list(m), "class": cls, "draw": i, "m2": m2, "m3": m3, "e": e,
                           "beta": beta, "q": q, "in_scope": sc["in_scope"]}
    except Exception as exc:  # noqa: BLE001
        row.update({"prep_status": "error", "error": repr(exc)[:300]})
    row["cpu_prepare"] = time.process_time() - t0
    return row


def _rel(a, b):
    if a is None or b is None or not (math.isfinite(a) and math.isfinite(b)) or b == 0:
        return math.nan
    return abs(a / b - 1.0)


def measure(prep):
    """Every run of the library on one stand-in. Returns one flat row; no radius is hidden: these
    are development orbits of a seen family."""
    orb, tw, K, m = prep["orb"], prep["twist"], prep["K"], prep["m"]
    row = {k: prep[k] for k in ("id", "class", "draw", "m2", "m3", "e", "beta", "q", "in_scope")}
    row.update({"period": orb["period"], "omega_1": tw["omega"][0], "omega_2": tw["omega"][1], "K": K})
    try:
        t0 = time.process_time()
        o = R.predict(orb, tw, K, m)
        row["cpu_both_forms_both_clouds"] = time.process_time() - t0
        for k in R.KEYS:
            if k not in ("library",):
                row[k] = o[k]
        again = R.predict(orb, tw, K, m)
        row["deterministic"] = int(all((o[k] == again[k]) or (isinstance(o[k], float) and math.isnan(o[k]) and math.isnan(again[k]))
                                       for k in R.KEYS if not k.startswith("cpu")))
        for name in B.BASES:
            ob = B.predict_in_basis(orb, tw, K, m, name)
            for k in RADII:
                row["rel_%s_%s" % (k, name)] = _rel(ob[k], o[k])
            row["flags_equal_" + name] = int(all(ob[k] == o[k] for k in ("cap_binds_R", "cap_binds_V", "definite_carrier_R", "carrier_R", "carrier_V")))
        row["rel_basis_max"] = float(np.nanmax([row["rel_%s_%s" % (k, n)] for k in RADII for n in B.BASES]))
        ot = R.predict(orb, tw, K, m, second_seed=None, tol=1e-15)
        rng = np.random.default_rng([20261227, 133, int(prep["draw"]), CLASSES[prep["class"]][2]])
        x0 = np.asarray(orb["state0"], dtype=float)
        orb_p = dict(orb, state0=(x0 * (1.0 + 1e-13 * rng.uniform(-1.0, 1.0, 12))).tolist())
        op = R.predict(orb_p, tw, K, m, second_seed=None)
        o3 = R.predict(orb, tw, K, m, seed=3, second_seed=None)
        o256 = R.predict(orb, tw, K, m, n_dir=256, second_seed=None)
        for k in RADII:
            row["rel_%s_tol15" % k] = _rel(ot[k], o[k])
            row["rel_%s_pert" % k] = _rel(op[k], o[k])
            row["rel_%s_seed3" % k] = _rel(o3[k], o[k])
            row["rel_%s_n256" % k] = _rel(o256[k], o[k])
        for k in ("P_R", "P_V", "rho_geo", "rho_res", "E_perp"):
            row["rel_%s_seed2" % k] = _rel(o[k + "_cloud2"], o[k])
        # other numbers of phases at the same number of rays (2,097,152)
        g_reg = R.G
        try:
            for g_alt in (1024, 4096, 64, 32):
                R.G = g_alt
                og = R.predict(orb, tw, K, m, n_dir=(g_reg * R.N_DIR) // g_alt if g_alt >= 1024 else 4096, second_seed=None)
                for k in RADII:
                    row["rel_%s_phases%d" % (k, g_alt)] = _rel(og[k], o[k])
        finally:
            R.G = g_reg
        row["run_status"] = "ok"
    except Exception as exc:  # noqa: BLE001
        row["run_status"] = "error"
        row["error"] = repr(exc)[:300]
    return row


def _stat(rows, key):
    v = np.array([r.get(key, math.nan) for r in rows], dtype=float)
    v = v[np.isfinite(v)]
    return (float(np.median(v)), float(v.max()), int(len(v))) if len(v) else (math.nan, math.nan, 0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    assert 1 <= a.workers <= 4
    OUT.mkdir(parents=True, exist_ok=True)
    t_wall = time.time()
    items = [(cls, i, m2, m3, e) for cls in CLASSES for i, (m2, m3, e) in enumerate(draws(cls))]
    with mp.Pool(a.workers) as pool:
        prows = pool.map(prepare, items, chunksize=2)
    kept, counts = [], {}
    for cls in CLASSES:
        rows = [r for r in prows if r["class"] == cls]
        ok = [r for r in rows if "prep" in r]
        last = ok[N_KEEP - 1]["draw"] if len(ok) >= N_KEEP else rows[-1]["draw"]
        walked = [r for r in rows if r["draw"] <= last]
        counts[cls] = {"draws_walked": len(walked), "kept": min(len(ok), N_KEEP),
                       "linearly_stable": sum(r.get("verdict") == "stable" for r in walked),
                       "linearly_unstable": sum(r.get("verdict") == "unstable" for r in walked),
                       "undecided": sum(r.get("verdict") == "undecided" for r in walked),
                       "preparation_error": sum(r.get("prep_status") != "ok" for r in walked),
                       "linearly_stable_twist_not_ok": sum(r.get("verdict") == "stable" and r.get("twist_status") != "ok" for r in walked),
                       "twist_statuses_of_linearly_stable": sorted({str(r.get("twist_status")) for r in walked if r.get("verdict") == "stable"}),
                       "kept_in_scope": sum(r["in_scope"] for r in ok[:N_KEEP]),
                       "kept_km_agree": sum(r["km_agree"] for r in ok[:N_KEEP])}
        kept += [r["prep"] for r in ok[:N_KEEP]]
    with (OUT / "standin_prep.jsonl").open("w") as fh:
        for p in kept:
            fh.write(json.dumps(p) + "\n")
    (OUT / "standin_parameters.json").write_text(json.dumps({
        "what": "parameters of the stand-in elliptic Lagrange orbits of experiment 132 (development orbits of a seen family; "
                "to be excluded from every test list of round 4)",
        "generator": "experiments/111_lagrange_rehearsal/lagrange_family.py, record(beta, q, e)",
        "every_draw_examined": [{k: r.get(k) for k in ("class", "draw", "id", "m2", "m3", "e", "beta", "q", "verdict", "twist_status")}
                                for r in prows if r["draw"] <= max(p["draw"] for p in kept if p["class"] == r["class"])],
        "kept": [{k: p[k] for k in ("class", "draw", "id", "m2", "m3", "e", "beta", "q", "in_scope")} for p in kept]}, indent=1) + "\n")
    with mp.Pool(a.workers) as pool:
        rows = pool.map(measure, kept, chunksize=1)
    import pandas as pd
    pd.DataFrame(rows).to_csv(OUT / "standin_per_orbit.csv", index=False)
    summ = {"counts": counts, "wall_seconds": time.time() - t_wall, "workers": a.workers, "library": R.VERSION, "classes": {}}
    md = ["# Stand-in orbits with light masses: tables\n",
          "Built by `experiments/132_round4_rule/r4_standins.py`. Development orbits of a seen family (elliptic Lagrange); not test orbits; "
          "no neighbour was integrated. Differences are relative, |a / b - 1|, against the registered cloud (1,024 directions per phase, seed 1).\n",
          "## 1. The draws\n",
          "| Class | light masses | draws walked | linearly stable | linearly unstable | undecided | linearly stable, twist status not ok | kept | of them in scope | K and m agreed |\n|---|---|---|---|---|---|---|---|---|---|"]
    for cls, (lo, hi, _c) in CLASSES.items():
        c = counts[cls]
        md.append(f"| {cls} | {lo:g} to {hi:g} | {c['draws_walked']} | {c['linearly_stable']} | {c['linearly_unstable']} | {c['undecided']} | "
                  f"{c['linearly_stable_twist_not_ok']} | {c['kept']} | {c['kept_in_scope']} | {c['kept_km_agree']} |")
    md.append("\n## 2. Did the library run, and what came out\n")
    md.append("| Class | orbits | ran without error | status \"radius\" | abstentions (reason) | cap is the smaller radius: form R, form V | sign-definite carrier | ill-conditioned: R, V | "
              "Krein signs of the return map equal the stored ones | smallest rank ratio | largest eigenvalue miss |\n|---|---|---|---|---|---|---|---|---|---|---|")
    for cls in CLASSES:
        rr = [r for r in rows if r["class"] == cls]
        ok = [r for r in rr if r.get("run_status") == "ok"]
        reasons = sorted({r["abstain_reason"] for r in ok if r.get("status") == "abstain"})
        md.append(f"| {cls} | {len(rr)} | {len(ok)} | {sum(r.get('status') == 'radius' for r in ok)} | {sum(r.get('status') == 'abstain' for r in ok)} ({'; '.join(reasons) or 'none'}) | "
                  f"{sum(r.get('cap_binds_R') == 1 for r in ok)}, {sum(r.get('cap_binds_V') == 1 for r in ok)} | {sum(r.get('definite_carrier_R') == 1 for r in ok)} | "
                  f"{sum(r.get('ill_conditioned_R') == 1 for r in ok)}, {sum(r.get('ill_conditioned_V') == 1 for r in ok)} | {sum(r.get('sigma_equals_stored') == 1 for r in ok)} of {len(ok)} | "
                  f"{min((r['rank_ratio_min'] for r in ok), default=math.nan):.3g} | {max((r['eig_miss'] for r in ok), default=math.nan):.2g} |")
        summ["classes"][cls] = {"orbits": len(rr), "ran": len(ok), "radius": sum(r.get("status") == "radius" for r in ok),
                                "abstain_reasons": reasons, "deterministic": sum(r.get("deterministic") == 1 for r in ok)}
    md.append("\n## 3. Tolerances (largest relative difference over the orbits of the class; median in brackets)\n")
    variants = [("three bases against the projector (largest of the three, all five radii)", ["rel_basis_max"]),
                ("integrator tolerance 1e-15 in place of 1e-18", ["rel_%s_tol15" % k for k in RADII]),
                ("starting state changed by a relative 1e-13", ["rel_%s_pert" % k for k in RADII]),
                ("second cloud (seed 2) against seed 1", ["rel_%s_seed2" % k for k in RADII]),
                ("third seed against seed 1", ["rel_%s_seed3" % k for k in RADII]),
                ("256 directions per phase against 1,024", ["rel_%s_n256" % k for k in RADII]),
                ("1,024 phases x 2,048 directions against 2,048 x 1,024", ["rel_%s_phases1024" % k for k in RADII]),
                ("4,096 phases x 512 directions against 2,048 x 1,024", ["rel_%s_phases4096" % k for k in RADII]),
                ("64 phases x 4,096 directions against 2,048 x 1,024", ["rel_%s_phases64" % k for k in RADII]),
                ("32 phases x 4,096 directions against 2,048 x 1,024", ["rel_%s_phases32" % k for k in RADII])]
    md.append("| What is changed | " + " | ".join(f"{cls}: P_R | {cls}: P_V | {cls}: E_perp" for cls in CLASSES) + " |\n|---|" + "---|" * (3 * len(CLASSES)))
    for name, keys in variants:
        cells = []
        for cls in CLASSES:
            rr = [r for r in rows if r["class"] == cls and r.get("run_status") == "ok"]
            if keys == ["rel_basis_max"]:
                med, mx, _n = _stat(rr, "rel_basis_max")
                cells += [f"{mx:.1e} ({med:.1e})", "same column", "same column"]
                summ["classes"][cls][name] = {"max": mx, "median": med}
            else:
                d = {}
                for k in ("P_R", "P_V", "E_perp"):
                    key = [x for x in keys if x.startswith("rel_%s_" % k)][0]
                    med, mx, _n = _stat(rr, key)
                    cells.append(f"{mx:.1e} ({med:.1e})")
                    d[k] = {"max": mx, "median": med}
                summ["classes"][cls][name] = d
        md.append(f"| {name} | " + " | ".join(cells) + " |")
    md.append("\n## 4. CPU time per orbit (both forms, both clouds, one process)\n")
    md.append("| Class | median CPU seconds | largest | one period (median) | projector, kappa, shape points (median) | one cloud with both forms (median) |\n|---|---|---|---|---|---|")
    for cls in CLASSES:
        rr = [r for r in rows if r["class"] == cls and r.get("run_status") == "ok"]
        t = _stat(rr, "cpu_total")
        md.append(f"| {cls} | {t[0]:.2f} | {t[1]:.2f} | {_stat(rr, 'cpu_phase_data')[0]:.2f} | {_stat(rr, 'cpu_projector_and_hull')[0]:.2f} | {_stat(rr, 'cpu_cloud')[0]:.2f} |")
        summ["classes"][cls]["cpu_total_median"], summ["classes"][cls]["cpu_total_max"] = t[0], t[1]
    md.append("\n## 5. Every stand-in\n")
    md.append("| Orbit | m2 | m3 | e | beta | omega_1 | omega_2 | in scope | status | P_R | P_V | rho_geo | rho_res | 1.41 / E_perp | rho_S2 | cap smaller: R, V | carrier of rho_geo (class) | conditioning factor: R, V |\n"
              "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for r in rows:
        if r.get("run_status") != "ok":
            md.append(f"| {r['id']} | {r['m2']:.3g} | {r['m3']:.3g} | {r['e']:.3f} | {r['beta']:.4g} | | | | error: {r.get('error')} | | | | | | | | | |")
            continue
        md.append(f"| {r['id']} | {r['m2']:.3g} | {r['m3']:.3g} | {r['e']:.3f} | {r['beta']:.4g} | {r['omega_1']:.5f} | {r['omega_2']:.5f} | {r['in_scope']} | {r['status']} | "
                  f"{r['P_R']:.4g} | {r['P_V']:.4g} | {r['rho_geo']:.4g} | {r['rho_res']:.4g} | {r['cap']:.4g} | {r['rho_S2']:.4g} | {r['cap_binds_R']}, {r['cap_binds_V']} | "
                  f"{r['carrier_R']} ({r['carrier_R_class']}) | {r['conditioning_factor_R']:.2f}, {r['conditioning_factor_V']:.2f} |")
    (OUT / "standin_tables.md").write_text("\n".join(md) + "\n")
    summ["deterministic_all"] = int(all(r.get("deterministic") == 1 for r in rows if r.get("run_status") == "ok"))
    summ["errors"] = [{"id": r["id"], "error": r.get("error")} for r in rows if r.get("run_status") != "ok"]
    (OUT / "standin_summary.json").write_text(json.dumps(summ, indent=1, default=str) + "\n")
    print("\n".join(md))
    print(json.dumps(counts, indent=1))


if __name__ == "__main__":
    main()

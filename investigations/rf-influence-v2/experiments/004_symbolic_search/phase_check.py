"""Campaign 2, phase 0, experiment 004: is the input N3c of the best formulas a property of the orbit?

DEVELOPMENT work; nothing here is a test result. No neighbour is integrated.

Campaign 1 (results/117_validity_cap/cap_study.md, logbook entry 17) found that h3_max, and with it
N3 = 1 / sqrt(h3_max x kappa_exact), is a quantity of the RECORD: it depends on the starting phase
of the stored state and on the numbering of the bodies. This script recomputes h3_max with campaign
1's own library (rfi.normal_form.analyse, imported read-only, python -B; nothing is written under
campaign 1's folder)
  - at the starting phases 0.25, 0.5 and 0.75 of the period after the stored state, and
  - at the stored phase with the bodies numbered in the two cyclic orders (2, 3, 1) and (3, 1, 2)
    (sets of G05, G08 and G09 only),
for every orbit of the search in G05_lagrange, G08_quasi_satellite and G09_resonant and for 24 orbits
drawn with a fixed seed from each of the other five groups.

  env -u RFI_UNSEAL_LOCKBOX PYTHONDONTWRITEBYTECODE=1 <V1>/.env/bin/python -B phase_check.py compute
  env -u RFI_UNSEAL_LOCKBOX PYTHONDONTWRITEBYTECODE=1 <V1>/.env/bin/python -B phase_check.py analyse

compute: writes results/004_symbolic_search/phase_check_h3.csv (two worker processes, about 15 minutes).
analyse: writes phase_check_spread.csv, phase_check_scores.csv, phase_check_summary.json.
"""
import json
import os
import sys
from multiprocessing import Pool

import numpy as np
import pandas as pd

import sslib as S

V1 = os.path.abspath(os.path.join(S.V2, "..", "rf-influence-v1"))
SHIFTS = (0.25, 0.5, 0.75)
PERMS = ((1, 2, 0), (2, 0, 1))
FULL = ("G05_lagrange", "G08_quasi_satellite", "G09_resonant")
N_SAMPLE = 24
SEED = 20261228


def one(job):
    sys.path.insert(0, os.path.join(V1, "src"))
    from rfi import normal_form as NF
    uid, o, with_perms, h3_stored = job
    rows = []
    st = np.array(o["state0"], float)
    m = np.array(o["masses"], float)

    def run(variant, state, masses, shift):
        try:
            a = NF.analyse(state.tolist(), masses.tolist(), o["period"], o.get("relative_rotation", 0.0) or 0.0,
                           start_shift=shift)
            rows.append({"uid": uid, "variant": variant, "status": a.get("status"), "h3_max": a.get("h3_max"),
                         "h2_max": a.get("h2_max"), "omega_1": (a.get("omega") or [None, None])[0],
                         "omega_2": (a.get("omega") or [None, None])[1], "h3_max_stored": h3_stored})
        except Exception as exc:  # noqa: BLE001
            rows.append({"uid": uid, "variant": variant, "status": "error: " + repr(exc)[:80], "h3_max_stored": h3_stored})

    run("phase_0.00", st, m, 0.0)
    for sh in SHIFTS:
        run("phase_%.2f" % sh, st, m, sh)
    if with_perms:
        q, v = st[:6].reshape(3, 2), st[6:].reshape(3, 2)
        for p in PERMS:
            pp = list(p)
            run("bodies_%d%d%d" % tuple(i + 1 for i in p), np.concatenate([q[pp].ravel(), v[pp].ravel()]), m[pp], 0.0)
    return rows


def compute():
    d, X, y, unit, units = S.load("family_group")
    rng = np.random.default_rng(SEED)
    pick = []
    for g, sub in d.groupby("family_group"):
        idx = sub.index.to_numpy()
        pick += list(idx) if g in FULL else list(np.sort(rng.choice(idx, N_SAMPLE, replace=False)))
    cache, jobs = {}, []
    for i in pick:
        r = d.loc[i]
        f = r.src_orbit.split(";")[0]
        if f not in cache:
            cache[f] = {}
            with open(os.path.join(V1, f)) as fh:
                for line in fh:
                    q = json.loads(line)
                    if q.get("orb"):
                        cache[f][q["id"]] = q["orb"]
        o = cache[f][r.orbit_id]
        jobs.append((r.uid, {k: o[k] for k in ("state0", "masses", "period", "relative_rotation")},
                     r.family_group in FULL, float(r.h3_max)))
    with Pool(2) as p:
        out = p.map(one, jobs, chunksize=2)
    t = pd.DataFrame([r for rows in out for r in rows])
    t.to_csv(os.path.join(S.OUT, "phase_check_h3.csv"), index=False, float_format="%.12g")
    print(len(jobs), "orbits;", len(t), "rows;", (t.status != "ok").sum(), "rows without status ok")


def analyse():
    d, X, y, unit, units = S.load("family_group")
    U = len(units)
    t = pd.read_csv(os.path.join(S.OUT, "phase_check_h3.csv"))
    out = {"rows": int(len(t)), "orbits": int(t.uid.nunique()),
           "status_counts": {k: int(v) for k, v in t.status.value_counts().items()}}
    z = t[t.variant == "phase_0.00"]
    out["h3_max_recomputed_at_the_stored_phase_against_stored_largest_relative_difference"] = float(
        np.nanmax(np.abs(z.h3_max / z.h3_max_stored - 1)))
    ok = t[(t.status == "ok") & t.h3_max.notna()]
    w = ok.pivot(index="uid", columns="variant", values="h3_max")
    w = w.join(d.set_index("uid")[["family_group", "set", "kappa_exact", "deciding_r4"]])
    ph = [c for c in w.columns if c.startswith("phase_")]
    bo = [c for c in w.columns if c.startswith("bodies_")]
    # factor on N3c = square root of the factor on h3_max
    w["N3c_factor_over_4_phases"] = np.sqrt(w[ph].max(1) / w[ph].min(1))
    w["N3c_factor_over_3_numberings"] = np.sqrt(w[["phase_0.00"] + bo].max(1) / w[["phase_0.00"] + bo].min(1))
    w.loc[w[ph].isna().any(axis=1), "N3c_factor_over_4_phases"] = np.nan
    w.loc[w[bo].isna().any(axis=1), "N3c_factor_over_3_numberings"] = np.nan
    sp = w.groupby("family_group").agg(
        orbits=("phase_0.00", "size"),
        orbits_with_all_4_phases=("N3c_factor_over_4_phases", "count"),
        phases_median_factor=("N3c_factor_over_4_phases", "median"),
        phases_largest_factor=("N3c_factor_over_4_phases", "max"),
        orbits_with_all_3_numberings=("N3c_factor_over_3_numberings", "count"),
        numberings_median_factor=("N3c_factor_over_3_numberings", "median"),
        numberings_largest_factor=("N3c_factor_over_3_numberings", "max")).reset_index()
    sp.to_csv(os.path.join(S.OUT, "phase_check_spread.csv"), index=False, float_format="%.4g")
    print(sp.to_string())

    # the best formulas, fitted on the other groups with the STORED N3c, read on the left-out group with
    # N3c of another record of the same orbits
    F = S.formula_table()
    F["text"] = [S.text(r) for _, r in F.iterrows()]
    top = pd.read_csv(os.path.join(S.OUT, "top_family_group.csv")).formula.unique().tolist()
    names = top + ["P = A * rho_res^a * N3c^b", "P = A * rho_res^(1/2) * N3c^(1/3)"]
    jn = S.FNAMES.index("N3c")
    uid = d.uid.to_numpy()
    recs = []
    for g in [units.index(u) for u in FULL]:
        mg = unit == g
        variants = {"stored record": None}
        for c in ph[1:] + bo:
            variants["%s" % c] = c
        variants["largest h3_max of the 4 phases"] = "max"
        variants["geometric mean of h3_max over the 4 phases"] = "gmean"
        for vname, c in variants.items():
            Xv = X.copy()
            if c is not None:
                if c == "max":
                    h3 = w[ph].max(1, skipna=False)
                elif c == "gmean":
                    h3 = np.exp(np.log(w[ph]).mean(1, skipna=False))
                else:
                    h3 = w[c]
                h3 = h3.reindex(uid[mg]).to_numpy()
                Xv[mg, jn] = np.log10(1.0 / np.sqrt(h3 * d.kappa_exact.to_numpy()[mg]))
            have = np.isfinite(Xv[:, jn])
            for name in names:
                row = F[F.text == name].iloc[0]
                # free numbers from the other groups with their stored records
                par, _ = S.fit_predict(row, X, y, unit, [u for u in range(U) if u != g])
                _, pred = S.fit_predict(row, np.where(have[:, None], Xv, X), y, unit, [u for u in range(U) if u != g])
                subsets = {units[g]: mg & have}
                for s in ("N2", "N3"):
                    mm = mg & have & (d.set.to_numpy() == s) & (d.deciding_r4.to_numpy() == 1)
                    if mm.any():
                        subsets[s + "_deciding"] = mm
                for sname, mm in subsets.items():
                    recs.append({"left_out": units[g], "read_on": sname, "record_of_the_left_out_orbits": vname,
                                 "formula": name, **S.xstats(y[mm] - pred[mm], pred[mm], y[mm])})
    R = pd.DataFrame(recs)
    R.to_csv(os.path.join(S.OUT, "phase_check_scores.csv"), index=False, float_format="%.6g")
    out["spread"] = sp.to_dict(orient="records")
    with open(os.path.join(S.OUT, "phase_check_summary.json"), "w") as fh:
        json.dump(out, fh, indent=1)
    b = R[(R.formula == names[0]) & R.read_on.isin(["N2_deciding", "N3_deciding", "G05_lagrange"])]
    print(b.drop(columns=["formula", "p16_x", "p84_x", "left_out"]).round(3).to_string())


if __name__ == "__main__":
    {"compute": compute, "analyse": analyse}[sys.argv[1]]()

"""Experiment 060, part 2: validation of rfi.normal_form.

Run from the investigation root (single process, about 3 minutes on a free machine):
    .env/bin/python experiments/060_twist_dev/validate.py

Writes results/060_twist_dev/validation.json and prints the same content as tables.

Sections
  V1  figure-eight and two rotating eights against published values
  V2  invariance of the twist under the starting point, the section and the body labelling
  V3  symplecticity of the order-3 map (with a negative control)
  V4  the order-3 polynomial against the numerically integrated return map (error ~ |s|^4)
  V5  synthetic maps with known twist
  V6  frequency analysis of the integrated return map against omega + tau I

Published numbers are those quoted in notes/03_kam_normal_form_and_regularity_tests.md (sections
4.3 and 8), whose author read Kapela and Simo, arXiv:1105.3235v1, and Simo's 2002 preprint in
full text. They were NOT re-read for this experiment: tag "read in notes/03 [FT there]".
The conversion from Kapela-Simo reduced coordinates to canonical heliocentric coordinates is
derived in the README of this folder. Seeds are fixed.
"""
import json
import math
import pathlib
import sys
import time

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from rfi import catalog, dynamics as dyn, normal_form as nf  # noqa: E402

OUT = ROOT / "results" / "060_twist_dev"
H_KS = -1.2929708570            # energy level used by Kapela and Simo (read in notes/03)
UNIT = [1.0, 1.0, 1.0]

# Published values, read in notes/03 (section 4.3 table and section 8 rows 1, 3-8).
# Intervals [lo, hi] are the printed enclosures of Kapela and Simo (rigorous in their paper).
KS = {
    0.0: {"y": (1.99098376991780525, 0.99549188495890265, -0.347901964963101950, 0.695803929926203950),
          "d11": (-37.610, -37.609), "d12_abs": (3.510, 3.511), "d12_sign": +1, "d22": (0.081, 0.082),
          "det": (-15.373, -15.372),
          "mu": [(0.9985999820920383, 0.9985999820920384, 0.0528968407920606, 0.0528968407920607),
                 (-0.2975966675187130, -0.2975966675187129, 0.9546916902758484, 0.9546916902758485)]},
    0.0048828125: {"y": (1.990931659347265, 1.0089120142492920, -0.3572035647908583, 0.6959444683858283),
                   "d11": (-36.395, -36.394), "d12_abs": (3.505, 3.506), "d12_sign": -1, "d22": (0.088, 0.089),
                   "det": (-15.497, -15.496),
                   "mu": [(0.9985121976, 0.9985121977, 0.054528834, 0.054528835),
                          (-0.298745392, -0.298745391, 0.954332851, 0.954332852)]},
    0.1484375: {"y": (1.9515112915449304, 1.3751748670457718, -0.7065769953712014, 0.8355362677548004),
                "d11": (-0.550, -0.549), "d12_abs": (3.280, 3.281), "d12_sign": +1, "d22": (1.557, 1.558),
                "det": (-11.618, -11.617),
                "mu": [(0.654018446, 0.654018447, 0.756478599, 0.756478600),
                       (-0.620922545, -0.620922544, 0.783871924, 0.783871925)]},
}
SIMO_NU = (0.00842272470813, 0.29809252900475)          # Simo 2002 preprint, read in notes/03
NOTE03_TAU = [[5.98569301, 0.55864691], [0.55864691, -0.01291422]]   # notes/03 route A [DERIVED there]
NOTE03_DET = -0.38938693


def ks_to_reduced(y, M):
    """Kapela-Simo reduced coordinates (q1, q2, p1, p2) on their section q3 = 0, p3 > 0, at energy
    H_KS and angular momentum M (unit masses) -> canonical heliocentric state (Q1, Q2, P1, P2).
    Q1 = (q1, 0), Q2 = (q2, 0), P1 = (p1, -L/q1), P2 = (p2, p3), L = q2 p3 - M."""
    q1, q2, p1, p2 = y
    U = -1.0 / q1 - 1.0 / abs(q2) - 1.0 / abs(q1 - q2)
    a = 1.0 - q2 / q1 + q2 * q2 / q1 ** 2
    b = M / q1 - 2.0 * M * q2 / q1 ** 2
    c = p1 * p1 + p2 * p2 + p1 * p2 + M * M / q1 ** 2 + U - H_KS
    p3 = (-b + math.sqrt(b * b - 4 * a * c)) / (2 * a)
    L = q2 * p3 - M
    return np.array([q1, 0.0, q2, 0.0, p1, -L / q1, p2, p3])


def guess_period(x, masses, lo, hi, n=41):
    best = None
    for T in np.linspace(lo, hi, n):
        th, mis = nf.relative_closure(x, masses, T)
        if best is None or mis < best[2]:
            best = (float(T), float(th), mis)
    return best


def inside(v, iv):
    return bool(iv[0] <= v <= iv[1])


def outside(v, iv):
    """Distance from v to the interval iv (0 if inside)."""
    return float(max(iv[0] - v, v - iv[1], 0.0))


def v1_eights():
    rows = []
    for M, pub in KS.items():
        x = ks_to_reduced(pub["y"], M)
        T, th, _ = guess_period(x, UNIT, 6.2, 6.3)
        r = nf.analyse(x, UNIT, T, th, reduced_input=True)
        d = np.array(r["d_KS"])
        mu = [complex(math.cos(2 * math.pi * w), math.sin(2 * math.pi * w)) for w in r["omega"]]
        row = {"M": M, "status": r["status"], "period": r["period"], "relative_rotation": r["relative_rotation"],
               "energy_minus_hKS": r["energy"] - H_KS, "angular_momentum": r["angular_momentum"],
               "refine": r["refine"], "omega": r["omega"], "sigma": r["sigma"], "tau": r["tau"],
               "det_tau": r["det_tau"], "d_KS": r["d_KS"], "det_d_KS": r["det_d_KS"],
               "tau_err_rel": r["tau_err_rel"], "sympl_defect_rel": r["sympl_defect_rel"],
               "published": {k: pub[k] for k in ("d11", "d12_abs", "d12_sign", "d22", "det")},
               "inside": {"d11": inside(d[0, 0], pub["d11"]), "d12_abs": inside(abs(d[0, 1]), pub["d12_abs"]),
                          "d12_sign_equal": bool(np.sign(d[0, 1]) == pub["d12_sign"]),
                          "d22": inside(d[1, 1], pub["d22"]), "det": inside(r["det_d_KS"], pub["det"]),
                          "mu_distance_to_enclosure": [max(outside(m.real, p[:2]), outside(m.imag, p[2:]))
                                                       for m, p in zip(mu, pub["mu"])]},
               "mu": [[m.real, m.imag] for m in mu], "mu_published": pub["mu"]}
        rows.append(row)
    # the catalogue figure-eight (different size, inertial starting state, no symmetry reduction)
    rec = catalog.load("hristov", "fig8sat821")[0]
    r = nf.analyse(dyn.flatten(rec["q0"], rec["v0"]), rec["masses"], rec["period"], 0.0)
    scale = math.sqrt(abs(r["energy"]) / abs(H_KS))      # tau |H|^(-1/2) is scale-free
    pub_nu = sorted(float(a) for a in rec["given"]["stability_angles"])
    cat = {"id": rec["id"], "omega": r["omega"], "omega_published_hristov": pub_nu,
           "omega_published_simo": list(SIMO_NU),
           "omega_minus_hristov": [r["omega"][i] - pub_nu[i] for i in range(2)],
           "tau_rescaled_to_hKS": (np.array(r["tau"]) / scale).tolist(),
           "det_rescaled_to_hKS": r["det_tau"] / scale ** 2, "det_tau_hat": r["det_tau_hat"],
           "note03_tau": NOTE03_TAU, "note03_det": NOTE03_DET}
    eight = rows[0]
    cat["det_tau_hat_KS_point"] = eight["det_tau"] * (eight["period"] * abs(H_KS)) ** 2
    return {"eights": rows, "catalogue_eight": cat}


def _orbits_for_invariance():
    """(name, reduced state, masses, T, theta) for four orbits of different kinds."""
    out = []
    x = ks_to_reduced(KS[0.0]["y"], 0.0)
    out.append(("figure-eight (KS point)", x, UNIT, *guess_period(x, UNIT, 6.2, 6.3)[:2]))
    x = ks_to_reduced(KS[0.1484375]["y"], 0.1484375)
    out.append(("rotating eight M=0.1484375", x, UNIT, *guess_period(x, UNIT, 6.2, 6.3)[:2]))
    recs = {r["id"]: r for r in catalog.load("liliao_large", "roadmap_case2")}
    for rid in ("liliao_large:roadmap_case2:2.6000_37.5000", "liliao_large:roadmap_case2:7.1000_21.5000"):
        r = recs.get(rid)
        if r is None:
            continue
        out.append((rid, nf.to_reduced(dyn.flatten(r["q0"], r["v0"]), r["masses"]), r["masses"], r["period"],
                    r["relative_rotation"]))
    return out


def _tilted(x, masses, seed, amp=0.4):
    fr = nf.Frame(x, masses)
    rng = np.random.default_rng(seed)
    r1, r2 = rng.standard_normal(8), rng.standard_normal(8)
    return (fr.X + amp * np.linalg.norm(fr.X) * r1 / np.linalg.norm(r1),
            fr.xi + amp * np.linalg.norm(fr.xi) * r2 / np.linalg.norm(r2))


def v2_invariance():
    out = []
    for name, x, masses, T, th in _orbits_for_invariance():
        base = nf.analyse(x, masses, T, th, reduced_input=True)
        if base["status"] != "ok":
            out.append({"orbit": name, "status": base["status"]})
            continue
        xr = np.array(base["x0"])
        variants = []
        for shift in (0.13, 0.37, 0.71):
            variants.append((f"start shifted by {shift} T", dict(start_shift=shift), xr, masses))
        for seed in (1, 2):
            variants.append((f"tilted section, seed {seed}", dict(section=_tilted(xr, masses, seed)), xr, masses))
        # relabel the bodies: body 3 (the origin of the heliocentric chart) becomes body 1 or 2
        s12 = nf.from_reduced(xr, masses)
        for perm in ((2, 0, 1), (1, 2, 0)):
            q, v = s12[:6].reshape(3, 2)[list(perm)], s12[6:].reshape(3, 2)[list(perm)]
            mp = [masses[i] for i in perm]
            variants.append((f"bodies relabelled {perm}", dict(), nf.to_reduced(np.concatenate([q.ravel(), v.ravel()]), mp), mp))
        rows = []
        tb = np.array(base["tau"])
        for label, kw, xv, mv in variants:
            r = nf.analyse(xv, mv, base["period"], base["relative_rotation"], reduced_input=True, **kw)
            if r["status"] != "ok":
                rows.append({"variant": label, "status": r["status"], "error": r.get("error")})
                continue
            rows.append({"variant": label, "status": "ok", "det_tau": r["det_tau"],
                         "det_rel_diff": abs(r["det_tau"] - base["det_tau"]) / abs(base["det_tau"]),
                         "tau_max_rel_diff": float(np.abs(np.array(r["tau"]) - tb).max() / np.abs(tb).max()),
                         "omega_max_diff": float(np.abs(np.array(r["omega"]) - np.array(base["omega"])).max()),
                         "sigma_equal": r["sigma"] == base["sigma"], "tau_err_rel_estimate": r["tau_err_rel"],
                         "sympl_defect_rel": r["sympl_defect_rel"]})
        out.append({"orbit": name, "masses": list(masses), "period": base["period"],
                    "relative_rotation": base["relative_rotation"], "angular_momentum": base["angular_momentum"],
                    "omega": base["omega"], "sigma": base["sigma"], "tau": base["tau"], "det_tau": base["det_tau"],
                    "det_tau_hat": base["det_tau_hat"], "tau_err_rel_estimate": base["tau_err_rel"],
                    "variants": rows,
                    "max_det_rel_diff": max((v["det_rel_diff"] for v in rows if v["status"] == "ok"), default=None),
                    "max_tau_rel_diff": max((v["tau_max_rel_diff"] for v in rows if v["status"] == "ok"), default=None)})
    return out


def v3_symplecticity():
    out = []
    for name, x, masses, T, th in _orbits_for_invariance():
        xr, Tr, thr, _ = nf.refine(x, masses, T, th)
        for label, section in (("default section", None), ("tilted section, seed 1", _tilted(xr, masses, 1))):
            fr = nf.Frame(xr, masses, section)
            jet = nf.reduced_map_jet(fr, Tr, thr)
            row = {"orbit": name, "section": label, "form_is_constant": jet["form_is_constant"],
                   "defect_abs": jet["sympl_defect"], "defect_rel": jet["sympl_defect_rel"],
                   "jet_norms": jet["jet_norms"], "JS_minus_standard": float(np.abs(jet["JS"] - nf.JS_STD).max())}
            if section is None:
                # negative control: a relative change of 1e-6 in one cubic coefficient must be seen
                P3 = jet["P3"].copy()
                i = np.unravel_index(np.argmax(np.abs(P3)), P3.shape)
                P3[i] *= 1.0 + 1e-6
                D = [jet["P1"], 2 * jet["P2"], 3 * nf.sym(P3)]
                J0 = [nf.JS_STD, np.zeros((4, 4, 4)), np.zeros((4, 4, 4, 4))]
                S = nf._mp_mul(nf._mp_mul(nf._mp_T(D), J0), D)
                S2 = 0.5 * (S[2] + np.swapaxes(S[2], 2, 3))
                n1, n2, n3 = jet["jet_norms"]
                row["negative_control_defect_rel_deg2"] = float(np.abs(S2).max() / (n1 * n3 + n2 * n2))
            out.append(row)
    return out


def v4_jet_against_map():
    out = []
    rng = np.random.default_rng(5)
    dirs = rng.standard_normal((3, 4))
    dirs /= np.linalg.norm(dirs, axis=1)[:, None]
    for name, x, masses, T, th in _orbits_for_invariance()[:3]:
        r = nf.analyse(x, masses, T, th, reduced_input=True, keep_jet=True)
        jet, fr = r["_jet"], r["_frame"]
        exact = nf.ReducedMap(fr, r["period"], r["relative_rotation"])
        P = (jet["P1"], jet["P2"], jet["P3"])
        scale = 1.0 / max(1.0, jet["jet_norms"][2] ** (1 / 3))
        rows = []
        for eps in (8e-3, 4e-3, 2e-3, 1e-3):
            e = eps * scale
            errs = [float(np.abs(exact(e * d) - nf.poly_eval(P, e * d)).max()) for d in dirs]
            lin = [float(np.abs(exact(e * d) - P[0] @ (e * d)).max()) for d in dirs]
            rows.append({"eps": e, "max_err_order3": max(errs), "max_err_order1": max(lin)})
        ratios = [rows[i]["max_err_order3"] / rows[i + 1]["max_err_order3"] for i in range(len(rows) - 1)]
        out.append({"orbit": name, "rows": rows, "error_ratios_per_halving": ratios, "expected_ratio": 16.0})
    return out


def v5_synthetic():
    out = {"conjugated_twist_maps": [], "henon": [], "coupled_henon": None}
    cases = [([0.11, 0.37], [1, 1], [[0.7, -0.2], [-0.2, 0.3]]),
             ([0.0084, 0.298], [-1, 1], [[5.9857, 0.5586], [0.5586, -0.0129]]),
             ([0.21, 0.43], [1, -1], [[-1.3, 0.4], [0.4, 0.05]]),
             ([0.13, 0.29], [-1, -1], [[0.0, 1.0], [1.0, 0.0]]),
             ([0.17, 0.31], [1, -1], [[2.0, 1.0], [1.0, 0.5]])]          # degenerate twist, det = 0
    for seed, (om, sg, tau) in enumerate(cases):
        P = nf.synthetic_map_jet(om, sg, tau, seed=seed)
        r = nf.birkhoff(*P)
        out["conjugated_twist_maps"].append({
            "seed": seed, "omega": om, "sigma": sg, "tau": tau, "det_tau": float(np.linalg.det(np.array(tau))),
            "omega_err": float(np.abs(np.array(r["omega"]) - om).max()), "sigma_recovered": r["sigma"] == sg,
            "tau_err": float(np.abs(r["tau"] - np.array(tau)).max()), "det_recovered": float(np.linalg.det(r["tau"])),
            "jet_norms": [float(np.abs(p).max()) for p in P]})
    for a1, a2 in ((1.3, 2.1), (0.7, 2.6), (0.4, 1.7)):
        r = nf.birkhoff(*nf.henon4_jet(a1, a2))
        out["henon"].append({"a": [a1, a2], "tau_diag": [float(r["tau"][0, 0]), float(r["tau"][1, 1])],
                             "closed_form": [nf.henon_twist(a1), nf.henon_twist(a2)],
                             "offdiag": float(r["tau"][0, 1])})
    # coupled polynomial map: no closed form; compare with rotation numbers of its exact iterates
    a1, a2, eps = 1.3, 2.3, 0.6
    P = nf.henon4_jet(a1, a2, eps, quartic=-0.5)
    r = nf.birkhoff(*P)
    fake = {"_nf": r, "_frame": None, "omega": r["omega"], "sigma": r["sigma"], "tau": r["tau"].tolist(),
            "period": None, "relative_rotation": None}
    rows = []
    for amp in ((0.004, 0.0), (0.0, 0.004), (0.004, 0.004), (0.008, 0.008)):
        f = nf.frequency_check(fake, amp, n_iter=4096, iterate=lambda s: nf.poly_eval(P, s))
        rows.append({"amplitudes": amp, **f})
    out["coupled_henon"] = {"a": [a1, a2], "eps": eps, "quartic": -0.5, "omega": r["omega"], "tau": r["tau"].tolist(),
                            "frequency_check": rows}
    return out


def _amplitude(r, j, target):
    """Amplitude |z_j| whose own-frequency shift |tau_jj| 2 pi |z_j|^2 is `target` turns, capped at
    a quarter of the amplitude at which the nearest resonance of order <= 4 is reached."""
    tjj = abs(r["tau"][j][j])
    a = math.sqrt(target / (2 * math.pi * tjj)) if tjj > 0 else math.inf
    cap = 0.25 * math.sqrt(r["resonance_actions"][3]["action"] / (2 * math.pi))
    return min(a, cap)


def v6_frequency():
    out = []
    for name, x, masses, T, th in _orbits_for_invariance():
        r = nf.analyse(x, masses, T, th, reduced_input=True, keep_jet=True)
        if r["status"] != "ok":
            out.append({"orbit": name, "status": r["status"]})
            continue
        rows = []
        for target in (1e-5, 4e-5):
            a1, a2 = _amplitude(r, 0, target), _amplitude(r, 1, target)
            for amp in ((a1, 0.0), (0.0, a2), (a1, a2)):
                f = nf.frequency_check(r, amp, n_iter=1024)
                rows.append({"amplitudes": amp, **f})
        out.append({"orbit": name, "masses": list(masses), "omega": r["omega"], "sigma": r["sigma"], "tau": r["tau"],
                    "nearest_resonance_action": r["resonance_actions"][3], "rows": rows,
                    "max_rel_diff": max(v for row in rows for v in row["rel_diff"] if v is not None)})
    return out


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    res = {}
    for key, fn in (("V1_eights", v1_eights), ("V2_invariance", v2_invariance), ("V3_symplecticity", v3_symplecticity),
                    ("V4_jet_against_map", v4_jet_against_map), ("V5_synthetic", v5_synthetic),
                    ("V6_frequency", v6_frequency)):
        t0 = time.time()
        res[key] = fn()
        res[key + "_seconds"] = time.time() - t0
        print(f"== {key} ({res[key + '_seconds']:.0f} s)", flush=True)
        print(json.dumps(nf.jsonable(res[key]), indent=1)[:6000], flush=True)
    (OUT / "validation.json").write_text(json.dumps(nf.jsonable(res), indent=1))
    print("written", OUT / "validation.json")


if __name__ == "__main__":
    main()

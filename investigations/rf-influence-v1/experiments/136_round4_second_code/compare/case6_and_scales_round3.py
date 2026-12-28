"""Round 4, round 3 of the comparison (agent label compare-3, 27 December 2026): two diagnoses on
made-up rows, library r4_rule 1.1 beside second code r4second 1.2.

Part 1, case 6 against case 4. On the eight rows of altered_inputs_round3.py whose stored rotation
is replaced by 0 (the first row of each development set with a rotation other than 0), for each
code: the 12 eigenvalues of its own matrix M_T, the eigenvalue chosen for each mode, whether it is
real, Omega(Re v, Im v) of its eigenvector, and the eigenvalue miss formed before any vector is
scaled. Then the two matrices are exchanged: the selection of the library (record_modes) is run on
the matrix of the second code and the selection of the second code (mode_vectors) on the matrix of
the library.

Part 2, the scales. Both codes on devH#008 with orb.ell and orb.u multiplied by powers of ten, to
see whether case 9 (a mode square that is not finite) or case 16 (E_perp not a positive finite
number) can be reached by altering an input row.

Both codes are imported read-only; neither file is edited (in part 1 the library's function
record_modes is wrapped for the length of one call, to read the matrix it is handed, and put
back). Development rows only. No neighbour is integrated. The rows are made up: no number of this
script is a prediction for an orbit.

Writes results/136_round4_second_code/compare/case6_and_scales_round3.json.

    python -B case6_and_scales_round3.py --workers 3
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

os.environ.setdefault("PYTHONDONTWRITEBYTECODE", "1")
sys.dont_write_bytecode = True
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
LIB = ROOT / "experiments" / "132_round4_rule"
CODE = ROOT / "experiments" / "136_round4_second_code" / "code"
OUT = ROOT / "results" / "136_round4_second_code" / "compare"
INP = ROOT / "results" / "136_round4_second_code" / "inputs" / "dev_prep.jsonl"
DEV_SETS = ["A", "D", "C2", "L", "H", "U", "devA", "devD", "devC2", "devC2p", "devR2b", "devL", "devH"]
SCALES = [(f, f) for f in (1e100, 1e150, 1e153, 1e154, 1e155, 1e160, 1e200, 1e-100, 1e-150, 1e-160, 1e-162, 1e-165, 1e-200)] + \
         [(1e-150, 1e150), (1e150, 1e-150), (1.0, 1e200), (1e200, 1.0), (1.0, 1e-200), (1e-200, 1.0)]


def work(job):
    kind, rid, line, arg = job
    for p in (LIB, CODE, HERE):
        if str(p) not in sys.path:
            sys.path.insert(0, str(p))
    import numpy as np
    np.seterr(all="ignore")
    import r4_rule as R
    import r4second as S
    import altered_inputs_round3 as A3
    row = json.loads(line)
    assert row["id"] == rid and "#" in rid and rid.split("#")[0] in DEV_SETS and not rid.startswith("r4")     # development rows only
    if kind == "scale":
        fe, fu = arg
        row["orb"]["ell"] *= fe
        row["orb"]["u"] *= fu
        out = {"kind": kind, "row": rid, "factor_ell": fe, "factor_u": fu, "ell": row["orb"]["ell"], "u": row["orb"]["u"]}
        try:
            o = R.predict(row["orb"], row["twist"], row["K"], row["m"])
            out.update(lib_status=o["status"], lib_reason=o["abstain_reason"], lib_case=A3.lib_case(o["abstain_reason"]) if o["status"] == "abstain" else "",
                       lib_rank_ratio_min=o["rank_ratio_min"], lib_kappa_exact=o["kappa_exact"], lib_rho_S2=o["rho_S2"], lib_P_R=o["P_R"], lib_P_V=o["P_V"],
                       lib_E_perp=o["E_perp"], lib_rho_geo=o["rho_geo"], lib_rho_res=o["rho_res"])
        except Exception as e:
            out.update(lib_status="error raised", lib_reason="%s: %s" % (type(e).__name__, e), lib_case="6" if "cannot be scaled" in str(e) else "24")
        s = S.predict(row)
        out.update(sec_status=s["status"], sec_case="" if s["case"] is None else str(s["case"]), sec_note=s["note"], sec_rank_ratio_min=s["sv_ratio_min"],
                   sec_kappa_exact=s["kappa_exact"], sec_rho_S2=s["rho_S2"], sec_P_R=s["P_R_s1"], sec_P_V=s["P_V_s1"], sec_E_perp=s["E_perp_s1"],
                   sec_rho_geo=s["rho_geo_s1"], sec_rho_res=s["rho_res_s1"])
        lib_o = {"radius": "radius", "abstain": "abstain", "error raised": "failed"}[out["lib_status"]]
        out["same_status_and_case"] = int(lib_o == out["sec_status"] and out["lib_case"] == out["sec_case"])
        if lib_o == "radius" and out["sec_status"] == "radius":
            out["largest_relative_difference"] = max(abs(out["sec_" + k] / out["lib_" + k] - 1.0) for k in ("P_R", "P_V", "rho_geo", "rho_res", "E_perp", "rho_S2"))
        return out
    # kind == "rotation": the stored rotation replaced by 0
    orb = dict(row["orb"])
    theta = orb["relative_rotation"]
    orb["relative_rotation"] = 0.0
    omega = row["twist"]["omega"]
    cap = {}
    orig = R.record_modes

    def spy(M, om, J):
        cap["M"], cap["J"] = M.copy(), J.copy()
        return orig(M, om, J)

    out = {"kind": kind, "row": rid, "stored_rotation": theta, "omega": omega}
    R.record_modes = spy
    try:
        try:
            pd = R.phase_data(orb, omega)
            out["library"] = "no error; eigenvalue miss %r" % pd["eig_miss"]
        except Exception as e:
            out["library"] = "error raised: %s: %s" % (type(e).__name__, e)
    finally:
        R.record_modes = orig
    ML, JL = cap["M"], cap["J"]
    inp = S.read_inputs(dict(row, orb=orb))
    t, _ph = S.phases(inp["masses"], inp["x0"], inp["T"])
    _X, Phi, _n = S.integrate_flow(inp["masses"], inp["x0"], np.concatenate([t, [inp["T"]]]))
    MS = S.rotation12(-0.0) @ Phi[S.N_PHASE]
    JS = S.j_matrix(inp["masses"])
    out["largest |M_T of the library - M_T of the second code| over largest |M_T|"] = float(np.abs(ML - MS).max() / np.abs(ML).max())
    for name, M, J in (("library", ML, JL), ("second", MS, JS)):
        ev, vec = np.linalg.eig(M)
        used, modes, miss = set(), [], 0.0
        for j in range(2):
            target = np.exp(2j * np.pi * omega[j])
            i = min((i_ for i_ in range(12) if i_ not in used), key=lambda i_: abs(ev[i_] - target))
            used.add(i)
            miss = max(miss, float(abs(ev[i] - target)))
            modes.append({"mode": j + 1, "target": [float(target.real), float(target.imag)], "chosen": [float(ev[i].real), float(ev[i].imag)],
                          "distance": float(abs(ev[i] - target)), "chosen_is_real": bool(ev[i].imag == 0.0),
                          "Omega(Re v, Im v)": float(vec[:, i].real @ J @ vec[:, i].imag), "distance of the chosen eigenvalue from 1": float(abs(ev[i] - 1.0))})
        out[name + ": eigenvalues as listed"] = [[float(z.real), float(z.imag)] for z in ev]
        out[name + ": eigenvalues within 1e-5 of 1"] = [[float(z.real), float(z.imag)] for z in ev if abs(z - 1.0) < 1e-5]
        out[name + ": modes"] = modes
        out[name + ": eigenvalue miss formed before any vector is scaled"] = miss
        out[name + ": a chosen eigenvalue is real"] = bool(any(m["chosen_is_real"] for m in modes))

    def lib_sel(M):
        try:
            _V, _sig, miss = R.record_modes(M, omega, JL)
            return "abstain, case 4 (miss %.6g)" % miss if miss > R.EIG_TOL else "no case (miss %.3g)" % miss
        except Exception as e:
            return "failed, case %s (%s)" % ("6" if "cannot be scaled" in str(e) else "24", e)

    def sec_sel(M):
        try:
            _MT, _v, miss, _signs, _chosen = S.mode_vectors(M, 0.0, omega, JS)
            return "abstain, case 4 (miss %.6g)" % miss if miss > S.EIG_MISS_MAX else "no case (miss %.3g)" % miss
        except Exception as e:
            return "failed, case %s (%s)" % ("6" if "case 6" in str(e) else "24", e)

    out["selection of the library on the matrix of the library"] = lib_sel(ML)
    out["selection of the library on the matrix of the second code"] = lib_sel(MS)
    out["selection of the second code on the matrix of the second code"] = sec_sel(MS)       # mode_vectors applies the rotation 0 itself
    out["selection of the second code on the matrix of the library"] = sec_sel(ML)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=3)
    a = ap.parse_args()
    if a.workers > 3:
        raise SystemExit("at most 3 workers beside the parent")
    lines = {json.loads(l)["id"]: l for l in INP.read_text().splitlines() if l.strip()}
    alt = json.loads((OUT / "altered_inputs_round3.json").read_text())
    rot_ids = alt["rows_with_the_rotation_replaced"]
    B = "devH#008"
    jobs = [("rotation", r, lines[r], None) for r in rot_ids] + [("scale", B, lines[B], s) for s in SCALES]
    t0 = time.time()
    with mp.get_context("spawn").Pool(a.workers) as pool:
        res = list(pool.imap(work, jobs, chunksize=1))
    rot = [r for r in res if r["kind"] == "rotation"]
    sca = [r for r in res if r["kind"] == "scale"]

    def js(v):
        return repr(v) if isinstance(v, float) and not math.isfinite(v) else v

    out = {"written_by": "case6_and_scales_round3.py (agent compare-3), 27 December 2026",
           "rotation_rows": rot, "scale_rows": [{k: js(v) for k, v in r.items()} for r in sca],
           "scale_rows_total": len(sca), "scale_rows_same_status_and_case": sum(r["same_status_and_case"] for r in sca),
           "wall_seconds": time.time() - t0}
    (OUT / "case6_and_scales_round3.json").write_text(json.dumps(out, indent=1) + "\n")
    for r in rot:
        print("%-11s miss before scaling: library %.6g, second %.6g | chosen real: library %s, second %s | eigenvalues within 1e-5 of 1: library %s; second %s" % (
            r["row"], r["library: eigenvalue miss formed before any vector is scaled"], r["second: eigenvalue miss formed before any vector is scaled"],
            [m["chosen_is_real"] for m in r["library: modes"]], [m["chosen_is_real"] for m in r["second: modes"]],
            ["%.3g%+.3gi" % (z[0] - 1.0, z[1]) for z in r["library: eigenvalues within 1e-5 of 1"]],
            ["%.3g%+.3gi" % (z[0] - 1.0, z[1]) for z in r["second: eigenvalues within 1e-5 of 1"]]))
        for k in ("selection of the library on the matrix of the library", "selection of the library on the matrix of the second code",
                  "selection of the second code on the matrix of the second code", "selection of the second code on the matrix of the library"):
            print("      %-64s %s" % (k, r[k]))
        print("      matrices differ by a relative %.2g" % r["largest |M_T of the library - M_T of the second code| over largest |M_T|"])
    for r in sca:
        print("ell x %-7g u x %-7g | library: %-12s %-3s %-42s | second: %-8s %-3s %-42s | %s%s" % (
            r["factor_ell"], r["factor_u"], r["lib_status"], r["lib_case"], (r["lib_reason"] or "")[:42], r["sec_status"], r["sec_case"], (r["sec_note"] or "")[:42],
            "same" if r["same_status_and_case"] else "NOT THE SAME", "" if "largest_relative_difference" not in r else "; numbers to %.2g" % r["largest_relative_difference"]))
    print("scale rows: the same status and case on %d of %d; %.0f s wall" % (out["scale_rows_same_status_and_case"], len(sca), time.time() - t0))


if __name__ == "__main__":
    main()

"""DEVELOPMENT, exploratory. Step 1: order-3 jets of the reduced return map and the coefficients
of the normal form, recomputed for every linearly stable development orbit.

The stage files of the measured sets store the twist matrix but not the jets. This step runs
rfi.normal_form.analyse(state, masses, T, theta, res_tol=0, err_tol=inf, keep_jet=True) again on
the reference state of each orbit (prep.jsonl, field "work": the state the pipeline used), with
the default tolerances (1e-15, 1e-18) and max_order 8, which are the values every stored twist
was computed with (experiments 080, 090 and 070 call analyse with them; experiment 061, whose
stored twist R2 and R2b use, calls analyse with the defaults). The thresholds are switched off
here because they only decide the status, which is taken from the stored record.

Per orbit it keeps (results/104_dev_master/parts/twist/<id>.npz):
  P1, P2, P3   Taylor tensors of the reduced return map, P(s) = P1 s + P2 ss + P3 sss, in the
               section coordinates s of rfi.normal_form.Frame (symmetric in the lower indices)
  JS, x0, W, N the symplectic form of the chart, the base point (reduced canonical coordinates)
               and the frame: x - x0 = W s + N c(s)
  V, lam       complex eigenbasis (columns v1, conj v1, v2, conj v2, normalised as in
               rfi.normal_form.birkhoff) and the multipliers (mu1, conj mu1, mu2, conj mu2)
  B, C         quadratic and cubic coefficients of the map in the eigen-coordinates
               u = V^-1 s = (z1, conj z1, z2, conj z2):  u_c -> lam_c u_c + B[c,i,k] u_i u_k
               + C[c,i,j,k] u_i u_j u_k  (symmetric tensors, every index order summed)
  den2, H2     den2[c,i,k] = lam_i lam_k - lam_c;  H2 = B / den2: quadratic coefficients of the
               normalising transformation (the code removes EVERY quadratic term)
  R, den3      R = C + 2 sym(B . H2): cubic coefficients of the map after the quadratic step;
               den3[c,i,j,k] = lam_i lam_j lam_k - lam_c
  d            resonant coefficients d_jl recomputed from R (must equal those of the code)
and the scalars needed to compare with the stored record (omega, sigma, tau, cond_V, ...).
These arrays are the same objects as the local variables B, C, den2, H2, R of
rfi.normal_form.birkhoff, recomputed here with the same lines from the kept jet.

Run:  nice -n 5 .env/bin/python experiments/104_dev_master/m01_twist_jets.py --workers 5
Resumable: an orbit whose part file exists is skipped.
"""
import argparse
import math
import multiprocessing as mp
import time

import numpy as np

import m_lib as M


def work(item):
    from rfi import dynamics as dyn
    from rfi import normal_form as nf
    t0 = time.process_time()
    w = item["work"]
    out = M.PARTS / "twist" / (M.safe_name(item["key"]) + ".npz")
    state = dyn.flatten(w["q0"], w["v0"])
    res = nf.analyse(state, w["masses"], float(w["period"]), float(w["relative_rotation"]),
                     res_tol=0.0, err_tol=math.inf, keep_jet=True)
    if res.get("status") != "ok":
        np.savez_compressed(out, status=str(res.get("status")), error=str(res.get("error")))
        return item["key"], res.get("status"), time.process_time() - t0
    jet, fr, b = res["_jet"], res["_frame"], res["_nf"]
    P1, P2, P3 = jet["P1"], jet["P2"], jet["P3"]
    V = b["V"]
    Vi = np.linalg.inv(V)
    mus = b["mu"]
    lam = np.array([mus[0], np.conj(mus[0]), mus[1], np.conj(mus[1])])
    # the lines of rfi.normal_form.birkhoff
    B = nf.sym(np.einsum("ca,aij,ik,jl->ckl", Vi, P2, V, V))
    C = nf.sym(np.einsum("ca,aijm,ik,jl,mn->ckln", Vi, P3, V, V, V))
    den2 = lam[None, :, None] * lam[None, None, :] - lam[:, None, None]
    H2 = B / den2
    R = C + 2.0 * nf.sym(np.einsum("jkb,kcd->jbcd", B, H2))
    den3 = lam[None, :, None, None] * lam[None, None, :, None] * lam[None, None, None, :] - lam[:, None, None, None]
    d = np.zeros((2, 2), dtype=complex)
    for j in range(2):
        for l in range(2):
            d[j, l] = (3.0 if l == j else 6.0) * R[2 * j, 2 * j, 2 * l, 2 * l + 1] / lam[2 * j]
    np.savez_compressed(
        out, status="ok", P1=P1, P2=P2, P3=P3, JS=jet["JS"], x0=fr.x0, W=fr.W, N=fr.N, V=V, lam=lam, B=B, C=C,
        den2=den2, H2=H2, R=R, den3=den3, d=d, d_code=b["d"],
        omega=np.array(res["omega"]), sigma=np.array(res["sigma"]), tau=np.array(res["tau"]),
        tau_raw=b["tau_raw"], action_unit=res["action_unit"], period=res["period"],
        relative_rotation=res["relative_rotation"], energy=res["energy"], angular_momentum=res["angular_momentum"],
        cond_V=res["cond_V"], h2_max=res["h2_max"], h3_max=res["h3_max"], tau_err_abs=res["tau_err_abs"],
        tau_err_rel=res["tau_err_rel"], tau_tol_diff=res["tau_tol_diff"], tau_asym=res["tau_asym"],
        re_d_max=res["re_d_max"], det_tau=res["det_tau"], det_err_est=res["det_err_est"],
        sympl_defect_rel=np.array(res["sympl_defect_rel"]), jet_norms=np.array(res["jet_norms"]),
        margin=res["margin"], closure=res["closure"], const_residual=res["const_residual"],
        refine_shift=res["refine"]["shift"], refine_iterations=res["refine"]["iterations"],
        delta4=res["delta4"], lin_err=b["lin_err"], form_is_constant=bool(jet["form_is_constant"]),
        cpu=time.process_time() - t0)
    return item["key"], "ok", time.process_time() - t0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=M.MAX_WORKERS)
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()
    (M.PARTS / "twist").mkdir(parents=True, exist_ok=True)
    banned = M.test_orbit_ids()
    items, seen = [], set()
    for name in M.SET_ORDER:
        prep = M.prep_by_id(name)
        for o in M.orbit_list(name):
            assert o["id"] not in banned, o["id"]
            w = prep[o["id"]]["work"]
            # R2 and R2b share records: same id and same state -> one computation
            key = o["id"]
            if key in seen:
                continue
            seen.add(key)
            if (M.PARTS / "twist" / (M.safe_name(key) + ".npz")).exists():
                continue
            items.append({"key": key, "work": w, "steps": prep[o["id"]]["orb"]["steps_per_period"]})
    items.sort(key=lambda it: -it["steps"])          # long orbits first
    if args.limit:
        items = items[-args.limit:]
    print(len(items), "orbits to do,", len(seen), "distinct ids", flush=True)
    t0 = time.time()
    cpu = 0.0
    with mp.Pool(max(1, min(args.workers, M.MAX_WORKERS))) as pool:
        for i, (key, status, c) in enumerate(pool.imap_unordered(work, items, chunksize=1)):
            cpu += c
            if status != "ok":
                print("NOT OK", key, status, flush=True)
            if (i + 1) % 25 == 0 or i + 1 == len(items):
                print(i + 1, "of", len(items), round(time.time() - t0), "s wall", round(cpu), "s cpu", flush=True)


if __name__ == "__main__":
    main()

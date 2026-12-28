"""Audit of the multiprecision path against published stability angles (Sofia tables, ~30 digits).

    .env/bin/python experiments/011_labeller_b/audit_angles.py [N_PER_SUBSET=8]

For the N records with the shortest periods that carry published angles in hristov fig8sat821
and chor462, labeller B is run at p = 256 bits, tol = 1e-45 (no ladder), and
nu_B = arccos(rho_B / 2) / (2 pi) is compared with the published nu.  The published angles are
read only after the computation.  Output: results/011_labeller_b/audit_angles.jsonl
"""
import sys

from common import OUT, WORKERS, read_jsonl, slim


def work(item):
    from rfi_b import labeller
    o = labeller.run_mp(item["rec"], 256, 1e-45)
    return {"id": item["id"], "period": float(item["rec"]["period"]), "rho_str": o["rho_str"], "margin_str": o["margin_str"],
            "closure_cart": o["closure_cart"], "sympl4": o["sympl4"], "recip_c3": o["recip_c3"], "recip_det": o["recip_det"],
            "leak": o["leak"], "steps": o["steps"], "order": o["order"], "p_bits": o["p_bits"], "seconds": o["seconds"]}


if __name__ == "__main__":
    import mpmath
    from rfi import catalog, jobs
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 8
    items, pub = [], {}
    for name in ("fig8sat821", "chor462"):
        recs = [r for r in catalog.load("hristov", name) if r["given"].get("stability_angles")]
        recs.sort(key=lambda r: float(r["period"]))
        for r in recs[:n]:
            if r["id"] not in pub:
                items.append({"id": r["id"], "rec": slim(r)})
                pub[r["id"]] = r["given"]["stability_angles"]
    print(jobs.run(work, items, OUT / "audit_angles.jsonl", workers=WORKERS, chunksize=1))
    mpmath.mp.prec = 300
    worst = 0
    for o in read_jsonl(OUT / "audit_angles.jsonl"):
        nus = sorted(mpmath.acos(mpmath.mpf(s[0]) / 2) / (2 * mpmath.pi) for s in o["rho_str"])
        ref = sorted(mpmath.mpf(s) for s in pub[o["id"]])
        d = max(abs(a - b) for a, b in zip(nus, ref))
        digits = min(len(s.split(".")[1].lstrip("0")) for s in pub[o["id"]])
        worst = max(worst, d)
        print(f"{o['id']}  T = {o['period']:.4g}  closure {o['closure_cart']:.1e}  max |nu_B - nu_published| = {mpmath.nstr(d, 3)}"
              f"  (published significant digits: {digits})")
    print("worst difference:", mpmath.nstr(worst, 3))

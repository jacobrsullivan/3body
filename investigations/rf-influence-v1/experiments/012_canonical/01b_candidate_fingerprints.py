"""Step 1b (between two runs of step 2): fingerprints of the Sofia records that are T*-candidates
for a Shanghai equal-mass record, and of both members of a candidate pair in 128-bit arithmetic
when a double-precision fingerprint is not good.

Run from the investigation root, after a first run of 02_build_index.py:
    .env/bin/python experiments/012_canonical/01b_candidate_fingerprints.py
Reads   results/012_canonical/unresolved_cases.json (kind tstar_coincidence_with_sofia_not_confirmed)
Writes  results/012_canonical/fp/zz_candidates.jsonl   (read after the other files, so a
        multiprecision fingerprint replaces the double-precision one of the same record)
Then run 02_build_index.py again.  Flow and quadratures only; no stability field is read.
Workers: 4.  Step budget per orbit in multiprecision: 15,000 steps (longer orbits are skipped
and stay in the unresolved list).
"""
import json
import pathlib
import sys
from decimal import Decimal, getcontext

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from rfi import canonical as cn  # noqa: E402
from rfi import catalog, jobs  # noqa: E402

RES = ROOT / "results" / "012_canonical"
CAND_MAX = 1e-5
MP_STEPS = 15000
getcontext().prec = 200


def state_strings(v):
    """(masses, q0, v0, T) as decimal strings in the centre-of-mass frame, from ic_strings."""
    ic = v["ic_strings"]
    if v["source"] == "liliao_planar" and "v1" in ic:
        a, b = Decimal(ic["v1"]), Decimal(ic["v2"])
        m3 = Decimal(ic["m3"])
        return [ic["m1"], ic["m2"], ic["m3"]], [["-1", "0"], ["1", "0"], ["0", "0"]], \
            [[str(a), str(b)], [str(a), str(b)], [str(-2 * a / m3), str(-2 * b / m3)]], ic["T"]
    if v["source"] == "hristov" and ic["parametrisation"] == "euler_half_twist":
        a, b = Decimal(ic["vx"]), Decimal(ic["vy"])
        return ["1", "1", "1"], [["-1", "0"], ["1", "0"], ["0", "0"]], \
            [[str(a), str(b)], [str(a), str(b)], [str(-2 * a), str(-2 * b)]], ic["T"]
    if (v["source"] == "hristov" and ic["parametrisation"] == "free_fall") or "x" in ic:
        x, y = Decimal(ic["x"]), Decimal(ic["y"])
        ms = [Decimal(ic.get(k, "1")) for k in ("m1", "m2", "m3")]
        pts = [(Decimal("-0.5"), Decimal(0)), (Decimal("0.5"), Decimal(0)), (x, y)]
        M = sum(ms)
        cx = sum(m * p[0] for m, p in zip(ms, pts)) / M
        cy = sum(m * p[1] for m, p in zip(ms, pts)) / M
        return [str(m) for m in ms], [[str(p[0] - cx), str(p[1] - cy)] for p in pts], \
            [["0", "0"]] * 3, ic["T"]
    raise ValueError("no string rule for " + v["id"])


def job(item):
    """Double precision first; 128-bit from the decimal strings if that is not good."""
    out = cn.fingerprint_job(item)
    good = out.get("ok") and out.get("virial") is not None and abs(out["virial"]) < 1e-9 \
        and out.get("closure") is not None and out["closure"] < 1e-7
    if good or not item.get("strings"):
        return out
    m, q, v, T = item["strings"]
    try:
        fp = cn.fingerprint(m, q, v, T, prec=128, max_steps=MP_STEPS)
    except Exception as exc:  # noqa: BLE001
        out["mp_error"] = repr(exc)[:200]
        return out
    if not fp["ok"]:
        out["mp_error"] = "step budget exhausted or not finite"
        return out
    fp["id"] = item["id"]
    sub = fp.pop("sub", {}) or {}
    fp["sub_mismatch"] = [float(f"{sub[k][1]:.3e}") if k in sub else None for k in range(2, cn.SUB_KMAX + 1)]
    pm = fp.get("prim_mult", 1)
    fp["sub_angle"] = sub[pm][0] if pm in sub else None
    for k in ("mass_fractions", "mass_ratios"):
        fp[k] = list(fp[k])
    for k in ("ell", "tau", "mbar", "K"):
        fp.pop(k, None)
    return json.loads(json.dumps(fp, default=float))


def job_ext(item):
    """Double-precision fingerprint with the sub-period search extended to T/k, k <= item['kmax']."""
    try:
        fp = cn.fingerprint(item["masses"], item["q0"], item["v0"], item["period"],
                            item.get("relative_rotation", 0.0), kmax=item["kmax"])
    except Exception as exc:  # noqa: BLE001
        return {"id": item["id"], "ok": False, "error": repr(exc)[:200]}
    fp["id"] = item["id"]
    sub = fp.pop("sub", {}) or {}
    fp["sub_kmax"] = item["kmax"]
    fp["sub_mismatch"] = [float(f"{sub[k][1]:.3e}") if k in sub else None for k in range(2, item["kmax"] + 1)]
    pm = fp.get("prim_mult", 1)
    fp["sub_angle"] = sub[pm][0] if pm in sub else None
    for k in ("mass_fractions", "mass_ratios"):
        fp[k] = list(fp[k])
    for k in ("ell", "tau", "mbar", "K", "prec"):
        fp.pop(k, None)
    return json.loads(json.dumps(fp, default=float))


if __name__ == "__main__":
    cases = json.loads((RES / "unresolved_cases.json").read_text())
    want = set()
    for c in cases:
        if c["kind"] == "tstar_coincidence_with_sofia_not_confirmed" and c["dtstar_rel"] < CAND_MAX:
            want.add(c["record"])
            want.add(c["sofia_record"])
    subsets = {}
    for rid in want:
        if rid.startswith("hristov-"):
            subsets.setdefault(("hristov", rid.split("-")[1]), set()).add(rid)
        else:
            src, sub = rid.split(":")[:2]
            subsets.setdefault((src, sub), set()).add(rid)
    items = []
    for (src, sub), ids in sorted(subsets.items()):
        for r in catalog.load(src, sub):
            if r["id"] in ids:
                v = cn.identity_view(r)
                it = cn.fingerprint_item(v)
                try:
                    it["strings"] = state_strings(v)
                except Exception:  # noqa: BLE001
                    it["strings"] = None
                items.append(it)
    print(len(items), "records to fingerprint", flush=True)
    info = jobs.run(job, items, RES / "fp" / "zz_candidates.jsonl", workers=4, chunksize=1, log_every=10)
    print(info)

    # ---- extended sub-period search (T/k up to k = 60) for records whose first pass found a
    #      multiplicity of 7 or more (twice it would exceed the first-pass limit of 12) or no
    #      amplitude above 1e-6 in harmonics 1..8 (the pattern of a multiplicity above 8)
    ext = []
    for path in sorted((RES / "fp").glob("liliao_*.jsonl")):
        src, sub = path.stem.split("__")
        ids = set()
        for line in path.open():
            d = json.loads(line)
            if d.get("amps") is None:
                continue
            amax = max(max(row) for row in d["amps"])
            if d.get("prim_mult", 1) >= 7 or (amax < 1e-6 and not d.get("relative_equilibrium")):
                ids.add(d["id"])
        if ids:
            for r in catalog.load(src, sub):
                if r["id"] in ids:
                    it = cn.fingerprint_item(cn.identity_view(r))
                    it["kmax"] = 60
                    ext.append(it)
    print(len(ext), "records for the extended sub-period search", flush=True)
    info = jobs.run(job_ext, ext, RES / "fp" / "zy_extended_subperiod.jsonl", workers=4, chunksize=4, log_every=200)
    print(info)

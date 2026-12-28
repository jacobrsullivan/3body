"""Step 5 (optional check): are the "twin" pairs real, or an artefact of double precision?

Run from the investigation root:
    .env/bin/python experiments/012_canonical/05_twin_check_multiprecision.py
Recomputes, in 128-bit arithmetic from the published decimal strings, the fingerprints of
  - the four pairs of the spatial catalogue that data/liliao_large/PROVENANCE.md names as copies
    of one orbit with conflicting source flags (three duplicate pairs, one multiple cover), and
  - Sofia figure-eight satellites 607 / 608 (T* equal to 50 digits, known to be two orbits) and
    603 / 604 (two starting states of one orbit), as controls.
Writes results/012_canonical/twin_check_multiprecision.json.
Flow and quadratures only; no stability field is read, no variational equation is integrated.
Workers: 4.
"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from rfi import canonical as cn  # noqa: E402
from rfi import catalog, jobs  # noqa: E402

RES = ROOT / "results" / "012_canonical"
PAIRS = [
    ("liliao_large:spatial10059:O221_m3=0.4", "liliao_large:spatial10059:O191_m3=0.4"),
    ("liliao_large:spatial10059:O287_m3=0.4", "liliao_large:spatial10059:O314_m3=0.4"),
    ("liliao_large:spatial10059:O45_m3=1.8", "liliao_large:spatial10059:O61_m3=1.8"),
    ("liliao_large:spatial10059:O401_m3=0.9", "liliao_large:spatial10059:O35_m3=0.9"),
    ("hristov-fig8sat821-0607", "hristov-fig8sat821-0608"),
    ("hristov-fig8sat821-0603", "hristov-fig8sat821-0604"),
]


def spatial_state(ic, num):
    """Centre-of-mass state of a spatial10059 record from its starting-state strings
    (convention spatial_isosceles_z0_vx_vy_vz of data/liliao_large/PROVENANCE.md).  Written
    here so that the lock-box loader module is not imported directly."""
    m = [num(ic["m1"]), num(ic["m2"]), num(ic["m3"])]
    z0, vx, vy, vz = num(ic["z0"]), num(ic["vx"]), num(ic["vy"]), num(ic["vz"])
    zero, one = num("0"), num("1")
    q = [[-one, zero, zero], [one, zero, zero], [zero, zero, z0]]
    v = [[vx, vy, vz], [vx, vy, -vz], [-(m[0] + m[1]) * vx / m[2], -(m[0] + m[1]) * vy / m[2], zero]]
    mt = m[0] + m[1] + m[2]
    for k in range(3):
        c = (m[0] * q[0][k] + m[1] * q[1][k] + m[2] * q[2][k]) / mt
        for i in range(3):
            q[i][k] = q[i][k] - c
    return m, q, v, num(ic["T"])


def job(item):
    try:
        fp = cn.fingerprint(item["m"], item["q"], item["v"], item["T"], prec=128, max_steps=200000)
    except Exception as exc:  # noqa: BLE001
        return {"id": item["id"], "ok": False, "error": repr(exc)[:300]}
    fp["id"] = item["id"]
    fp.pop("sub", None)
    return json.loads(json.dumps(fp, default=float))


if __name__ == "__main__":
    from decimal import Decimal, getcontext
    getcontext().prec = 200
    want = {x for p in PAIRS for x in p}
    items = []
    for r in catalog.load("liliao_large", "spatial10059"):
        if r["id"] in want:
            v = cn.identity_view(r)
            m, q, vel, T = spatial_state(v["ic_strings"], Decimal)
            items.append({"id": v["id"], "m": [str(x) for x in m], "q": [[str(x) for x in row] for row in q],
                          "v": [[str(x) for x in row] for row in vel], "T": str(T)})
    for r in catalog.load("hristov", "fig8sat821"):
        if r["id"] in want:
            ic = cn.identity_view(r)["ic_strings"]
            a, b = Decimal(ic["vx"]), Decimal(ic["vy"])
            items.append({"id": r["id"], "m": ["1", "1", "1"], "q": [["-1", "0"], ["1", "0"], ["0", "0"]],
                          "v": [[str(a), str(b)], [str(a), str(b)], [str(-2 * a), str(-2 * b)]], "T": ic["T"]})
    out_path = RES / "twin_check_mp.jsonl"
    print(jobs.run(job, items, out_path, workers=4, chunksize=1, log_every=1), flush=True)
    fps = {d["id"]: d for d in jobs.read(out_path)}
    res = []
    for a, b in PAIRS:
        fa, fb = fps.get(a, {}), fps.get(b, {})
        if not (fa.get("ok") and fb.get("ok")):
            res.append({"a": a, "b": b, "done": False})
            continue
        for f in (fa, fb):
            cn.attach_masses(f, [float(x) for x in next(i["m"] for i in items if i["id"] == f["id"])])
        res.append({"a": a, "b": b, "done": True, "closure": [fa["closure"], fb["closure"]],
                    "prim_mult": [fa["prim_mult"], fb["prim_mult"]],
                    "dtstar_prim_rel": abs(fa["tstar_prim"] - fb["tstar_prim"]) / fa["tstar_prim"],
                    "fp_dist": cn.fp_distance(fa, fb), "fp_dist_no_extrema": cn.fp_distance(fa, fb, False),
                    "ext_a": fa["ext"], "ext_b": fb["ext"]})
    (RES / "twin_check_multiprecision.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))

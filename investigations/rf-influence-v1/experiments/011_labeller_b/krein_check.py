"""Diagnostic: Krein signatures of orbits whose margin is set by the discriminant term.

    .env/bin/python experiments/011_labeller_b/krein_check.py

When both multiplier pairs are on the unit circle and the two indices nearly coincide, the
discriminant term D / 4 of the margin is small.  A collision of two pairs can leave the unit
circle only if their Krein signatures are opposite (Krein's theorem; recalled, not re-read).
For an eigenvector v of the reduced map with multiplier exp(i phi), 0 < phi < pi, the signature
is the sign of  i conj(v)^T J4 v.  This script recomputes the reduced map in double precision
for the benchmark and roadmap_case1 orbits with active term "disc" and prints the signatures
of the two pairs.  Eigenvectors are used here only for this diagnostic, never for the label.
Output: results/011_labeller_b/krein_check.json
"""
import json
import math

import numpy as np

from common import OUT, read_jsonl

J4 = np.array([[0, 0, 1, 0], [0, 0, 0, 1], [-1, 0, 0, 0], [0, -1, 0, 0]], float)


def signatures(rec):
    from rfi_b import dp853, jacobi, reduce
    m = [float(x) for x in rec["masses"]]
    c = jacobi.constants(m)
    z0 = jacobi.to_jacobi(m, rec["q0"], rec["v0"])
    th = float(rec.get("relative_rotation") or 0.0)
    zT, Phi, _ = dp853.propagate(m, z0, float(rec["period"]), rtol=3e-14, atol=1e-15)
    M8 = reduce.transpose([jacobi.rotate(col, math.cos(th), -math.sin(th)) for col in reduce.transpose(Phi)])
    G, _, _, _ = reduce.flag_frame(jacobi.X_H(c, z0), jacobi.X_L(z0))
    M4 = np.array(reduce.reduced_map(M8, G))
    w, V = np.linalg.eig(M4)
    out = []
    for k in range(4):
        if w[k].imag > 0:
            v = V[:, k]
            out.append({"angle_turns": float(np.angle(w[k]) / (2 * math.pi)), "modulus": float(abs(w[k])),
                        "krein": int(np.sign((1j * np.conj(v) @ J4 @ v).real))})
    return sorted(out, key=lambda d: d["angle_turns"])


if __name__ == "__main__":
    from rfi import catalog
    todo = []
    bench = {r["id"]: r for r in catalog.load("benchmarks")}
    for r in read_jsonl(OUT / "bench.jsonl"):
        if r["verdict"] == "stable" and r["active_term"] == "disc":
            todo.append(("bench", bench[r["id"]], r))
    c1 = {r["id"]: r for r in catalog.load("liliao_large", "roadmap_case1")}
    for r in read_jsonl(OUT / "case1.jsonl"):
        if r["verdict"] == "stable" and r["active_term"] == "disc":
            todo.append(("case1", c1[r["id"]], r))
    res = []
    for src, rec, lab in todo:
        s = signatures(rec)
        res.append({"set": src, "id": rec["id"], "margin_B": lab["margin"], "s1": lab["s1"], "s2": lab["s2"], "sD": lab["sD"],
                    "pairs": s, "same_signature": len(s) == 2 and s[0]["krein"] == s[1]["krein"]})
    (OUT / "krein_check.json").write_text(json.dumps(res, indent=1))
    import collections
    print(collections.Counter((r["set"], "same" if r["same_signature"] else "opposite/other") for r in res))
    for r in res[:8]:
        print(r["id"], r["margin_B"], [(round(p["angle_turns"], 6), p["krein"]) for p in r["pairs"]])

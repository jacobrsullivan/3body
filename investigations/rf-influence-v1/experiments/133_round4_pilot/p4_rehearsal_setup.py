"""Round 4, experiment 133: write rehearsal_dev_selection.json, the development stand-in family
of the rehearsal. REHEARSAL ON DEVELOPMENT ORBITS: every orbit named here is a development orbit
of rounds 1 to 3, read from a stored preparation file of an earlier experiment (read-only). No
orbit of a round-4 family is touched; an id that begins with r4 is refused.

The orbits (fixed here by id; chosen for their kind, with no outcome of this folder in view):
    group "plain", gate orbit   liliao_large:roadmap_case2:12.5000_7.9000   replication set R4 of round 2; a catalogue
                                orbit of the roadmap family in which the inner pair makes three revolutions per
                                period (n of label B = 48)
    group "edge", gate orbit    lag113-D033    elliptic Lagrange orbit of experiment 113 (one revolution; n = 16)
    group "plain"               liliao_large:roadmap_case1:0.6200_1.9100    replication set R3 (1.94 revolutions; n = 32)
    group "edge"                hier116-D000   retrograde hierarchical orbit of experiment 116 (0.73 revolutions; n = 16)
    group "unstable"            lag113-D000    linearly unstable elliptic Lagrange orbit of experiment 113

"Revolutions per period" of a development orbit: the largest absolute turning number, over the
three pairs, of the line between the two bodies of the pair during one period (inertial frame),
rounded to six decimals. For the pilot orbits of N1 the number is read from the record
(given.build.revolutions_per_period) and nothing is computed here.

Run from the campaign folder:  .env/bin/python -B experiments/133_round4_pilot/p4_rehearsal_setup.py
"""
from __future__ import annotations

import numpy as np

import p4_lib as PL

ORBITS = (
    ("liliao_large:roadmap_case2:12.5000_7.9000", "results/090_replication/R4/prep.jsonl", "plain"),
    ("lag113-D033", "results/113_lagrange_dev/dev_prep.jsonl", "edge"),
    ("liliao_large:roadmap_case1:0.6200_1.9100", "results/090_replication/R3/prep.jsonl", "plain"),
    ("hier116-D000", "results/116_hier_dev/dev_prep.jsonl", "edge"),
    ("lag113-D000", "results/113_lagrange_dev/dev_prep.jsonl", "unstable"),
)


def revolutions(orb, n=8192):
    """Largest absolute turning number of a pair over one period (inertial frame)."""
    from rfi import neighbourhood as nb
    ta = nb.tangent_integrator(2, 1e-18, 0)
    nb._set(ta, orb["masses"], 0.0, np.asarray(orb["state0"]), np.zeros(12), 0)
    _, _, arr, _ = nb._grid(ta, orb["period"] * np.arange(n + 1) / n, 0)
    q = arr[:, :6].reshape(-1, 3, 2)
    turns = []
    for i, j in nb.PAIRS:
        d = q[:, j] - q[:, i]
        ang = np.unwrap(np.arctan2(d[:, 1], d[:, 0]))
        turns.append(float((ang[-1] - ang[0]) / (2.0 * np.pi)))
    return round(max(abs(t) for t in turns), 6), turns


def main():
    PL.refuse_r4_in_rehearsal([o[0] for o in ORBITS])
    out = {"what_this_is": PL.REHEARSAL_WORDS + ": the development stand-in family of experiment 133. No orbit of a "
                           "round-4 family. Written by p4_rehearsal_setup.py.",
           "orbits": []}
    for oid, prep_file, group in ORBITS:
        row = {r["id"]: r for r in PL.read_jsonl(PL.ROOT / prep_file) if r.get("status") == "ok"}[oid]
        if int(row["work"]["dim"]) != 2:
            raise SystemExit(f"{oid} is not planar")
        r, turns = revolutions(row["orb"])
        out["orbits"].append({"id": oid, "prep_file": prep_file, "group": group, "revolutions_per_period": r,
                              "turning_numbers_of_the_three_pairs": turns, "n_of_label_b": PL.samples_b(r)})
        print(oid, group, r, PL.samples_b(r))
    PL.write_json(PL.REHEARSAL_SELECTION, out)
    print("written:", PL.REHEARSAL_SELECTION)


if __name__ == "__main__":
    main()

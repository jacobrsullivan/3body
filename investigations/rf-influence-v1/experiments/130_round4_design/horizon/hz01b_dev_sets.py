"""Experiment 130, scout "horizon", step 1b: the horizon measurements made in development before
the round-3 freeze, collected in one table. No integration.

DEVELOPMENT PHASE of round 4. Exploratory. Sources (all development or pilot orbits; none is a
round-3 test orbit):
    results/113_lagrange_dev/dev_horizon.json            12 Lagrange development orbits, 32 neighbours
    results/116_hier_dev/dev_horizon.json                 8 retrograde hierarchical development orbits, 32 neighbours
    results/111_lagrange_rehearsal/pilot_horizon.json     7 Lagrange pilot orbits, 16 neighbours
    results/114_unseen_family/pilot_horizon.json          5 retrograde hierarchical pilot orbits, 16 neighbours
    results/114_unseen_family/prograde/pilot_horizon.json 5 prograde hierarchical pilot orbits, 16 neighbours
and the neighbour records beside each (…_horizon_neighbours.jsonl), each read at 2,000, 4,000 and
8,000 periods on the same neighbours. The radii are those stored by the experiments; the label
changes are counted here from the stored records (label v2: field `label_v2` where the record
stores it, otherwise label_v2.label with the stored linear excursion).

Run:  .env/bin/python -B experiments/130_round4_design/horizon/hz01b_dev_sets.py
Writes results/130_round4_design/horizon/inhand_dev_sets.json and inhand_dev_sets.md.
"""
from __future__ import annotations

import collections
import json

import hz_lib as H

SOURCES = (
    ("Lagrange development orbits (experiment 113)", "results/113_lagrange_dev/dev_horizon", 32),
    ("retrograde hierarchical development orbits (experiment 116)", "results/116_hier_dev/dev_horizon", 32),
    ("Lagrange pilot orbits (experiment 111)", "results/111_lagrange_rehearsal/pilot_horizon", 16),
    ("retrograde hierarchical pilot orbits (experiment 114)", "results/114_unseen_family/pilot_horizon", 16),
    ("prograde hierarchical pilot orbits (experiment 114)", "results/114_unseen_family/prograde/pilot_horizon", 16),
)


def lab(rec, hz):
    if rec.get("label_v2"):
        return rec["label_v2"][str(hz)]
    return H.V2.label(rec, hz, None)


def main():
    print(H.BANNER)
    out = {"status": H.BANNER, "sources": {}}
    md = ["# Horizon measurements made in development before the round-3 freeze (hz01b_dev_sets.py)", "", H.BANNER, "",
          "dlog = log10(rho_50 at the later horizon / rho_50 at the earlier one), same neighbours at every horizon; only orbits with both radii inside the rungs that were run.", "",
          "| Source | Neighbours per rung | Step | Orbits | Smaller | Equal | Larger | Median dlog | Mean dlog | Most negative | Most positive |",
          "|---|---|---|---|---|---|---|---|---|---|---|"]
    md2 = ["", "Neighbours that change label per doubling (all rungs that were run):", "",
           "| Source | Step | Neighbours | Regular at the first horizon | Lost | Gained | Lost / regular |", "|---|---|---|---|---|---|---|"]
    for name, stem, n_nb in SOURCES:
        d = json.loads((H.ROOT / (stem + ".json")).read_text())
        res = {"n_orbits": len(d["orbits"]), "n_neighbours_per_rung": n_nb}
        for ha, hb in ((2000, 4000), (4000, 8000), (2000, 8000)):
            vals = []
            for o in d["orbits"]:
                if o.get(f"code_{ha}") == 0 and o.get(f"code_{hb}") == 0:
                    vals.append(H.dlog(o[f"rho50_{ha}"], o[f"rho50_{hb}"]))
            s = H.describe(vals)
            res[f"{ha}->{hb}"] = s
            md.append(f"| {name} | {n_nb} | {ha:,} to {hb:,} | {s['n']} | {s['n_negative']} | {s['n_zero']} | {s['n_positive']} | {s['median']:+.4f} | {s['mean']:+.4f} | {s['min']:+.4f} | {s['max']:+.4f} |")
        recs = [r for r in H.read_jsonl(H.ROOT / (stem + "_neighbours.jsonl")) if r.get("status") != "error"]
        for ha, hb in ((2000, 4000), (4000, 8000)):
            c = collections.Counter()
            for r in recs:
                a, b = lab(r, ha) == "regular_near", lab(r, hb) == "regular_near"
                c["n"] += 1
                c["regular_at_first"] += a
                c["lost"] += a and not b
                c["gained"] += (not a) and b
            res[f"flips {ha}->{hb}"] = dict(c)
            md2.append(f"| {name} | {ha:,} to {hb:,} | {c['n']} | {c['regular_at_first']} | {c['lost']} | {c['gained']} | {c['lost'] / max(1, c['regular_at_first']):.4f} |")
        res["largest_energy_error"] = max(float(r.get("energy_err", 0.0)) for r in recs)
        out["sources"][name] = res
    H.write_json(H.OUT / "inhand_dev_sets.json", out)
    (H.OUT / "inhand_dev_sets.md").write_text("\n".join(md + md2) + "\n")
    print("\n".join(md + md2))


if __name__ == "__main__":
    main()

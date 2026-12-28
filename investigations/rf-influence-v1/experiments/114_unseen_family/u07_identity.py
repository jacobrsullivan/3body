"""Experiment 114, step 7: has the design of the rule seen the family hier114 before?

DEVELOPMENT PHASE, BLIND. Reads DEVELOPMENT DATA only: the stored preparation rows of
replication set R3 (results/090_replication/R3/prep.jsonl; catalogue family
liliao_large/roadmap_case1, development tier: 64 rows, the 48 measured orbits of R3, which are
among the 441 development orbits of experiment 104, and 16 more that experiment 090 prepared
while walking its list) and, for a description of the other catalogue family, the 64 rows of R4
(roadmap_case2; 48 measured and 16 more). The reserved candidate lists of round 3 are not read;
by their own rule they exclude every record named in an earlier result file
(experiments/102_round3_sets/README.md; experiments/110_round3_test/r3_sets.py), so none of
these rows is a reserved orbit. No prediction of a radius is read or computed.

Question 1 (R3). Every record of roadmap_case1 is three circuits of a shorter orbit (LOGBOOK.md
entry 14). For each R3 record: integrate the stored reference state over one third of its period;
find the close pair and the turning angles of the pair and of the third body; build the member
of hier114 with the same masses and the same rotation angle (mirror image); compare, between the
shorter orbit of the record and that member, three quantities that do not depend on scale,
orientation or starting phase: the scale-free period, the smallest pair distance over the
largest (d_min / r_max), and the two stability angles (the record's angles omega relate to those
of the shorter orbit by omega = 3 omega' - (2, 1), LOGBOOK.md entry 14).

Question 2 (R4). The same geometry over one full period of each R4 record (no member is built).

Run from the campaign folder (about 20 seconds, one process; family hier114 only):
    .env/bin/python -B experiments/114_unseen_family/u07_identity.py
Writes results/114_unseen_family/identity_roadmap.json.
"""
from __future__ import annotations

import math

import u_lib as U
from u_lib import dyn, np, uf


def geometry(orb, frac, pair=None):
    """Close pair (smallest mean distance unless given), outer body, turning angles of the pair
    and of the outer body about the pair's centre of mass over frac x period, distance ranges."""
    m = np.array(orb["masses"], dtype=float)
    T = orb["period"] * frac
    arr = np.asarray(dyn.propagate(np.array(orb["state0"], dtype=float), list(m), T, 2, grid=np.linspace(0.0, T, 513)))
    q = arr[:, :6].reshape(-1, 3, 2)
    pairs = [(0, 1), (0, 2), (1, 2)]
    if pair is None:
        pair = pairs[int(np.argmin([np.linalg.norm(q[:, a] - q[:, b], axis=1).mean() for a, b in pairs]))]
    a, b = pair
    if m[a] < m[b]:
        a, b = b, a
    c = 3 - a - b
    r_in = q[:, a] - q[:, b]
    r_out = q[:, c] - (m[a] * q[:, a] + m[b] * q[:, b]) / (m[a] + m[b])
    ai, ao = np.unwrap(np.arctan2(r_in[:, 1], r_in[:, 0])), np.unwrap(np.arctan2(r_out[:, 1], r_out[:, 0]))
    d_in, d_out = np.linalg.norm(r_in, axis=1), np.linalg.norm(r_out, axis=1)
    return {"inner_pair_bodies": [a + 1, b + 1], "outer_body": c + 1, "q_in": float(m[b] / m[a]), "q_out": float(m[c] / (m[a] + m[b])),
            "inner_turn": float(ai[-1] - ai[0]), "outer_turn": float(ao[-1] - ao[0]),
            "inner_distance_min_over_max": float(d_in.min() / d_in.max()),
            "min_outer_over_inner_distance": float((d_out / d_in).min())}


def main():
    if uf.SOURCE != "hier114":
        raise SystemExit("this step belongs to the family hier114 (do not set RFI114_FAMILY)")
    print(U.BANNER, flush=True)
    cfg, sha = U.frozen_config()
    rows = U.read_jsonl(U.ROOT / "results" / "090_replication" / "R3" / "prep.jsonl")
    out = []
    for i, r in enumerate(rows):
        orb, tw = r["orb"], r["twist"]
        th3 = (orb["relative_rotation"] + 2.0 * math.pi) / 3.0
        g = geometry(orb, 1.0 / 3.0)
        clo3 = float(dyn.closure_error(np.array(orb["state0"], dtype=float), orb["masses"], orb["period"] / 3.0, 2, th3))
        X = 2.0 * math.pi / abs(g["outer_turn"]) - 1.0
        om = tw.get("omega") or (tw.get("unreliable") or {}).get("omega")
        prim = sorted(min(w % 1.0, 1.0 - w % 1.0) for w in ((om[0] + 2.0) / 3.0, (om[1] + 1.0) / 3.0)) if om else None
        res = {"index_in_R3": i, "masses": orb["masses"], **g, "closure_at_one_third_of_the_period": clo3,
               "rotation_at_one_third": th3, "X_nominal": X,
               "retrograde": bool(g["inner_turn"] * g["outer_turn"] < 0),
               "in_region_box_of_hier114": bool(uf.REGION["q_in"][0] <= g["q_in"] <= uf.REGION["q_in"][1]
                                                and uf.REGION["q_out"][0] <= g["q_out"] <= uf.REGION["q_out"][1]),
               "record": {"scale_free_period_over_3": orb["scale_free_period"] / 3.0, "d_min_over_r_max": orb["d_min"] / orb["r_max"],
                          "angles_of_the_shorter_orbit_folded": prim}}
        rec, info = uf.try_record(g["q_in"], g["q_out"], X, rid="hier114-X-identity-%02d" % i)
        res["member_accepted"] = bool(rec is not None)
        if rec is not None:
            p = U.prepare_blind(rec, cfg)
            om_m = U.angles_of(p)
            res["member"] = {"scale_free_period": p["orb"]["scale_free_period"], "d_min_over_r_max": p["orb"]["d_min"] / p["orb"]["r_max"],
                             "angles": om_m, "verdict": p["label_record"]["verdict"]}
            res["difference"] = {"scale_free_period_relative": p["orb"]["scale_free_period"] / res["record"]["scale_free_period_over_3"] - 1.0,
                                 "d_min_over_r_max": res["member"]["d_min_over_r_max"] - res["record"]["d_min_over_r_max"],
                                 "angles": [om_m[j] - prim[j] for j in range(2)] if (prim and om_m) else None}
        out.append(res)
    ok = [r for r in out if r.get("difference")]
    dT = [abs(r["difference"]["scale_free_period_relative"]) for r in ok]
    dD = [abs(r["difference"]["d_min_over_r_max"]) for r in ok]
    dA = [max(abs(x) for x in r["difference"]["angles"]) for r in ok if r["difference"]["angles"]]
    # the other catalogue family (description only)
    rows4 = U.read_jsonl(U.ROOT / "results" / "090_replication" / "R4" / "prep.jsonl")
    r4 = []
    for r in rows4:
        g = geometry(r["orb"], 1.0)
        g["masses"] = r["orb"]["masses"]
        g["inner_turn_in_turns"], g["outer_turn_in_turns"] = g["inner_turn"] / (2 * math.pi), g["outer_turn"] / (2 * math.pi)
        r4.append(g)
    summary = {
        "status": U.BANNER, "frozen_config_sha256": sha,
        "R3": {"records": len(out), "close_pair_is_bodies_2_and_3": sum(r["inner_pair_bodies"] in ([2, 3], [3, 2]) for r in out),
               "retrograde": sum(r["retrograde"] for r in out),
               "closure_at_one_third_of_the_period_max": max(r["closure_at_one_third_of_the_period"] for r in out),
               "X_nominal_range": [min(r["X_nominal"] for r in out), max(r["X_nominal"] for r in out)],
               "q_in_range": [min(r["q_in"] for r in out), max(r["q_in"] for r in out)],
               "q_out_range": [min(r["q_out"] for r in out), max(r["q_out"] for r in out)],
               "records_with_mass_ratios_inside_the_region_box_of_hier114": sum(r["in_region_box_of_hier114"] for r in out),
               "member_built_and_accepted": sum(r["member_accepted"] for r in out),
               "compared": len(ok),
               "largest_relative_difference_of_the_scale_free_period": max(dT) if dT else None,
               "largest_difference_of_d_min_over_r_max": max(dD) if dD else None,
               "largest_difference_of_a_stability_angle": max(dA) if dA else None,
               "compared_with_angles": len(dA)},
        "R4": {"records": len(r4), "close_pair_is_bodies_2_and_3": sum(g["inner_pair_bodies"] in ([2, 3], [3, 2]) for g in r4),
               "inner_turn_in_turns_range": [min(g["inner_turn_in_turns"] for g in r4), max(g["inner_turn_in_turns"] for g in r4)],
               "outer_turn_in_turns_range": [min(g["outer_turn_in_turns"] for g in r4), max(g["outer_turn_in_turns"] for g in r4)],
               "inner_distance_min_over_max_range": [min(g["inner_distance_min_over_max"] for g in r4), max(g["inner_distance_min_over_max"] for g in r4)],
               "min_outer_over_inner_distance_range": [min(g["min_outer_over_inner_distance"] for g in r4), max(g["min_outer_over_inner_distance"] for g in r4)]},
        "R3_rows": out, "R4_rows": r4}
    U.write_json(U.OUT / "identity_roadmap.json", summary)
    s = summary["R3"]
    print("R3: %d records; close pair = bodies 2 and 3 for %d; retrograde %d; closure at T/3 at most %.1e; nominal X from %.6f to %.6f" % (
        s["records"], s["close_pair_is_bodies_2_and_3"], s["retrograde"], s["closure_at_one_third_of_the_period_max"], *s["X_nominal_range"]))
    print("    member of hier114 built for %d; largest differences: scale-free period %.1e (relative), d_min / r_max %.1e, stability angle %.1e (%d with angles)" % (
        s["member_built_and_accepted"], s["largest_relative_difference_of_the_scale_free_period"], s["largest_difference_of_d_min_over_r_max"],
        s["largest_difference_of_a_stability_angle"], s["compared_with_angles"]))
    print("    mass ratios inside the region box of hier114: %d of %d" % (s["records_with_mass_ratios_inside_the_region_box_of_hier114"], s["records"]))
    s = summary["R4"]
    print("R4: %d records; close pair = bodies 2 and 3 for %d; per period the pair turns %.4f to %.4f turns and the third body %.4f to %.4f; "
          "smallest over largest pair separation %.2f to %.2f" % (s["records"], s["close_pair_is_bodies_2_and_3"], *s["inner_turn_in_turns_range"],
                                                                  *s["outer_turn_in_turns_range"], *s["inner_distance_min_over_max_range"]))


if __name__ == "__main__":
    main()

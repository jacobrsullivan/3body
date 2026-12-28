"""Round 4, simulation S7: the counted in-scope candidates of every list against 1.5 times its quota.

STATUS: DEVELOPMENT PHASE of round 4 (27 December 2026); written by an AI research agent (task
label `simulations`). It reads ONE file, results/131_round4_families/counts.json: counts of
candidates by stored label and scope flag. It reads no list file, no label file, no orbit, no
pilot outcome; no radius of any kind exists in that file or is formed here.

PREPILOT_LOCK_ROUND4.md, section 11, row S7: "Counted in-scope candidates of every list against
1.5 times its quota (in place of a simulated walk, since E25-8 allows the count) | lists | that
the lists are long enough | `generators` lengthens a short list from the same stream".

The comparison is made on whole numbers: a list is long enough for a quota when
2 x (counted candidates of the group) >= 3 x quota. Deciding orbits: the in-scope candidates
(for N2: those that are not hierarchical). The quotas are those of counts.json (`quotas`);
for N1 and N3 the quota of 48 after a cut is also read. Pilot lists have no quota in counts.json;
their counts are printed against the 16 in-scope pilot orbits of lock section 8.

Run:  PYTHONDONTWRITEBYTECODE=1 .env/bin/python -B experiments/134_round4_sims/s7_list_lengths.py
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sims_common as C  # noqa: E402

COUNTS = C.ROOT / "results" / "131_round4_families" / "counts.json"
PILOT_IN_SCOPE = 16          # lock section 8: 16 in-scope pilot orbits per family
CAP = "in scope and hierarchical: a cap, not a quota (lock section 4.2: up to 16, never waited for)"


def long_enough(count, quota):
    return 2 * int(count) >= 3 * int(quota)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(C.OUT / "S7"))
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    c = json.loads(COUNTS.read_text())
    rows, short = [], []
    for name, L in c["lists"].items():
        s, kind = L["set"], L["list"]
        dec = int(L["deciding"])
        uns = int(L["linearly_unstable"])
        if kind == "test":
            q = c["quotas"][s]
            checks = [("deciding orbits", dec, int(q["deciding"]))]
            if s in ("N1", "N3"):
                checks.append(("deciding orbits, quota after a cut", dec, 48))
            checks.append(("linearly unstable orbits", uns, int(q["unstable"])))
            qw = int(c["walk_of_the_first_lock"][s]["unstable"])
            if qw != int(q["unstable"]):
                checks.append(("linearly unstable orbits, number that the walk takes", uns, qw))
            if "hierarchical" in q:
                checks.append((CAP, int(L["in_scope_hierarchical"]), int(q["hierarchical"])))
        else:
            checks = [("in-scope pilot orbits", dec, PILOT_IN_SCOPE)]
        for what, count, quota in checks:
            ok = long_enough(count, quota)
            rows.append({"list": name, "set": s, "kind": kind, "group": what, "candidates_in_list": int(L["n_candidates"]),
                         "counted": count, "quota": quota, "needed_1.5_times_quota": (3 * quota + 1) // 2,
                         "ratio": count / quota, "long_enough": ok,
                         "stored_flag_of_counts_json": (L.get("quota") or {}).get(
                             "deciding_long_enough" if what == "deciding orbits" else "unstable_long_enough" if what == "linearly unstable orbits" else "", None)})
            if not ok and what != CAP:
                short.append(f"{name}: {what} ({count} against {quota})")
    registered = [r for r in rows if r["kind"] == "test" and r["group"] != CAP]
    js = {"simulation": "S7", "source": "results/131_round4_families/counts.json", "sha256_source": C.sha(COUNTS),
          "rule": "long enough when 2 x counted >= 3 x quota", "rows": rows,
          "every_test_list_long_enough_for_its_deciding_and_linearly_unstable_quota": all(r["long_enough"] for r in registered),
          "short": short,
          "consequence": "`generators` lengthens a short list from the same stream (lock section 11, row S7); no list is short for a registered quota"
                         if all(r["long_enough"] for r in registered) else "a list is short: `generators` lengthens it from the same stream (lock section 11, row S7)"}
    (out / "s7_summary.json").write_text(json.dumps(js, indent=1) + "\n")
    md = ["# Simulation S7: counted candidates of every list against 1.5 times its quota", "",
          "Written by `experiments/134_round4_sims/s7_list_lengths.py` from `results/131_round4_families/counts.json` alone "
          "(counts by stored label and scope flag; no radius, no neighbour, no pilot outcome).", "",
          C.table(["List", "Group", "Candidates in the list", "Counted", "Quota", "Needed (1.5 times)", "Ratio", "Long enough"],
                  [[r["list"], r["group"], r["candidates_in_list"], r["counted"], r["quota"], r["needed_1.5_times_quota"], f"{r['ratio']:.2f}",
                    "yes" if r["long_enough"] else ("no; not a quota" if r["group"] == CAP else "NO")] for r in rows]), "",
          "Every test list is long enough for its deciding and its linearly unstable quota: **"
          + ("yes" if js["every_test_list_long_enough_for_its_deciding_and_linearly_unstable_quota"] else "NO") + "**. "
          + ("Short: " + "; ".join(short) + "." if short else "No list is short for a quota."),
          "", "The hierarchical members of N2 are taken when the walk meets them, up to 16, and are never waited for; the list holds 22 of them, "
          "fewer than 1.5 times 16. That number is a cap and no quota, so that the rule of row S7 does not read it; it is printed for the record.", ""]
    (out / "s7_tables.md").write_text("\n".join(md))
    sums = C.write_sums(out, ["s7_summary.json", "s7_tables.md"])
    print("\n".join(md))
    print(json.dumps(sums, indent=1))


if __name__ == "__main__":
    main()

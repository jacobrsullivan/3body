"""Round 4, experiment 131 (families): write LISTS_SHA256.txt, the SHA-256 of every list file,
every label file, every generator module and every other code file of this experiment, and of
the files of other experiments that the generators and the blind chain import.

Run from the campaign folder, with PYTHONDONTWRITEBYTECODE=1 exported:
    .env/bin/python -B experiments/131_round4_families/write_sha256.py
"""
from __future__ import annotations

import r4f_lib as F
import r4f_lists as L
from label_lists import labels_path

IMPORTED = ("experiments/111_lagrange_rehearsal/lagrange_family.py",
            "experiments/114_unseen_family/unseen_family_pro.py",
            "experiments/114_unseen_family/unseen_family.py",
            "experiments/114_unseen_family/u_lib.py",
            "experiments/080_lockbox/run_regular_test.py",
            "experiments/080_lockbox/config_lockbox.json",
            "experiments/100_label_repair/label_v2.py",
            "experiments/105_refine_geometry/g06_primitive.py",
            "experiments/106_refine_judge/candidates.py",
            "results/130_round4_design/families/all_orbits_with_stability_computed.csv",
            "results/132_round4_rule/standin_parameters.json")


def main():
    lines = ["# SHA-256 of the files of experiment 131 (round 4, families). Written by write_sha256.py.",
             "# " + F.BANNER,
             "#", "# candidate lists (records: the orbit only)"]
    rel = lambda p: str(p.relative_to(F.ROOT))  # noqa: E731
    for key, kind in L.all_lists():
        lines.append("%s  %s" % (F.sha256_file(L.list_path(key, kind)), rel(L.list_path(key, kind))))
    lines += ["#", "# labels and scope flags of the candidates whose record closes to 1e-12 after the frozen preparation, and the",
              "# closure of every built record before and after it (counted before the freeze: SELECTION_NOT_BLIND.md)"]
    for key, kind in L.all_lists():
        lines.append("%s  %s" % (F.sha256_file(labels_path(key, kind)), rel(labels_path(key, kind))))
    lines += ["#", "# generator modules, one per set"]
    for name in L.MODULES.values():
        p = F.HERE / (name + ".py")
        lines.append("%s  %s" % (F.sha256_file(p), rel(p)))
    lines += ["#", "# other code and texts of this experiment"]
    gen = {name + ".py" for name in L.MODULES.values()}
    for p in sorted(F.HERE.iterdir()):
        if p.is_file() and p.name not in gen and p.suffix in (".py", ".md"):
            lines.append("%s  %s" % (F.sha256_file(p), rel(p)))
    lines += ["#", "# counts, pilot selection by rule, exclusion check, rebuild check, check against the scout"]
    for name in ("counts.json", "COUNTS.md", "pilot_selection.json", "exclusions.json", "rebuild_check.json", "scout_reproduction.json",
                 "SELECTION_NOT_BLIND.md"):
        p = F.OUT / name
        if p.exists():
            lines.append("%s  %s" % (F.sha256_file(p), rel(p)))
    lines += ["#", "# files of other experiments that the generators, the blind chain and the exclusion check import or read",
              "# (never edited here)"]
    for name in IMPORTED:
        lines.append("%s  %s" % (F.sha256_file(F.ROOT / name), name))
    F.write_text(F.OUT / "LISTS_SHA256.txt", "\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()

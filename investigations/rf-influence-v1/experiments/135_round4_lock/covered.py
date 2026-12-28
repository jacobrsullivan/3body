"""Round 4, experiment 135: the files that the rebuilt pre-pilot lock covers, in groups.
Agent `lock-rebuild`, 27 December 2026 (from covered.py of the first lock, which had 77 files;
125 files for the lock of 14:23 GMT). Agent `lock-repair`, the same day: two more files, the
edits of the repair (template_edits_d.py, design_edits_d.py); 127 files. Agent `lock-final`, the
same day, for the lock built after LOGBOOK.md entry 27: two more files of the builder
(template_edits_e.py, design_edits_e.py) and the three input files of experiment 136, the only
files of that experiment which the lock covers; 132 files. Agent `lock-final-repair`, the same
day, for the repair after the adversarial check of the lock of 16:55 GMT: two more files of the
builder (template_edits_f.py, design_edits_f.py); 134 files. Agent `lock-g`, the same day, for
the rebuild after LOGBOOK.md entry 28: two more files of the builder (template_edits_g.py,
design_edits_g.py); 136 files."""
import pathlib, hashlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
E131, R131 = "experiments/131_round4_families/", "results/131_round4_families/"
E132, R132 = "experiments/132_round4_rule/", "results/132_round4_rule/"
E133 = "experiments/133_round4_pilot/"
E134, R134 = "experiments/134_round4_sims/", "results/134_round4_sims/"
E135 = "experiments/135_round4_lock/"
R136_INPUTS = "results/136_round4_second_code/inputs/"
GROUPS = [
 ("The design and its sources", ["notes/19_round4_design.md",
   "results/130_round4_design/design-transfer-first/DESIGN.md", "results/130_round4_design/design-best-rule/DESIGN.md",
   "results/130_round4_design/judge-sceptic/JUDGEMENT.md", "results/130_round4_design/judge-owner/JUDGEMENT.md",
   "results/130_round4_design/families/REPORT.md", "results/130_round4_design/rule/REPORT.md", "results/130_round4_design/horizon/REPORT.md",
   "results/130_round4_design/families/all_orbits_with_stability_computed.csv"]),
 ("The builder of this lock and its checks (experiment 135)", [E135 + n for n in
   ("README.md", "build_lock.py", "covered.py", "lock_template.md", "make_template.py", "lock_template_first_lock.md",
    "template_edits_a.py", "template_edits_b.py", "template_edits_c.py", "template_edits_d.py", "template_edits_e.py", "template_edits_f.py", "template_edits_g.py", "edit_lib.py", "edit_design_1b.py",
    "design_edits_a.py", "design_edits_b.py", "design_edits_c.py", "design_edits_d.py", "design_edits_e.py", "design_edits_f.py", "design_edits_g.py", "19_round4_design.before_second_pass.md",
    "indep_check.py", "indep_check.json", "consistency_checks.py")]),
 ("The rule: text, library, its checks, its measurements on development orbits and stand-ins",
  [E132 + n for n in ("RULE_TEXT_ROUND4.md", "r4_rule.py", "test_r4_rule.py", "README.md", "SHA256.txt")] +
  [R132 + n for n in ("dev_per_orbit.csv", "dev_tables.md", "dev_tolerance_tables.md", "continuity_tables.md", "standin_prep.jsonl",
                      "standin_parameters.json", "standin_tables.md", "standin_vs_K_list.json")]),
 ("Generator modules, one per set", [E131 + n for n in
   ("fam_n1_horseshoe.py", "fam_n2_quasisatellite.py", "fam_n3_resonant.py", "fam_k_lagrange.py", "fam_u4_prograde.py")]),
 ("The N2 hierarchy rule", [E131 + "N2_HIERARCHY_RULE.md", E131 + "n2_hierarchy.py"]),
 ("Other code and texts of the list builder", [E131 + n for n in
   ("r4f_lib.py", "r4f_kepler.py", "r4f_shoot.py", "r4f_lists.py", "build_lists.py", "label_lists.py", "counts.py", "check_exclusions.py",
    "check_against_scout.py", "rebuild_check.py", "write_sha256.py", "test_r4_families.py", "README.md")]),
 ("Candidate lists (records: the orbit only)", [R131 + "lists/%s_records.json" % n for n in
   ("N1_test", "N2_test", "N3_test", "K_test", "U4_test", "N1_pilot", "N2_pilot", "N3_pilot")]),
 ("Labels and scope flags of the candidates, with closure after the frozen preparation", [R131 + "labels/%s_labels.jsonl" % n for n in
   ("N1_test", "N2_test", "N3_test", "K_test", "U4_test", "N1_pilot", "N2_pilot", "N3_pilot")]),
 ("Counts, pilot selection, checks of the lists", [R131 + n for n in
   ("counts.json", "COUNTS.md", "pilot_selection.json", "exclusions.json", "rebuild_check.json", "scout_reproduction.json",
    "SELECTION_NOT_BLIND.md", "LISTS_SHA256.txt")]),
 ("The pilot code (experiment 133)", [E133 + n for n in
   ("p4_lib.py", "p4_worker.py", "p4_run.py", "p4_gate.py", "p4_ladder.py", "p4_cost.py", "p4_predict_dryrun.py", "p4_identity_check.py",
    "p4_rehearsal_setup.py", "rehearsal_dev_selection.json", "rehearsal_dev.sh", "test_p4_pilot.py", "write_sha256.py", "SHA256.txt", "README.md")]),
 ("The statistical reading and simulation S9 (experiment 134)",
  [E134 + "s9_w_development.py", E134 + "stat_review_cases.py"] +
  [R134 + "stat_review/" + n for n in ("REPORT.md", "cases.md", "cases.json")] +
  [R134 + "S9_W_development/" + n for n in ("REPORT.md", "s9_tables.md", "s9_orbits.csv", "s9_summary.json")]),
 ("The input files of the second code (experiment 136; nothing else of that experiment is covered: the second code and its comparison are fixed by the freeze manifest)",
  [R136_INPUTS + n for n in ("README.md", "dev_prep.jsonl", "standin_prep.jsonl")]),
 ("Files of rounds 1 to 3 that the generators, the blind chain, the pilot code and this lock read (never edited)",
  ["experiments/111_lagrange_rehearsal/lagrange_family.py", "experiments/114_unseen_family/unseen_family_pro.py",
   "experiments/114_unseen_family/unseen_family.py", "experiments/114_unseen_family/u_lib.py", "experiments/080_lockbox/run_regular_test.py",
   "experiments/080_lockbox/config_lockbox.json", "experiments/100_label_repair/label_v2.py", "experiments/105_refine_geometry/g06_primitive.py",
   "experiments/106_refine_judge/candidates.py", "src/rfi/neighbourhood.py", "src/rfi/jobs.py", "experiments/110_round3_test/r3_workers.py",
   "experiments/110_round3_test/r3_lib.py", "experiments/110_round3_test/r3_predict.py",
   "PROTOCOL_ROUND3.md", "ROUND3_FREEZE_MANIFEST.txt", "experiments/080_lockbox/FREEZE_MANIFEST.txt"]),
]
def sha(p): return hashlib.sha256((ROOT / p).read_bytes()).hexdigest()
def all_files():
    out = []
    for _, fs in GROUPS: out += fs
    assert len(out) == len(set(out)), "duplicate"
    return out
if __name__ == "__main__":
    fs = all_files(); print(len(fs))
    for f in fs: print(sha(f), f)

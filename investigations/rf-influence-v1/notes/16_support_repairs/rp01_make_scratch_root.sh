#!/bin/sh
# DEVELOPMENT PHASE (26 December 2026). Support script of notes/16_prefreeze_repairs.md.
# Builds a throw-away clone of the campaign folder in a scratch folder: the two experiment
# folders 110_round3_test and 112_round3_stats, the protocol, results/110_round3_test/sets and dev_checks are
# COPIED (so that a copy can be altered); everything else is a symbolic link to the campaign
# folder and is only read. No manifest is ever written into the clone, so the pipeline in the
# clone refuses every test orbit exactly as the campaign folder does.
#   usage: rp01_make_scratch_root.sh <campaign folder> <new scratch folder>
set -e
R="$1"; SR="$2"
[ -d "$R/experiments/110_round3_test" ] || { echo "not the campaign folder: $R"; exit 1; }
case "$SR" in "$R"*) echo "the clone must lie outside the campaign folder"; exit 1;; esac
rm -rf "$SR"; mkdir -p "$SR/experiments" "$SR/results/110_round3_test"
for f in src data env tests notes .env CHARTER.md LOGBOOK.md PROTOCOL.md REPORT.md REPORT_part_A.md REPORT_part_B.md REPORT_round3_status.md FOLDER_MANIFEST.sha256; do ln -s "$R/$f" "$SR/$f"; done
cp "$R/PROTOCOL_ROUND3.md" "$R/REPLICATION.md" "$R/pytest.ini" "$SR/"
for d in "$R"/experiments/*; do n=$(basename "$d"); case $n in 110_round3_test|112_round3_stats) cp -R "$d" "$SR/experiments/$n";; *) ln -s "$d" "$SR/experiments/$n";; esac; done
for d in "$R"/results/*; do n=$(basename "$d"); case $n in 110_round3_test) ;; registry.csv) cp "$d" "$SR/results/$n";; *) ln -s "$d" "$SR/results/$n";; esac; done
cp -R "$R/results/110_round3_test/sets" "$SR/results/110_round3_test/sets"
# dev_checks is copied too: one registered test writes a made-up manifest file into it and removes it again
cp -R "$R/results/110_round3_test/dev_checks" "$SR/results/110_round3_test/dev_checks"
for n in cost rehearsal_dev_v3 rehearsal_dev_v3_run1 rehearsal_dev_v2 rehearsal_dev; do [ -e "$R/results/110_round3_test/$n" ] && ln -s "$R/results/110_round3_test/$n" "$SR/results/110_round3_test/$n"; done
find "$SR/experiments/110_round3_test" "$SR/experiments/112_round3_stats" -name __pycache__ -prune -exec rm -rf {} \; 2>/dev/null || true
[ ! -e "$SR/ROUND3_FREEZE_MANIFEST.txt" ] && echo "clone ready (no manifest in it): $SR"

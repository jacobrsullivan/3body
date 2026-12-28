#!/bin/sh
# Multiprecision ladder for the selected sample (s01a_select.py), rung by rung, all subsets.
# Run from the investigation root:
#   sh experiments/010_label_audit/run_ladder_sample.sh [workers] [first rung] [last rung] [ids file]
# ids file: all.ids (wave 1, default) or wave2.ids, in results/010_label_audit/selection/
W=${1:-6}
FIRST=${2:-1}
LAST=${3:-5}
IDS=${4:-all.ids}
for RUNG in $(seq "$FIRST" "$LAST"); do
  .env/bin/python -u experiments/010_label_audit/s01_run_ladder.py "$RUNG" --workers "$W" \
      --ids-file results/010_label_audit/selection/"$IDS"
done

#!/bin/sh
# Multiprecision ladder for the targeted records (s01b_targeted.py); separate stage files (tag).
# Run from the investigation root:  sh experiments/010_label_audit/run_ladder_targeted.sh [workers] [last rung]
W=${1:-1}
LAST=${2:-5}
for RUNG in $(seq 1 "$LAST"); do
  .env/bin/python -u experiments/010_label_audit/s01_run_ladder.py "$RUNG" --workers "$W" \
      --ids-file results/010_label_audit/selection/targeted.ids --tag targeted
done

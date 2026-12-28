#!/usr/bin/env bash
# Experiment 082: run every script in order. From the investigation root:
#   bash experiments/082_opening1_recompute/run_all.sh
# One process at a time; about 1.5 minutes in all. Reads the opening-1 run folder, writes only to
# results/082_opening1_recompute/. Does not set RFI_UNSEAL_LOCKBOX and loads no catalogue.
set -euo pipefail
cd "$(dirname "$0")/../.."
export PYTHONDONTWRITEBYTECODE=1
PY=.env/bin/python
D=experiments/082_opening1_recompute
O=results/082_opening1_recompute
mkdir -p "$O"
nice -n 10 $PY $D/exact_bound.py            > "$O/exact_bound_selftest.log"
nice -n 10 $PY $D/recompute.py              > "$O/recompute_console.log"
nice -n 10 $PY $D/recompute_extras.py       > "$O/extras_console.log"
nice -n 10 $PY $D/check_sample_draw.py      > "$O/sample_draw_console.log"
nice -n 10 $PY $D/checks_exploratory.py     > "$O/exploratory_console.log"
nice -n 10 $PY $D/compare.py                | tee "$O/compare_console.log"

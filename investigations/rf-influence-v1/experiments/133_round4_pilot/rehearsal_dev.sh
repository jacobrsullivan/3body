#!/bin/sh
# Round 4, experiment 133: the rehearsal on development orbits, end to end.
# REHEARSAL ON DEVELOPMENT ORBITS: no orbit of a round-4 family is used; the lock guard is not
# applied (flag --rehearsal-dev, which refuses any orbit id that begins with r4).
# Run from the campaign folder:   sh experiments/133_round4_pilot/rehearsal_dev.sh [workers]
# Output: results/133_round4_pilot/rehearsal_dev/ (every file name says "rehearsal_on_development_orbits").
set -e
W=${1:-3}
export PYTHONDONTWRITEBYTECODE=1
PY=.env/bin/python
E=experiments/133_round4_pilot
$PY -B $E/p4_run.py gate --rehearsal-dev --workers $W
$PY -B $E/p4_gate.py --rehearsal-dev
$PY -B $E/p4_run.py pilot --family DEV --rehearsal-dev --workers $W
$PY -B $E/p4_gate.py --part b16 --rehearsal-dev
$PY -B $E/p4_ladder.py --rehearsal-dev
$PY -B $E/p4_cost.py --rehearsal-dev
$PY -B $E/p4_predict_dryrun.py --family DEV --rehearsal-dev --workers $W
$PY -B $E/p4_identity_check.py --workers $W

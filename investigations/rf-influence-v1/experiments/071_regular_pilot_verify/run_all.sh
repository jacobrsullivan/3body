#!/bin/sh
# Experiment 071: everything, from the investigation root:
#     sh experiments/071_regular_pilot_verify/run_all.sh
# At most 6 worker processes at any time (steps run one after the other). Every integration
# step is resumable: finished neighbours are skipped. To regenerate from nothing, delete
# results/071_regular_pilot_verify/ before starting.
set -e
PY=.env/bin/python
EXP=experiments/071_regular_pilot_verify
RES=results/071_regular_pilot_verify
mkdir -p $RES
$PY $EXP/02_sample_and_provenance.py > $RES/log_02.txt 2>&1        # 20 s, one process
$PY $EXP/01_stats_recompute.py       > $RES/log_01.txt 2>&1        # 1 to 2 min, one process
$PY $EXP/03_recompute_orbits.py      > $RES/log_03.txt 2>&1        # 5 min, 6 workers, 2,000 runs
$PY $EXP/04_long_horizon.py          > $RES/log_04.txt 2>&1        # 6 min, 6 workers, 448 runs
$PY $EXP/04b_long_horizon_y1.py 6    > $RES/log_04b.txt 2>&1       # 3 min, 6 workers, 128 runs
$PY $EXP/06_compare_recompute.py     > /dev/null                   # seconds
$PY $EXP/07_small_checks.py          > /dev/null                   # seconds
$PY $EXP/05_portability.py units benchmarks > $RES/log_05_benchmarks.txt 2>&1   # 30 s
$PY $EXP/05_portability.py equal695         > $RES/log_05_equal695.txt 2>&1     # 10 min

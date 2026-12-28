#!/bin/bash
# DEVELOPMENT PHASE. Red-team crash-and-resume test on the rehearsal set dev_L (development orbits;
# nothing here is a test result). The run is killed with SIGKILL (the main process and its worker
# processes) after each of the waiting times given as arguments; each time the same command is
# started again. 3 worker processes.
#
# Usage (from the campaign folder; about 5 minutes):
#     S=<a scratch folder> notes/14_support_code/rc04_crash_test.sh 9 75
# Before: write $S/config_crash.json, a copy of experiments/110_round3_test/config_rehearsal.json
# in which only "out_root" is changed to "results/110_round3_test/redteam_code_crash" (the pipeline
# accepts no run folder outside the campaign folder). Afterwards compare the run folder with the
# rehearsal on record (rc03_compare_runs.py) and delete it.
cd "$(dirname "$0")/../.." || exit 1
export PYTHONDONTWRITEBYTECODE=1; unset RFI_UNSEAL_LOCKBOX
S=${S:?give a scratch folder in the variable S}
PY=.env/bin/python; E=experiments/110_round3_test
OUT=results/110_round3_test/redteam_code_crash/dev_L
LOG=$S/crash_console.log
echo "DEVELOPMENT PHASE: crash-and-resume test, set dev_L, 3 workers" > $LOG
run() { nice -n 5 $PY $E/r3_run.py --config $S/config_crash.json --set dev_L --stage all --workers 3 >> $LOG 2>&1 & echo $!; }
killall_tree() { local p=$1; local kids=$(pgrep -P $p); kill -9 $p $kids 2>/dev/null; sleep 2; for k in $kids; do kill -9 $k 2>/dev/null; done; }
for wait_s in "$@"; do
  pid=$(run); echo "=== started pid $pid at $(date +%H:%M:%S); kill after $wait_s s" >> $LOG
  sleep $wait_s
  if kill -0 $pid 2>/dev/null; then
    echo "=== KILL -9 at $(date +%H:%M:%S); files: $(ls $OUT 2>/dev/null | tr '\n' ' '); neighbour lines: $(wc -l < $OUT/neighbours.jsonl 2>/dev/null)" >> $LOG
    killall_tree $pid
  else
    echo "=== already finished before the kill" >> $LOG
  fi
  sleep 3
done
echo "=== final run at $(date +%H:%M:%S)" >> $LOG
nice -n 5 $PY $E/r3_run.py --config $S/config_crash.json --set dev_L --stage all --workers 3 >> $LOG 2>&1
echo "=== final exit $? at $(date +%H:%M:%S)" >> $LOG

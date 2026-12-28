#!/bin/zsh
# DEVELOPMENT PHASE (26 December 2026, before the round-3 freeze). Nothing here is a test result.
# The DEVELOPMENT set that carries the name L (the rehearsal set dev_L: 7 candidates walked, 6 orbits
# measured, 2,496 neighbour jobs and 312 re-check jobs), run from an EMPTY folder with a given number
# of worker processes, through r3_run.main() with the config of phase "test" in a scratch mirror.
# Every stage of protocol 8.4 for one set: predict, neighbours, recheck, tables, analyse.
#   zsh worker_count.sh <mirror folder> <console log of step 1> <folder to keep the results> <workers> [<workers> ...]
cd "$1" || exit 9
. ../support/env.sh || exit 9
LOG1=$2; KEEP=$3; shift 3
TR=results/110_round3_test/test_run
seal() { grep "^SEAL of set $1 " $LOG1 | head -1 | sed 's/.*: //'; }
mkdir -p $KEEP
echo "DEVELOPMENT PHASE trial in a scratch mirror; M=$M"; date
n=0
for W in "$@"; do
  n=$((n+1))
  echo; echo "################ $W worker processes (run $n)"
  echo "load before: $(uptime | sed 's/.*load averages: //'); other processes above 50 % of a core: $(ps -Ao pcpu,command | awk '$1>50' | grep -vc prefreeze-testpath)"
  rm -rf $TR/L
  run /usr/bin/time -p $PY -B $E/trial_main.py --config $C --set L --stage predict --workers $W --manifest-sha256 $M | grep -v "^STAGE 1 DONE"
  echo "seal as logged in step 1 of the main trial (8 workers): $(seal L)"
  run /usr/bin/time -p $PY -B $E/trial_main.py --config $C --set L --stage neighbours --workers $W --seal $(seal L)
  run /usr/bin/time -p $PY -B $E/trial_main.py --config $C --set L --stage recheck --workers $W --seal $(seal L)
  run T --config $C --set L --stage tables --seal $(seal L)
  run T --config $C --set L --stage analyse --seal $(seal L)
  echo "load after: $(uptime | sed 's/.*load averages: //')"
  mkdir -p $KEEP/run${n}_w$W; rm -rf $KEEP/run${n}_w$W/L; cp -R $TR/L $KEEP/run${n}_w$W/L
done
rm -rf $TR/L; cp -R ../snapshot_after_predict/L $TR/L
date

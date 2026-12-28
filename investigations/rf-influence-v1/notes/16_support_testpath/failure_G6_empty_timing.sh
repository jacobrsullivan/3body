#!/bin/zsh
# DEVELOPMENT PHASE (26 December 2026, before the round-3 freeze). Nothing here is a test result.
# What follows a start of a neighbour stage in which NO job finished (trial G2d: the worker process of
# an early job ended and the pool was lost). That start writes a timing.csv without a header. This
# script starts the stage again, the fault gone, on the DEVELOPMENT set that carries the name C2.
#   zsh failure_G6_empty_timing.sh <mirror folder> <console log of step 1> [workers]
cd "$1" || exit 9
. ../support/env.sh || exit 9
LOG1=$2; W=${3:-8}
TR=results/110_round3_test/test_run
seal() { grep "^SEAL of set $1 " $LOG1 | head -1 | sed 's/.*: //'; }
echo "DEVELOPMENT PHASE trial in a scratch mirror; M=$M; workers $W"; date
rm -rf $TR/C2; cp -R $TR/../C2_after_fault_die_early $TR/C2; rm -f $TR/C2/orbit_table.csv $TR/C2/share_curves.csv $TR/C2/tables_meta.json
echo "state taken over from trial G2d: neighbours.jsonl $(wc -l < $TR/C2/neighbours.jsonl | tr -d ' ') records; timing.csv $(wc -c < $TR/C2/timing.csv | tr -d ' ') bytes: $(xxd -p $TR/C2/timing.csv)"
for n in 4 5; do
  echo; echo "# start $n of the stage neighbours, no fault"
  run T --config $C --set C2 --stage neighbours --workers $W --seal $(seal C2) 2>&1 | grep -v "^  File\|^    \|^ROUND 3"
  echo "-> neighbours.jsonl holds $(wc -l < $TR/C2/neighbours.jsonl | tr -d ' ') of 576 records; timing.csv $(wc -c < $TR/C2/timing.csv | tr -d ' ') bytes; lines in stages.jsonl for the stage neighbours: $(grep -c '"stage": "neighbours"' $TR/C2/stages.jsonl)"
done
echo; echo "# the stage recheck in the same folder"
run T --config $C --set C2 --stage recheck --workers $W --seal $(seal C2) 2>&1 | grep -v "^  File\|^    \|^ROUND 3"
echo "-> recheck_tol.jsonl holds $(wc -l < $TR/C2/recheck_tol.jsonl | tr -d ' ') of 72 records; lines in stages.jsonl for the stage recheck: $(grep -c '"stage": "recheck"' $TR/C2/stages.jsonl)"
echo; echo "# tables and analyse"
run T --config $C --set C2 --stage tables --seal $(seal C2) | cut -c1-200
run T --config $C --set C2 --stage analyse --seal $(seal C2) | grep "verdict"
for f in orbit_table.csv share_curves.csv; do cmp -s $TR/C2/$f ../final_test_run_mainX/C2/$f && echo "$f: byte-identical to the main trial" || echo "$f: DIFFERS from the main trial"; done
echo; echo "# the same after timing.csv is removed by hand"
rm $TR/C2/timing.csv
run T --config $C --set C2 --stage neighbours --workers $W --seal $(seal C2) | cut -c1-200
run T --config $C --set C2 --stage recheck --workers $W --seal $(seal C2) | cut -c1-200
mv $TR/C2 $TR/../C2_after_empty_timing; cp -R ../snapshot_after_predict/C2 $TR/C2
date

#!/bin/zsh
# DEVELOPMENT PHASE. Steps 1 to 4 of protocol 8.4 in the scratch mirror m2 (code after the last fixes), development orbits.
S=/private/tmp/claude-501/s/728465154207/scratchpad/prefreeze-fix
cd $S/m2 || exit 9
export PYTHONDONTWRITEBYTECODE=1; unset RFI_UNSEAL_LOCKBOX
PY=.env/bin/python; E=experiments/110_round3_test; C=$E/config_round3.json; W=5
M=$(shasum -a 256 ROUND3_FREEZE_MANIFEST.txt | cut -d' ' -f1)
run() { echo; echo "\$ $*"; "$@"; echo "[exit=$?]"; }
echo "DEVELOPMENT PHASE trial in a scratch mirror (the sets carry the names of the test sets and hold DEVELOPMENT orbits); workers $W; M=$M"; date
for s in A D C2 L H U; do $PY -B $E/trial_main.py --config $C --set $s --stage predict --workers $W --manifest-sha256 $M; echo "[exit=$?]"; done > $S/logs/m2_predict.log 2>&1
grep -c "exit=0" $S/logs/m2_predict.log
seal() { grep "^SEAL of set $1 " $S/logs/m2_predict.log | head -1 | sed 's/.*: //'; }
echo; echo "################ set L: the neighbour stage is killed after 30 s and resumed"
$PY -B $E/trial_main.py --config $C --set L --stage neighbours --workers $W --seal $(seal L) > $S/logs/m2_killed_start.log 2>&1 &
pid=$!; sleep 30; kids=$(pgrep -P $pid | tr '\n' ' '); kill -9 $pid ${=kids}; sleep 2
echo "killed; records written: $(wc -l < results/110_round3_test/test_run/L/neighbours.jsonl); end lines of the stage neighbours in stages.jsonl: $(grep -c '"stage": "neighbours"' results/110_round3_test/test_run/L/stages.jsonl)"
run $PY -B $E/trial_main.py --config $C --set L --stage tables --workers $W --seal $(seal L)
for s in L U D C2 A H; do
  echo; echo "################ set $s"
  run $PY -B $E/trial_main.py --config $C --set $s --stage neighbours --workers $W --seal $(seal $s)
  if [ $s = D ] || [ $s = U ]; then run $PY -B $E/trial_main.py --config $C --set $s --stage second --workers $W --seal $(seal $s); fi
  run $PY -B $E/trial_main.py --config $C --set $s --stage recheck --workers $W --seal $(seal $s)
  run $PY -B $E/trial_main.py --config $C --set $s --stage tables --workers $W --seal $(seal $s)
  run $PY -B $E/trial_main.py --config $C --set $s --stage analyse --workers $W --seal $(seal $s)
done
echo; echo "################ overall conclusion"
run $PY -B $E/r3_analyse.py --conclude --config $C
date; echo ALL-DONE

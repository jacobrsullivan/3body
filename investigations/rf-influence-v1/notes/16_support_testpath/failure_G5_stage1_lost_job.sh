#!/bin/zsh
# DEVELOPMENT PHASE (26 December 2026, before the round-3 freeze). Nothing here is a test result.
# A lost job in stage 1 (protocol 8.4 step 1: "stage 1 stops without writing a selection; the same
# command is started again"), through r3_run.main() in a scratch mirror, on the DEVELOPMENT sets that
# carry the names C2 (fixed list) and D (walk in pools). The folder of the set is emptied before the start.
#   zsh failure_G5_stage1_lost_job.sh <mirror folder> <console log of step 1> [workers]
cd "$1" || exit 9
. ../support/env.sh || exit 9
LOG1=$2; W=${3:-8}
TR=results/110_round3_test/test_run
seal() { grep "^SEAL of set $1 " $LOG1 | head -1 | sed 's/.*: //'; }
TF() { $PY -B $E/trial_main_fault.py "$@"; }
echo "DEVELOPMENT PHASE trial in a scratch mirror; M=$M; workers $W"; date
for s in C2 D; do
  O=$($PY -B -c "import json;print([e['id'] for e in json.load(open('../snapshot_after_predict/$s/selection.json'))['entries'] if e['selected']][-1])")
  echo; echo "################ set $s: the prediction job of its last selected orbit ends its worker process"
  rm -rf $TR/$s
  export R3_TRIAL_FAULT_PREDICT="$O"
  run TF --config $C --set $s --stage predict --workers $W --manifest-sha256 $M
  ls $TR/$s; echo "rows: labels $(wc -l < $TR/$s/labels.jsonl | tr -d ' '), prep $(wc -l < $TR/$s/prep.jsonl | tr -d ' '), predict $(wc -l < $TR/$s/predict.jsonl | tr -d ' ')"
  unset R3_TRIAL_FAULT_PREDICT
  echo "# the same command again, the fault gone"
  run T --config $C --set $s --stage predict --workers $W --manifest-sha256 $M | grep -v "^STAGE 1 DONE"
  echo "seal as logged in step 1 of the main trial: $(seal $s)"
  echo "seal of the folder now:                    $(grep -v '^#' $TR/$s/predictions.sha256 | shasum -a 256 | cut -d' ' -f1)"
  for f in predictions.csv selection.json; do cmp $TR/$s/$f ../snapshot_after_predict/$s/$f && echo "$f: byte-identical to the main trial"; done
done
date

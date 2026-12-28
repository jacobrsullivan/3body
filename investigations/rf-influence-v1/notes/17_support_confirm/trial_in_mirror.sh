#!/bin/zsh
# DEVELOPMENT PHASE. Trial of the test path in a scratch mirror on DEVELOPMENT sets (label prefreeze-confirm). Not a test.
S=/private/tmp/claude-501/s/728465154207/scratchpad/prefreeze-confirm
cd $S/mirrorX || exit 9
case "$(pwd -P)" in */scratchpad/prefreeze-confirm/mirrorX) ;; *) echo "not in the scratch mirror"; exit 9;; esac
export PYTHONDONTWRITEBYTECODE=1; unset RFI_UNSEAL_LOCKBOX
PY=.env/bin/python; E=experiments/110_round3_test; C=$E/config_round3.json; W=4
M=$(shasum -a 256 ROUND3_FREEZE_MANIFEST.txt | cut -d' ' -f1)
TR=results/110_round3_test/test_run
run() { echo; echo "\$ $*"; "$@" 2>&1 | cut -c1-900; echo "[exit=${pipestatus[1]}]"; }
T() { $PY -B $E/trial_main.py "$@"; }
TF() { $PY -B $E/trial_main_fault.py "$@"; }
echo "DEVELOPMENT PHASE trial; workers $W; M=$M"; date -u
echo "#### check_freeze of the pipeline on the mirror's manifest"
$PY -B -c "
import sys, json; sys.path.insert(0, '$E')
import r3_lib as RL
print('ROOT', RL.ROOT); print('check_freeze:', RL.check_freeze(json.load(open('$C')))); print('manifest_state:', RL.manifest_state())"
echo "#### step 1: predictions of the six development sets"
for s in A D C2 L H U; do T --config $C --set $s --stage predict --workers $W --manifest-sha256 $M; echo "[exit=$?]"; done > $S/x_predict.log 2>&1
grep -c "exit=0" $S/x_predict.log; grep "^SEAL of set" $S/x_predict.log
seal() { grep "^SEAL of set $1 " $S/x_predict.log | head -1 | sed 's/.*: //'; }
echo "#### U: stages out of order, before neighbours"
for st in second recheck tables analyse; do run T --config $C --set U --stage $st --workers $W --seal $(seal U); done
echo "#### C2: a job that ends its worker process (job r4 k1 of orbit 2), three starts, then a fourth"
SEL=($($PY -B -c "import json;print(' '.join(e['id'] for e in json.load(open('$TR/C2/selection.json'))['entries'] if e['selected']))"))
O2=$SEL[2]
export R3_TRIAL_FAULT=die R3_TRIAL_FAULT_JOB="$O2|iso|r4|k1"
for n in 1 2 3 4; do echo "# start $n"; run TF --config $C --set C2 --stage neighbours --workers $W --seal $(seal C2); echo "records: $(wc -l < $TR/C2/neighbours.jsonl | tr -d ' ') of 576"; done
unset R3_TRIAL_FAULT R3_TRIAL_FAULT_JOB
echo "# fifth start, the fault gone"; run T --config $C --set C2 --stage neighbours --workers $W --seal $(seal C2); echo "records: $(wc -l < $TR/C2/neighbours.jsonl | tr -d ' ') of 576"
run T --config $C --set C2 --stage tables --workers $W --seal $(seal C2)
run T --config $C --set C2 --stage recheck --workers $W --seal $(seal C2)
run T --config $C --set C2 --stage tables --workers $W --seal $(seal C2)
run T --config $C --set C2 --stage analyse --workers $W --seal $(seal A)
run T --config $C --set C2 --stage analyse --workers $W --seal $(seal C2)
echo "-- C2 stage_starts.jsonl"; cat $TR/C2/stage_starts.jsonl
echo "-- C2 stages.jsonl"; $PY -B -c "
import json
for l in open('$TR/C2/stages.jsonl'):
    r=json.loads(l); print(r['stage'], 'workers', r.get('workers'), r['started'], json.dumps(r['info'])[:230])"
echo "#### U: the registered order"
run T --config $C --set U --stage neighbours --workers $W --seal $(seal U)
for st in tables recheck; do run T --config $C --set U --stage $st --workers $W --seal $(seal U); done
run T --config $C --set U --stage second --workers $W --seal $(seal U)
run T --config $C --set U --stage tables --workers $W --seal $(seal U)
run T --config $C --set U --stage recheck --workers 2 --seal $(seal U)
run T --config $C --set U --stage tables --workers $W --seal $(seal U)
run T --config $C --set U --stage analyse --workers $W --seal $(seal U)
echo "-- U stage_starts.jsonl"; cat $TR/U/stage_starts.jsonl
echo "-- U stages.jsonl"; $PY -B -c "
import json
for l in open('$TR/U/stages.jsonl'):
    r=json.loads(l); print(r['stage'], 'workers', r.get('workers'), r['started'], json.dumps(r['info'])[:200])"
echo "#### overall conclusion (two reports exist)"
run $PY -B $E/r3_analyse.py --conclude --config $C
echo "#### the analysis script called directly after one space was appended to r3_analyse.py in the mirror"
cp $E/r3_analyse.py $S/r3_analyse_keep.py; printf ' ' >> $E/r3_analyse.py
run $PY -B $E/r3_analyse.py --config $C --set U --seal $(seal U)
run $PY -B $E/r3_analyse.py --conclude --config $C
cp $S/r3_analyse_keep.py $E/r3_analyse.py
run $PY -B $E/r3_analyse.py --conclude --config $C
echo "#### a comment line in the manifest"
cp ROUND3_FREEZE_MANIFEST.txt $S/x_manifest_keep.txt; (echo "# comment"; cat $S/x_manifest_keep.txt) > ROUND3_FREEZE_MANIFEST.txt
run T --config $C --set U --stage tables --workers $W --seal $(seal U)
cp $S/x_manifest_keep.txt ROUND3_FREEZE_MANIFEST.txt
date -u; echo ALL-DONE

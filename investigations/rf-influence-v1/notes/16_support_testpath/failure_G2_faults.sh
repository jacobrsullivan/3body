#!/bin/zsh
# DEVELOPMENT PHASE (26 December 2026, before the round-3 freeze). Nothing here is a test result.
# A neighbour job that fails, through r3_run.main() in a scratch mirror, on the DEVELOPMENT set that
# carries the name C2 (2 orbits, 576 neighbour jobs): the rule "a neighbour stage is started at most
# three times in all" (PROTOCOL_ROUND3.md sections 7.7 and 8.4), in the three ways a job can fail.
#   zsh failure_G2_faults.sh <mirror folder> <console log of step 1> [workers]
cd "$1" || exit 9
. ../support/env.sh || exit 9
LOG1=$2; W=${3:-8}
TR=results/110_round3_test/test_run
seal() { grep "^SEAL of set $1 " $LOG1 | head -1 | sed 's/.*: //'; }
TF() { $PY -B $E/trial_main_fault.py "$@"; }
SEL=($($PY -B -c "import json;print(' '.join(e['id'] for e in json.load(open('$TR/C2/selection.json'))['entries'] if e['selected']))"))
O1=$SEL[1]; O2=$SEL[2]
count() { echo "-> neighbours.jsonl holds $(wc -l < $TR/C2/neighbours.jsonl | tr -d ' ') of 576 records; with status error: $(grep -c '"status": "error"' $TR/C2/neighbours.jsonl); orbit 1: $(grep -c "\"orbit\": \"$O1\"" $TR/C2/neighbours.jsonl) of 288, orbit 2: $(grep -c "\"orbit\": \"$O2\"" $TR/C2/neighbours.jsonl) of 288"; }
reset() { rm -rf $TR/C2; cp -R ../snapshot_after_predict/C2 $TR/C2; }
logs() { echo "-- stage_starts.jsonl"; cat $TR/C2/stage_starts.jsonl; echo "-- stages.jsonl (stage, wall seconds, start, the opening 160 characters of info)"; $PY -B -c "
import json
for l in open('$TR/C2/stages.jsonl'):
    r=json.loads(l); print(r['stage'], round(r['wall_seconds'],1), r['started'], json.dumps(r['info'])[:160])"; }
echo "DEVELOPMENT PHASE trial in a scratch mirror; M=$M; workers $W"; date

echo; echo "################ G2a  FAULT = error: rung 4, neighbour 1 of orbit 1 of the set returns {status: error}"
reset
export R3_TRIAL_FAULT=error R3_TRIAL_FAULT_JOB="$O1|iso|r4|k1"
for n in 1 2 3; do echo "# start $n of 3"; run TF --config $C --set C2 --stage neighbours --workers $W --seal $(seal C2); count; done
unset R3_TRIAL_FAULT R3_TRIAL_FAULT_JOB
echo "# after three starts the later stages go on (protocol 8.4)"
run T --config $C --set C2 --stage recheck --workers $W --seal $(seal C2)
run T --config $C --set C2 --stage tables --seal $(seal C2)
run T --config $C --set C2 --stage analyse --seal $(seal C2)
$PY -B -c "
import json,csv
r=json.load(open('$TR/C2/analysis/r3_analysis_C2.json'))
c=r['counts']; print('report: technical_failures_in_scope', c['technical_failures_in_scope'], '; technical_failures_all', c['technical_failures_all'], '; share', r['informative']['share_technical_failures'], '; verdict', r['verdict']['set'])
print('report sentence:', r['verdict']['sentence'][:300])
t=list(csv.DictReader(open('$TR/C2/orbit_table.csv'))); print('orbit_table.csv: complete =', [x['complete'] for x in t], '; rho50_v2_final =', [x.get('rho50_v2_final') for x in t])"
logs
echo "# a FOURTH start, the fault gone: does the pipeline stop it?"
run T --config $C --set C2 --stage neighbours --workers $W --seal $(seal C2); count
mv $TR/C2 $TR/../C2_after_fault_error

echo; echo "################ G2b  FAULT = raise: the worker function raises for rung 0, neighbour 5 of orbit 1 of the set"
reset
export R3_TRIAL_FAULT=raise R3_TRIAL_FAULT_JOB="$O1|iso|r0|k5"
for n in 1 2 3; do echo "# start $n of 3"; run TF --config $C --set C2 --stage neighbours --workers $W --seal $(seal C2); count; done
unset R3_TRIAL_FAULT R3_TRIAL_FAULT_JOB
logs
mv $TR/C2 $TR/../C2_after_fault_raise

echo; echo "################ G2c  FAULT = die: the worker PROCESS ends for rung 4, neighbour 1 of orbit 2 of the set (job 418 of 576 in the order of submission)"
reset
export R3_TRIAL_FAULT=die R3_TRIAL_FAULT_JOB="$O2|iso|r4|k1"
for n in 1 2 3; do echo "# start $n of 3"; run TF --config $C --set C2 --stage neighbours --workers $W --seal $(seal C2); count; done
unset R3_TRIAL_FAULT R3_TRIAL_FAULT_JOB
echo "# after three starts the later stages go on"
run T --config $C --set C2 --stage tables --seal $(seal C2)
$PY -B -c "
import csv
t=list(csv.DictReader(open('$TR/C2/orbit_table.csv'))); print('orbit_table.csv: complete =', [x['complete'] for x in t])"
logs
mv $TR/C2 $TR/../C2_after_fault_die_late

echo; echo "################ G2d  FAULT = die: the worker PROCESS ends for rung 0, neighbour 5 of orbit 1 of the set (job 6 of 576)"
reset
export R3_TRIAL_FAULT=die R3_TRIAL_FAULT_JOB="$O1|iso|r0|k5"
for n in 1 2 3; do echo "# start $n of 3"; run TF --config $C --set C2 --stage neighbours --workers $W --seal $(seal C2); count; done
unset R3_TRIAL_FAULT R3_TRIAL_FAULT_JOB
run T --config $C --set C2 --stage tables --seal $(seal C2)
$PY -B -c "
import csv
t=list(csv.DictReader(open('$TR/C2/orbit_table.csv'))); print('orbit_table.csv: complete =', [x['complete'] for x in t])"
mv $TR/C2 $TR/../C2_after_fault_die_early
reset
date

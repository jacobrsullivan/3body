#!/bin/zsh
# DEVELOPMENT PHASE (26 December 2026, before the round-3 freeze). Nothing here is a test result.
# Failure paths at the END of a test run, in a scratch mirror that holds a copy of the complete
# output folders of the main trial (DEVELOPMENT orbits): the analysis and the overall conclusion.
#   zsh failure_G4_final_state.sh <mirror folder> <console log of step 1> <complete test_run folder to copy> <folder for kept originals>
cd "$1" || exit 9
. ../support/env.sh || exit 9
LOG1=$2; FINAL=$3; KEEP=$4; mkdir -p $KEEP
TR=results/110_round3_test/test_run
seal() { grep "^SEAL of set $1 " $LOG1 | head -1 | sed 's/.*: //'; }
FLIP="$PY -B ../support/flip_byte.py"
rm -rf $TR; cp -R $FINAL $TR
echo "DEVELOPMENT PHASE trial in a scratch mirror; M=$M"; date

echo; echo "######## G4a the overall conclusion on the intact copy"
run $PY -B $E/r3_analyse.py --conclude --config $C
cp -p $TR/r3_conclusion.json $KEEP/r3_conclusion_intact.json

echo; echo "######## G4b one report carries another manifest checksum (set H)"
cp -p $TR/H/analysis/r3_analysis_H.json $KEEP/
$PY -B -c "
import json
f='$TR/H/analysis/r3_analysis_H.json'; r=json.load(open(f)); m=r['inputs']['freeze']['manifest_sha256']; r['inputs']['freeze']['manifest_sha256']=('0' if m[0]!='0' else '1')+m[1:]; open(f,'w').write(json.dumps(r,indent=1)+'\n'); print('leading character of the manifest checksum in the report of H changed')"
run $PY -B $E/r3_analyse.py --conclude --config $C
echo "# the same with the checksum removed from the report of H"
$PY -B -c "
import json
f='$TR/H/analysis/r3_analysis_H.json'; r=json.load(open(f)); r['inputs']['freeze']=None; open(f,'w').write(json.dumps(r,indent=1)+'\n')"
run $PY -B $E/r3_analyse.py --conclude --config $C
cp -p $KEEP/r3_analysis_H.json $TR/H/analysis/r3_analysis_H.json

echo; echo "######## G4c one report is missing (set U)"
mv $TR/U/analysis/r3_analysis_U.json $KEEP/
run $PY -B $E/r3_analyse.py --conclude --config $C
mv $KEEP/r3_analysis_U.json $TR/U/analysis/

echo; echo "######## G4d the seal in one report is not the seal of the folder (set L): does the conclusion notice?"
cp -p $TR/L/analysis/r3_analysis_L.json $KEEP/
$PY -B -c "
import json
f='$TR/L/analysis/r3_analysis_L.json'; r=json.load(open(f)); r['inputs']['seal']='f'*64; r['verdict']['set']='met'; open(f,'w').write(json.dumps(r,indent=1)+'\n'); print('report of L edited by hand: seal replaced, verdict set to met')"
run $PY -B $E/r3_analyse.py --conclude --config $C
cp -p $KEEP/r3_analysis_L.json $TR/L/analysis/r3_analysis_L.json

echo; echo "######## G4e a file on the manifest changes after the neighbour runs (r3_analyse.py itself: one space appended)"
cp -p $E/r3_analyse.py $KEEP/; ${=FLIP} $E/r3_analyse.py append
echo "# through r3_run.py (protocol 8.4 step 3)"
run T --config $C --set C2 --stage analyse --seal $(seal C2)
echo "# the analysis script called directly, and the overall conclusion (protocol 8.4 step 4)"
run $PY -B $E/r3_analyse.py --config $C --set C2 --seal $(seal C2)
run $PY -B $E/r3_analyse.py --conclude --config $C
cp -p $KEEP/r3_analyse.py $E/r3_analyse.py

echo; echo "######## G4f stage analyse through r3_run.py with a wrong seal: message and exit code"
run T --config $C --set C2 --stage analyse --seal $(seal A)
echo "-- last line of stages.jsonl of C2:"; tail -1 $TR/C2/stages.jsonl | cut -c1-260

echo; echo "######## G4g one byte of orbit_table.csv changed after the tables were built (set C2)"
cp -p $TR/C2/orbit_table.csv $KEEP/; ${=FLIP} $TR/C2/orbit_table.csv digit
run T --config $C --set C2 --stage analyse --seal $(seal C2)
cp -p $KEEP/orbit_table.csv $TR/C2/orbit_table.csv

echo; echo "######## G4h one byte of predictions.csv changed after the neighbour runs (set C2): tables, analyse"
cp -p $TR/C2/predictions.csv $KEEP/predictions_final.csv; ${=FLIP} $TR/C2/predictions.csv digit
run T --config $C --set C2 --stage tables --seal $(seal C2)
run T --config $C --set C2 --stage analyse --seal $(seal C2)
run $PY -B $E/r3_analyse.py --config $C --set C2 --seal $(seal C2)
cp -p $KEEP/predictions_final.csv $TR/C2/predictions.csv

echo; echo "######## G4i one neighbour record changed after the runs (set C2: the status of one record), then tables and analyse"
cp -p $TR/C2/neighbours.jsonl $KEEP/neighbours_final.jsonl
$PY -B -c "
import pathlib
p=pathlib.Path('$TR/C2/neighbours.jsonl'); t=p.read_text(); k=t.index('\"status\": \"completed\"'); p.write_text(t[:k]+'\"status\": \"escape\"'+t[k+len('\"status\": \"completed\"'):]); print('one record: status completed -> escape')"
run T --config $C --set C2 --stage tables --seal $(seal C2)
run T --config $C --set C2 --stage analyse --seal $(seal C2) | grep -v "^STAGE 3b\|^wrote"
cp -p $KEEP/neighbours_final.jsonl $TR/C2/neighbours.jsonl
run T --config $C --set C2 --stage tables --seal $(seal C2) | cut -c1-200
run T --config $C --set C2 --stage analyse --seal $(seal C2) | grep -v "^STAGE 3b\|^wrote"

echo; echo "######## G4j the stages tables and analyse a second time on the intact copy: same bytes?"
for s in A D C2 L H U; do
  for f in orbit_table.csv share_curves.csv; do cmp -s $TR/$s/$f $FINAL/$s/$f || echo "DIFFERS after G4: $s/$f"; done
  T --config $C --set $s --stage tables --seal $(seal $s) > /dev/null; T --config $C --set $s --stage analyse --seal $(seal $s) > /dev/null
  for f in orbit_table.csv share_curves.csv analysis/r3_analysis_$s.json analysis/r3_analysis_$s.md; do cmp -s $TR/$s/$f $FINAL/$s/$f && echo "$s/$f: byte-identical to the main trial" || echo "$s/$f: DIFFERS from the main trial"; done
  $PY -B -c "
import json
a=json.load(open('$TR/$s/tables_meta.json')); b=json.load(open('$FINAL/$s/tables_meta.json')); print('$s/tables_meta.json equal:', a==b)"
done
run $PY -B $E/r3_analyse.py --conclude --config $C
cmp $TR/r3_conclusion.json $FINAL/r3_conclusion.json && echo "r3_conclusion.json: byte-identical to the main trial"
date

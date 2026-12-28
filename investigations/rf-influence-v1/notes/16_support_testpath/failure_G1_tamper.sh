#!/bin/zsh
# DEVELOPMENT PHASE (26 December 2026, before the round-3 freeze). Nothing here is a test result.
# Failure paths through r3_run.main() in a scratch mirror whose six sets (DEVELOPMENT orbits) have
# fixed predictions and no neighbour run: one changed byte in predictions.csv, in selection.json,
# in a preparation row, in a file on the manifest; a wrong seal; a manifest that was rewritten.
# Every command is expected to be REFUSED; --workers 1 so that a guard that fails starts one process only.
#   zsh failure_G1_tamper.sh <mirror folder> <console log of step 1> <folder for kept originals>
cd "$1" || exit 9
. ../support/env.sh || exit 9
LOG1=$2; KEEP=$3; mkdir -p $KEEP
TR=results/110_round3_test/test_run
seal() { grep "^SEAL of set $1 " $LOG1 | head -1 | sed 's/.*: //'; }
FLIP="$PY -B ../support/flip_byte.py"
echo "DEVELOPMENT PHASE trial in a scratch mirror; M=$M"; date
ls $TR/C2

echo; echo "######## G1a one byte of predictions.csv of set C2 changed"
cp -p $TR/C2/predictions.csv $KEEP/; ${=FLIP} $TR/C2/predictions.csv digit
run T --config $C --set C2 --stage neighbours --workers 1 --seal $(seal C2)
echo "# the same state, neighbours of ANOTHER set (A), whose own files are intact"
run T --config $C --set A --stage neighbours --workers 1 --seal $(seal A)
run T --config $C --set C2 --stage recheck --workers 1 --seal $(seal C2)
run T --config $C --set C2 --stage tables --seal $(seal C2)
echo "# stage predict started again in this state"
run T --config $C --set C2 --stage predict --workers 1 --manifest-sha256 $M
cmp $TR/C2/predictions.csv $KEEP/predictions.csv; echo "(cmp exit $?: 1 = the changed file was not rewritten by stage 1)"
cp -p $KEEP/predictions.csv $TR/C2/predictions.csv

echo; echo "######## G1b one byte of selection.json of set C2 changed"
cp -p $TR/C2/selection.json $KEEP/; ${=FLIP} $TR/C2/selection.json digit
run T --config $C --set C2 --stage neighbours --workers 1 --seal $(seal C2)
run T --config $C --set C2 --stage tables --seal $(seal C2)
cp -p $KEEP/selection.json $TR/C2/selection.json

echo; echo "######## G1c one byte of a preparation row of a selected orbit of set C2 changed (inside its field orb)"
cp -p $TR/C2/prep.jsonl $KEEP/; ${=FLIP} $TR/C2/prep.jsonl orb
run T --config $C --set C2 --stage neighbours --workers 1 --seal $(seal C2)
run T --config $C --set C2 --stage tables --seal $(seal C2)
echo "# stage predict started again in this state"
run T --config $C --set C2 --stage predict --workers 1 --manifest-sha256 $M
cp -p $KEEP/prep.jsonl $TR/C2/prep.jsonl
echo "# for comparison: one byte of the same row OUTSIDE the field orb (not part of the seal by design); stage tables only"
${=FLIP} $TR/C2/prep.jsonl outside_orb
run T --config $C --set C2 --stage tables --seal $(seal C2)
cp -p $KEEP/prep.jsonl $TR/C2/prep.jsonl; rm -f $TR/C2/orbit_table.csv $TR/C2/share_curves.csv $TR/C2/tables_meta.json

echo; echo "######## G1d wrong seal (the seal of set A given to set C2), seal in capitals, seal missing"
run T --config $C --set C2 --stage neighbours --workers 1 --seal $(seal A)
run T --config $C --set C2 --stage tables --seal $(seal A)
run T --config $C --set C2 --stage tables
run T --config $C --set C2 --stage tables --seal $(seal C2 | tr a-f A-F)
rm -f $TR/C2/orbit_table.csv $TR/C2/share_curves.csv $TR/C2/tables_meta.json

echo; echo "######## G1e one byte appended to a file on the manifest: PART 2 (the mirror's copy of test_r3_ext.py)"
cp -p $E/test_r3_ext.py $KEEP/; ${=FLIP} $E/test_r3_ext.py append
run T --config $C --set C2 --stage predict --workers 1 --manifest-sha256 $M
run T --config $C --set C2 --stage neighbours --workers 1 --seal $(seal C2)
run T --config $C --set C2 --stage tables --seal $(seal C2)
run T --config $C --set C2 --stage analyse --seal $(seal C2)
cp -p $KEEP/test_r3_ext.py $E/test_r3_ext.py
echo "# PART 1: the protocol text (the link of the mirror replaced by a changed copy)"
LINK=$(readlink PROTOCOL_ROUND3.md); rm PROTOCOL_ROUND3.md; cp "$LINK" PROTOCOL_ROUND3.md; ${=FLIP} PROTOCOL_ROUND3.md append
run T --config $C --set C2 --stage neighbours --workers 1 --seal $(seal C2) 2>&1 | cut -c1-400
rm PROTOCOL_ROUND3.md; ln -s "$LINK" PROTOCOL_ROUND3.md
echo "# PART 1: a file of the freeze of protocol 1.0 is missing from the folder (link removed)"
F=experiments/080_lockbox; LINK=$(readlink $F); rm $F
run T --config $C --set C2 --stage neighbours --workers 1 --seal $(seal C2) 2>&1 | cut -c1-600
ln -s "$LINK" $F

echo; echo "######## G1f the manifest rewritten after stage 1: same files, same checksums, two lines exchanged (it still holds)"
cp -p ROUND3_FREEZE_MANIFEST.txt $KEEP/
( sed -n 2p $KEEP/ROUND3_FREEZE_MANIFEST.txt; sed -n 1p $KEEP/ROUND3_FREEZE_MANIFEST.txt; sed -n '3,$p' $KEEP/ROUND3_FREEZE_MANIFEST.txt ) > ROUND3_FREEZE_MANIFEST.txt
M2=$(shasum -a 256 ROUND3_FREEZE_MANIFEST.txt | cut -d' ' -f1); echo "checksum of the rewritten manifest: $M2"
run T --config $C --set C2 --stage neighbours --workers 1 --seal $(seal C2)
run T --config $C --set C2 --stage predict --workers 1 --manifest-sha256 $M
run T --config $C --set C2 --stage predict --workers 1 --manifest-sha256 $M2
run T --config $C --set C2 --stage tables --seal $(seal C2)
echo "# a manifest with a comment line"
( echo "# a comment"; cat $KEEP/ROUND3_FREEZE_MANIFEST.txt ) > ROUND3_FREEZE_MANIFEST.txt
run T --config $C --set C2 --stage tables --seal $(seal C2) 2>&1 | tail -4 | cut -c1-300
cp -p $KEEP/ROUND3_FREEZE_MANIFEST.txt ROUND3_FREEZE_MANIFEST.txt; shasum -a 256 ROUND3_FREEZE_MANIFEST.txt

echo; echo "######## state at the end: every file of the six folders except stage logs and config_used.json against the snapshot taken after stage 1"
for f in $(cd $TR && find . -type f ! -name 'stage*.jsonl' ! -name config_used.json | sort); do cmp -s $TR/$f ../snapshot_after_predict/$f || echo "DIFFERS: $f"; done; echo "compared"
date

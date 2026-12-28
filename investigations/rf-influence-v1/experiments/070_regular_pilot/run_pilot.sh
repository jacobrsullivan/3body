#!/bin/sh
# Experiment 070: the whole pilot, both development families. Run from the investigation root:
#     sh experiments/070_regular_pilot/run_pilot.sh
# Resumable: every stage skips what is already in the output folder.
set -e
PY=.env/bin/python
EXP=experiments/070_regular_pilot
RES=results/070_regular_pilot
for SUB in roadmap_case2 roadmap_case1; do
  $PY $EXP/run_regular_test.py --source liliao_large --subset $SUB --sample-rule stratified_margin \
      --config $EXP/config_pilot.json --out $RES/liliao_large__$SUB --stages labels,sample,prep
done
for SUB in roadmap_case2 roadmap_case1; do
  $PY $EXP/run_regular_test.py --source liliao_large --subset $SUB --sample-rule stratified_margin \
      --config $EXP/config_pilot.json --out $RES/liliao_large__$SUB \
      --stages neighbours,recheck,conversion,modewise,assemble
done
$PY $EXP/analyse_regular_test.py --config $EXP/config_pilot.json --out $RES/analysis \
    $RES/liliao_large__roadmap_case2 $RES/liliao_large__roadmap_case1
$PY $EXP/check_conversion.py $RES/liliao_large__roadmap_case2 $RES/liliao_large__roadmap_case1
$PY $EXP/check_labels_version.py $RES/liliao_large__roadmap_case2 $RES/liliao_large__roadmap_case1
mkdir -p $EXP/figures && cp $RES/analysis/fig_*.png $EXP/figures/

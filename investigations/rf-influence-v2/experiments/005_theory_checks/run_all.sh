#!/bin/sh
# One-command run of experiment 005 (campaign 2, phase 0, lens "theory"). About 2 minutes on one core.
# Reads campaign 1 (read only) and the development table; writes only under
# rf-influence-v2/results/005_theory_checks/. No neighbour is integrated.
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
V1="$HERE/../../../rf-influence-v1"
PY="$V1/.env/bin/python"
cd "$HERE"
mkdir -p ../../results/005_theory_checks/figures
export MPLCONFIGDIR="${TMPDIR:-/tmp}/mpl_005_theory"
for s in step0_orbit_geometry step1_features step2_scores step2b_two_term step3_family_differences \
         step4_horizon_laws step5_model_islands step6_figures step7_table_checks step8_small_numbers; do
  echo "== $s"
  env -u RFI_UNSEAL_LOCKBOX PYTHONDONTWRITEBYTECODE=1 "$PY" -B -W ignore "$s.py" > "../../results/005_theory_checks/log_$s.txt" 2>&1
  tail -n 2 "../../results/005_theory_checks/log_$s.txt"
done
( cd ../../results/005_theory_checks && shasum -a 256 *.csv *.json > SHA256.txt )
echo "done"

#!/bin/sh
# Experiment 002 of campaign 2 (residual anatomy): one command, from any folder.
# DEVELOPMENT DATA of campaign 1; reads campaign 1 read-only (no bytecode, no sealed folder);
# writes only under results/002_residual_anatomy/ of campaign 2. No neighbour is integrated.
set -eu
HERE="$(cd "$(dirname "$0")" && pwd)"
V1="$HERE/../../../rf-influence-v1"
PY="$V1/.env/bin/python"
export PYTHONDONTWRITEBYTECODE=1
export MPLCONFIGDIR="${TMPDIR:-/tmp}/ra002_mplconfig"
unset RFI_UNSEAL_LOCKBOX || true
cd "$HERE"
for s in ra00_check_table ra01_distributions ra02_cap ra03_ordering ra04_curves ra05_sampling ra06_leave_group_out ra07_horizon_check ra08_figures; do
    echo "== $s"
    "$PY" -B "$s.py" > "$HERE/../../results/002_residual_anatomy/log_$s.txt" 2>&1 || { echo "FAILED: $s (see log_$s.txt)"; exit 1; }
done
echo "done: tables and figures in results/002_residual_anatomy/"

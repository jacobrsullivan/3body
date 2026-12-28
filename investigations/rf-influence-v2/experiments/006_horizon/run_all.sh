#!/bin/sh
# One command for the whole horizon lens of phase 0 (campaign 2). DEVELOPMENT DATA ONLY.
# No neighbour is integrated. Campaign 1 is read only; nothing is written under it.
#   sh experiments/006_horizon/run_all.sh        (from the campaign-2 folder, or from anywhere)
# Needs: campaign 1's Python environment (numpy, pandas, scipy, matplotlib). About 30 s.
set -eu
HERE="$(cd "$(dirname "$0")" && pwd)"
V2="$(cd "$HERE/../.." && pwd)"
V1="$(cd "$V2/../rf-influence-v1" && pwd)"
PY="$V1/.env/bin/python"
MPL="${TMPDIR:-/tmp}/rfi_v2_horizon_mpl"
mkdir -p "$MPL" "$V2/results/006_horizon"
cd "$HERE"
for s in h01_neighbours h02_shares_losses h03_laws h04_where_who h05_design h06_figures h07_check; do
  echo "== $s"
  env -u RFI_UNSEAL_LOCKBOX PYTHONDONTWRITEBYTECODE=1 PYTHONWARNINGS=ignore MPLCONFIGDIR="$MPL" "$PY" -B "$s.py" \
    > "$V2/results/006_horizon/$s.log" 2>&1 || { echo "FAILED: $s (see results/006_horizon/$s.log)"; exit 1; }
done
( cd "$V2/results/006_horizon" && shasum -a 256 *.csv *.json *.png > SHA256.txt )
echo "done: $V2/results/006_horizon"

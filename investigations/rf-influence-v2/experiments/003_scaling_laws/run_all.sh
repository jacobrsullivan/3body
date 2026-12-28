#!/bin/sh
# Experiment 003 of campaign 2 (phase 0): classical scalings with the mass ratio. DEVELOPMENT DATA only.
# One command:  sh experiments/003_scaling_laws/run_all.sh        (about 2 minutes, 2 processes)
# Reads campaign 1 (read only: JSON-lines files named in the development table); writes only under
# results/003_scaling_laws/ of campaign 2. No neighbour is integrated; no git command; nothing sealed is opened.
set -eu
HERE="$(cd "$(dirname "$0")" && pwd)"
V2="$(cd "$HERE/../.." && pwd)"
V1="$(cd "$V2/../rf-influence-v1" && pwd)"
PY="$V1/.env/bin/python"
export PYTHONDONTWRITEBYTECODE=1
unset RFI_UNSEAL_LOCKBOX || true
MPLCONFIGDIR="$(mktemp -d)"; export MPLCONFIGDIR
cd "$HERE"
"$PY" -B s1_orbit_features.py 2>/dev/null | tail -2
"$PY" -B s2_exponents.py > "$V2/results/003_scaling_laws/log_s2.txt"
"$PY" -B s3_candidates.py > "$V2/results/003_scaling_laws/log_s3.txt"
"$PY" -B s4_figures.py
"$PY" -B s5_checks.py

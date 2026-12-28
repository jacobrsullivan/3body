#!/bin/bash
# Experiment 080: the whole frozen pipeline on one family, stages in order.
#
#     bash experiments/080_lockbox/run_all.sh SOURCE SUBSET OUT_DIR [CONFIG]
#
# SOURCE SUBSET  a family of rfi.catalog (the opening: liliao_large nonhier135445)
# OUT_DIR        run folder; stage outputs, OUT_DIR/postfreeze, OUT_DIR/analysis, OUT_DIR/logs
# CONFIG         default experiments/080_lockbox/config_lockbox.json (the smoke test passes
#                config_smoke.json)
#
# Resumable: start the same command again; finished jobs and finished stages are skipped.
# A subset outside the development tier is refused by every script unless RFI_UNSEAL_LOCKBOX
# is set in the environment by the coordinator at an authorised opening. This script never
# sets it. For such a subset the run is also refused when a frozen file differs from
# FREEZE_MANIFEST.txt.
set -euo pipefail
if [ $# -lt 3 ]; then
  echo "usage: bash experiments/080_lockbox/run_all.sh SOURCE SUBSET OUT_DIR [CONFIG]" >&2
  exit 2
fi
SRC=$1
SUB=$2
OUT=$3
HERE=$(cd "$(dirname "$0")" && pwd)
ROOT=$(cd "$HERE/../.." && pwd)
CFG=${4:-$HERE/config_lockbox.json}
PY=$ROOT/.env/bin/python
export PYTHONDONTWRITEBYTECODE=1
cd "$ROOT"

# 0. frozen files (refuses for a non-development subset when anything differs; nothing is loaded)
"$PY" "$HERE/verify_freeze.py" --source "$SRC" --subset "$SUB"
mkdir -p "$OUT/logs"
LOG=$OUT/logs/run_all.log
echo "=== $(date '+%Y-%m-%d %H:%M:%S') run_all.sh $SRC $SUB $OUT $CFG ===" | tee -a "$LOG"

# 1. stages A to G and the flags: labels, sample, labeller_b, prep, neighbours, recheck,
#    conversion, modewise, hcompress, hboundary, flags
"$PY" "$HERE/run_regular_test.py" --source "$SRC" --subset "$SUB" --config "$CFG" --out "$OUT" 2>&1 | tee -a "$LOG"

# 2. post-freeze orbits: targets, generate, score
"$PY" "$HERE/postfreeze.py" --source "$SRC" --subset "$SUB" --config "$CFG" --run "$OUT" --out "$OUT/postfreeze" 2>&1 | tee -a "$LOG"

# 3. stage H: analysis (reads stage outputs only) and the verdict table
"$PY" "$HERE/analyse_lockbox.py" --config "$CFG" --run "$OUT" --out "$OUT/analysis" 2>&1 | tee -a "$LOG"
echo "=== $(date '+%Y-%m-%d %H:%M:%S') run_all.sh finished ===" | tee -a "$LOG"

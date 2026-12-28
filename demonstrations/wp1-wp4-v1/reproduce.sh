#!/usr/bin/env bash
# Repeat the WP1-WP4 demonstration.  Nothing under validation-external/ is written.
#
#   ./demonstrations/wp1-wp4-v1/reproduce.sh quick   independent checks, lock audit (~5 min)
#   ./demonstrations/wp1-wp4-v1/reproduce.sh full    also replay every campaign (~20-30 min) and tamper controls
#
# Activate one of the two environments described in README.md first.
# Outputs go to build/wp1-wp4-demo/.  Exit status 0 means every outcome was as
# published, including the two checks (WP1 A5 and A13) published as failures.
set -uo pipefail
MODE="${1:-}"
[[ "$MODE" == quick || "$MODE" == full ]] || { sed -n '2,11p' "$0"; exit 2; }
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
OUT="$ROOT/build/wp1-wp4-demo"
PY="${PYTHON:-python}"
JOBS="${JOBS:-4}"
cd "$ROOT" && mkdir -p "$OUT"
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
bad=0
step() { # name, command...
  local name="$1"; shift
  if "$@" > "$OUT/$name.log" 2>&1; then echo "ok    $name"; else echo "FAIL  $name (see $OUT/$name.log)"; bad=1; fi
}
wp1_as_published() { # A5 and A13 must fail and nothing else may
  "$PY" "$HERE/independent/verify_wp1.py" --output "$OUT/independent_wp1.json"
  "$PY" - "$OUT/independent_wp1.json" <<'P'
import json, sys
failed = [c["id"] for c in json.load(open(sys.argv[1]))["checks"] if not c["passed"]]
print("failed checks:", failed)
sys.exit(failed != ["A5", "A13"])
P
}
step lock_audit "$PY" "$HERE/scripts/audit_locks.py" --output "$OUT/lock_audit.json"
step independent_wp1 wp1_as_published
for w in wp2 wp3 wp4; do
  step "independent_$w" "$PY" "$HERE/independent/verify_$w.py" --output "$OUT/independent_$w.json"
done
step wp1_deduplicated_holdout "$PY" "$HERE/scripts/wp1_deduplicated_holdout.py" --output "$OUT/wp1_deduplicated_holdout.json"
if [[ "$MODE" == full ]]; then
  only=()
  # WP1Q-v1 was decided under Python 3.11 with QD; skip it in the 3.13 environment.
  if [[ "$("$PY" -c 'import sys; print(sys.version_info[1])')" != 11 ]]; then
    only=(--only wp1-n3bp wp1-cat wp1-res wp2 wp3 wp4)
  fi
  step fetch_sources "$PY" "$HERE/scripts/fetch_sources.py" --dest "$OUT/papers"
  rm -rf "$ROOT/build/wp1-wp4-replay"
  step replay "$PY" "$HERE/scripts/replay_campaigns.py" --pdf-dir "$OUT/papers" --jobs "$JOBS" ${only[@]+"${only[@]}"}
  step compare "$PY" "$HERE/scripts/compare_replay.py" --replay "$ROOT/build/wp1-wp4-replay" --output "$OUT/replay_comparison.json"
  step tamper_controls "$PY" "$HERE/scripts/tamper_controls.py" --pdf-dir "$OUT/papers" --output "$OUT/tamper_controls.json"
fi
[[ $bad == 0 ]] && echo "Every outcome matches what is published." || echo "Something differs from what is published."
exit $bad

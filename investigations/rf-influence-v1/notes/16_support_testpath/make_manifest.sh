#!/bin/sh
# DEVELOPMENT PHASE (26 December 2026, before the round-3 freeze). Nothing here is a test result.
#
# Writes ROUND3_FREEZE_MANIFEST.txt INSIDE A SCRATCH MIRROR with the command of
# PROTOCOL_ROUND3.md section 8.3, character for character. It refuses to run in the campaign
# folder: only the coordinator writes the manifest there.
#
#   sh make_manifest.sh <mirror folder>
CAMPAIGN=/Users/bob/Developer/3body/wp1-wp4-demo-v1/investigations/rf-influence-v1
cd "$1" || exit 9
HERE_REAL=$(pwd -P)
CAMPAIGN_REAL=$(cd "$CAMPAIGN" && pwd -P)
case "$HERE_REAL" in
  "$CAMPAIGN_REAL"|"$CAMPAIGN_REAL"/*) echo "REFUSED: this is the campaign folder"; exit 9;;
esac
[ -L notes ] || { echo "REFUSED: $HERE_REAL does not look like a mirror (notes is not a link)"; exit 9; }
# ---- the command of protocol section 8.3, unchanged -------------------------------------------
grep -v '^#' experiments/110_round3_test/FREEZE_FILES.txt | grep -v '^$' | while read f; do
  printf '%s  %s\n' "$(shasum -a 256 "$f" | cut -d' ' -f1)" "$f"; done > ROUND3_FREEZE_MANIFEST.txt
# -----------------------------------------------------------------------------------------------
wc -l ROUND3_FREEZE_MANIFEST.txt
shasum -a 256 ROUND3_FREEZE_MANIFEST.txt

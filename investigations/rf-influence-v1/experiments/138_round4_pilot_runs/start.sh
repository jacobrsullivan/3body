#!/bin/zsh
# Round 4, pilot starts (coordinator's procedure; LOGBOOK entry 29; pre-pilot lock section 8.4).
# Usage, from the campaign folder:  zsh experiments/138_round4_pilot_runs/start.sh <tag> <script.py> [arguments ...]
# Before the start: `shasum -a 256 -c PREPILOT_LOCK_ROUND4.sha256` with the output kept, and the
# SHA-256 of the lock compared with the registered one. Then the command, with its console output
# and exit code kept. This script computes nothing on an orbit by itself.
set -u
REG=dfea75e3eefc0452789a16ad116f480e78e4249ef1779f656ed9c25b76df48a5
export PYTHONDONTWRITEBYTECODE=1
unset RFI_UNSEAL_LOCKBOX
tag=$1; shift
script=$1; shift
out=results/133_round4_pilot/pilot/_starts
mkdir -p $out
stamp=$(date -u +%Y%m%dT%H%M%SZ)
base=$out/${stamp}__${tag}
shasum -a 256 -c PREPILOT_LOCK_ROUND4.sha256 > $base.shasum_c.txt 2>&1
rc=$?
have=$(shasum -a 256 PREPILOT_LOCK_ROUND4.md | cut -d' ' -f1)
nok=$(grep -c ': OK$' $base.shasum_c.txt)
nall=$(wc -l < $base.shasum_c.txt | tr -d ' ')
{
  echo "start: $stamp"
  echo "tag: $tag"
  echo "command: .env/bin/python -B experiments/133_round4_pilot/$script $*"
  echo "shasum -c exit code: $rc ($nok of $nall OK)"
  echo "lock sha256 on disk:    $have"
  echo "lock sha256 registered: $REG"
} > $base.start.txt
if [[ $rc -ne 0 || "$have" != "$REG" ]]; then
  echo "NOT STARTED: checksum list or lock differ" | tee -a $base.start.txt
  exit 90
fi
cat $base.start.txt
.env/bin/python -B experiments/133_round4_pilot/$script "$@" > $base.console.txt 2>&1
ec=$?
echo "end: $(date -u +%Y%m%dT%H%M%SZ)" >> $base.start.txt
echo "exit code: $ec" >> $base.start.txt
tail -40 $base.console.txt
echo "exit code: $ec"
exit $ec

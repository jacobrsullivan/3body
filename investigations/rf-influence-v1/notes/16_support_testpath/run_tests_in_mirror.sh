#!/bin/zsh
# DEVELOPMENT PHASE (26 December 2026, before the round-3 freeze). Nothing here is a test result.
# The registered test commands of PROTOCOL_ROUND3.md section 8.4 step 0, run inside a scratch mirror
# of kind "tests" (every pipeline file a byte-for-byte copy, the registered test config included) in
# three states of the manifest:
#   T0  no manifest (the campaign folder as it is now; shows that the mirror behaves like the folder)
#   T1  a manifest exists and does NOT hold (one checksum wrong): the 14 cases must skip; both locks stay shut
#   T2  a manifest written with the command of protocol 8.3 that HOLDS (the state after the freeze)
# conftest.py of the mirror is the tripwire (conftest_tripwire.py): a test that hands an orbit of a
# test list to a computing function fails with the word TRIPWIRE, and nothing is computed.
#   zsh run_tests_in_mirror.sh <mirror folder of kind tests> <log folder>
cd "$1" || exit 9
case "$(pwd -P)" in */scratchpad/prefreeze-testpath/mirror*) ;; *) echo "not in a scratch mirror"; exit 9;; esac
LOGS=$2
export PYTHONDONTWRITEBYTECODE=1; unset RFI_UNSEAL_LOCKBOX
PY=.env/bin/python; E=experiments/110_round3_test
cp ../support/conftest_tripwire.py conftest.py; rm -f tripwire.log
tests() {
  echo "==== state $1: $2"; date
  $PY -B -m pytest $E/test_r3_pipeline.py $E/test_r3_ext.py $E/test_r3_protocol.py $E/test_r3_repair.py tests/test_catalog_round3.py -q -p no:cacheprovider -v --tb=short > $LOGS/tests_$1_cmd1.log 2>&1; echo "command 1 exit $?: $(tail -1 $LOGS/tests_$1_cmd1.log)"
  $PY -B -m pytest experiments/112_round3_stats/test_r3_analyse.py -q -p no:cacheprovider -v --tb=short > $LOGS/tests_$1_cmd2.log 2>&1; echo "command 2 exit $?: $(tail -1 $LOGS/tests_$1_cmd2.log)"
  echo "skipped in command 1:"; grep " SKIPPED" $LOGS/tests_$1_cmd1.log | sed 's/ SKIPPED.*//' | sed 's/\[.*\]//' | sort | uniq -c
  echo "failed in command 1:"; grep " FAILED\| ERROR" $LOGS/tests_$1_cmd1.log | sed 's/ - .*//' | sort | uniq -c
  echo "tripwire log: $( [ -f tripwire.log ] && cat tripwire.log || echo none )"
  echo "test_run folder in the mirror: $( [ -e results/110_round3_test/test_run ] && echo EXISTS || echo absent ); made-up manifest left in dev_checks: $(ls results/110_round3_test/dev_checks | grep -c made_up)"
}
rm -f ROUND3_FREEZE_MANIFEST.txt
tests T0 "no manifest"
sh ../support/make_manifest.sh "$(pwd)" > /dev/null
cp ROUND3_FREEZE_MANIFEST.txt ../manifest_T_holds.txt
$PY -B -c "
import pathlib
t=pathlib.Path('ROUND3_FREEZE_MANIFEST.txt').read_text().splitlines()
k=[i for i,l in enumerate(t) if l.endswith('experiments/110_round3_test/test_r3_ext.py')][0]
t[k]=('0' if t[k][0]!='0' else '1')+t[k][1:]
pathlib.Path('ROUND3_FREEZE_MANIFEST.txt').write_text('\n'.join(t)+'\n')"
tests T1 "a manifest exists and does not hold (the checksum of one PART 2 file is wrong)"
cp ../manifest_T_holds.txt ROUND3_FREEZE_MANIFEST.txt
echo "manifest that holds: $(shasum -a 256 ROUND3_FREEZE_MANIFEST.txt | cut -d' ' -f1)"
tests T2 "a manifest written with the command of protocol 8.3 that holds"
date

#!/bin/zsh
# Round 4, experiment 137: driver of the run stages (after the model of the round-3 driver
# notes/18_test_run_commands/step2to4_run.sh). DEVELOPMENT PHASE of round 4, 27 December 2026;
# run on development orbits only (config_rehearsal.json).
#
# Usage, from the campaign folder:
#   zsh experiments/137_round4_test/r4_drive.sh <config> step1 [workers]
#       (rehearsal: standins for every set;) predict, second_code, seal for every set in the
#       order of the config; then anchor.
#       Prints the seals and the SHA-256 of seals_anchor.json.
#   zsh experiments/137_round4_test/r4_drive.sh <config> step2 [workers]
#       neighbours, recheck, tables for every set; horizon_plan for every set; cost (the second
#       decision point); long, recheck_long, horizon_tables for every set.
#   zsh experiments/137_round4_test/r4_drive.sh <config> step3 [workers]
#       analyse for every set, then conclude (the hand-over to r4_analyse.py and r4_conclude.py).
#
# A test run needs R4_MANIFEST_SHA256 in the environment: the SHA-256 of ROUND4_FREEZE_MANIFEST.txt
# as it stands in LOGBOOK.md. step2 and step3 read the checksum of the anchor from
# <output root>/_drive/anchor.txt (one line). In a test run THE COORDINATOR writes that file from
# the console output of stage anchor at the time the seals and the checksum of the anchor go into
# LOGBOOK.md; this script does not write it. In a rehearsal step1 writes it.
#
# A finished stage is noted in <output root>/_drive/done.txt and is not started again by this
# script. A stage that ends with another exit code than 0 STOPS the script: the coordinator looks
# at the cause before the stage is started again (a job stage: at most three ends with jobs in
# error). A job stage that has ended three times with jobs in error is over by the rule of
# PROTOCOL_ROUND3.md 8.4: at the next start of this script it is noted as done WITHOUT being
# started a fourth time (r4_run.py would refuse that start in a test run), one line of the run
# log says so, and the later stages go on with the orbits that lack a neighbour as technical
# failures. Every start is one line of <output root>/_drive/runlog.tsv; console output goes to
# <output root>/_drive/console/. Nothing is computed by this script itself.
export PYTHONDONTWRITEBYTECODE=1; unset RFI_UNSEAL_LOCKBOX
PY=.env/bin/python; E=experiments/137_round4_test
C=$1; STEP=$2; W=${3:-5}
if [ ! -f "$C" ] || [ ! -f CHARTER.md ] || [ ! -d $E ]; then
  echo "usage (from the campaign folder): zsh $E/r4_drive.sh <config> step1|step2|step3 [workers]"; exit 2
fi
PHASE=$($PY -B -c "import json,sys; print(json.load(open(sys.argv[1]))['phase'])" $C)
ROOTDIR=$($PY -B -c "import json,sys; print(json.load(open(sys.argv[1]))['out_root'])" $C)
SETS=($($PY -B -c "import json,sys; c=json.load(open(sys.argv[1])); print(' '.join(c.get('order_of_sets') or list(c['sets'])))" $C))
MARG=()
if [ "$PHASE" = test ]; then
  if [ -z "$R4_MANIFEST_SHA256" ]; then echo "a test run needs R4_MANIFEST_SHA256 (the checksum of the manifest as it stands in LOGBOOK.md)"; exit 2; fi
  MARG=(--manifest-sha256 $R4_MANIFEST_SHA256)
fi
D=$ROOTDIR/_drive; L=$D/console; RUNLOG=$D/runlog.tsv; DONE=$D/done.txt
if [ "$PHASE" = test ] && [ ! -d "$D" ]; then
  # the first start of a test run: the pipeline itself must agree that the freeze holds before a folder is made
  $PY -B -c "import sys; sys.path.insert(0, '$E'); import r4_lib as RL; c, p, h = RL.load_config('$C'); RL.check_freeze(c, '$R4_MANIFEST_SHA256', p, h)" || exit 1
fi
mkdir -p $L; touch $DONE

run_stage() {  # stage set-or-RUN [extra arguments]
  local st=$1 s=$2; shift 2
  if grep -qx "$s $st" $DONE; then return 0; fi
  local t0=$(date -u +"%Y-%m-%d %H:%M:%S"); local log=$L/${st}_$s.$(date -u +%H%M%S).log
  case $st in neighbours|recheck|long|recheck_long)
    # a job stage that ended three times with jobs in error is over: it is not started a fourth time
    local over=$($PY -B -c "import sys; sys.path.insert(0, '$E'); import r4_lib as RL; s = RL.job_stage_state('$ROOTDIR/$s', '$st'); print('over_with_errors' if (not s['ended_without_error'] and s['ended_with_jobs_in_error'] >= RL.MAX_STARTS_THAT_END_WITH_JOBS_IN_ERROR) else 'go')" 2>/dev/null)
    if [ "$over" = over_with_errors ]; then
      echo "NOTE: stage $st of $s has ended three times with jobs in error and is over; it is not started again. The later stages go on; an orbit that lacks a neighbour is a technical failure. LOG THIS."
      printf '%s\t%s\t%s\t%s\tworkers=%s\texit=%s\t%s\n' "$t0" "$(date -u +"%H:%M:%S")" "$s" "$st" "$W" "not started" "over after three ends with jobs in error; noted as done by the driver" >> $RUNLOG
      echo "$s $st" >> $DONE
      return 0
    fi;;
  esac
  local sarg=(); if [ "$s" != RUN ]; then sarg=(--set $s); fi
  nice -n 5 $PY -B $E/r4_run.py --config $C --stage $st $sarg --workers $W $MARG "$@" > $log 2>&1
  local rc=$?; local extra=""
  case $st in
    seal)           extra="$(grep -h '^SEAL of set' $log | tail -1)";;
    anchor)         extra="$(grep -h '^SHA-256 of seals_anchor.json' $log | tail -1 | sed 's/ (write.*)//')";;
    neighbours)     extra="sha256(neighbours.jsonl)=$(shasum -a 256 $ROOTDIR/$s/neighbours.jsonl 2>/dev/null | cut -d' ' -f1)";;
    recheck)        extra="sha256(recheck_tol.jsonl)=$(shasum -a 256 $ROOTDIR/$s/recheck_tol.jsonl 2>/dev/null | cut -d' ' -f1)";;
    long)           extra="sha256(neighbours_long.jsonl)=$(shasum -a 256 $ROOTDIR/$s/neighbours_long.jsonl 2>/dev/null | cut -d' ' -f1)";;
    recheck_long)   extra="sha256(recheck_long.jsonl)=$(shasum -a 256 $ROOTDIR/$s/recheck_long.jsonl 2>/dev/null | cut -d' ' -f1)";;
    tables)         extra="sha256(orbit_table.csv)=$(shasum -a 256 $ROOTDIR/$s/orbit_table.csv 2>/dev/null | cut -d' ' -f1)";;
    horizon_plan)   extra="sha256(horizon_plan.json)=$(shasum -a 256 $ROOTDIR/$s/horizon_plan.json 2>/dev/null | cut -d' ' -f1)";;
    cost)           extra="sha256(cost_after_main.json)=$(shasum -a 256 $ROOTDIR/cost_after_main.json 2>/dev/null | cut -d' ' -f1)";;
    horizon_tables) extra="sha256(horizon_table.csv)=$(shasum -a 256 $ROOTDIR/$s/horizon_table.csv 2>/dev/null | cut -d' ' -f1)";;
    analyse)        extra="$(grep -h "^set $s:" $log | tail -1)";;
    conclude)       extra="$(grep -h '^conclusion:' $log | tail -1)";;
  esac
  printf '%s\t%s\t%s\t%s\tworkers=%s\texit=%s\t%s\n' "$t0" "$(date -u +"%H:%M:%S")" "$s" "$st" "$W" "$rc" "$extra" >> $RUNLOG
  if [ $rc -ne 0 ]; then echo "STOP: stage $st of $s ended with exit code $rc (see $log)"; tail -3 $log; exit $rc; fi
  echo "$s $st" >> $DONE
}

case $STEP in
  step1)
    if [ "$PHASE" != test ]; then for s in $SETS; do run_stage standins $s; done; fi      # rehearsal: the stand-in lists
    for s in $SETS; do run_stage predict $s; run_stage second_code $s; run_stage seal $s; done
    run_stage anchor RUN
    grep -h '^SEAL of set' $L/seal_*.log | sort -u
    grep -h '^SHA-256 of seals_anchor.json' $L/anchor_RUN.*.log | tail -1
    if [ "$PHASE" != test ]; then shasum -a 256 $ROOTDIR/seals_anchor.json | cut -d' ' -f1 > $D/anchor.txt; fi
    echo "step 1 done. Test run: write the seals and the checksum of the anchor into LOGBOOK.md, then the checksum into $D/anchor.txt."
    ;;
  step2|step3)
    if [ ! -s $D/anchor.txt ]; then echo "STOP: $D/anchor.txt does not exist (the checksum of seals_anchor.json, written when it goes into LOGBOOK.md)"; exit 2; fi
    A=$(head -1 $D/anchor.txt | tr -d ' \n')
    if [ $STEP = step2 ]; then
      for s in $SETS; do run_stage neighbours $s --anchor $A; run_stage recheck $s --anchor $A; run_stage tables $s --anchor $A; done
      for s in $SETS; do run_stage horizon_plan $s --anchor $A; done
      run_stage cost RUN --anchor $A
      for s in $SETS; do run_stage long $s --anchor $A; run_stage recheck_long $s --anchor $A; run_stage horizon_tables $s --anchor $A; done
      echo "step 2 done."
    else
      for s in $SETS; do run_stage analyse $s --anchor $A; done
      run_stage conclude RUN --anchor $A
      echo "step 3 done."
    fi
    ;;
  *) echo "unknown step $STEP (step1, step2 or step3)"; exit 2;;
esac

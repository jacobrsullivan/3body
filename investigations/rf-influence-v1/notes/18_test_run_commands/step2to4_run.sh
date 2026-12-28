#!/bin/zsh
# Round 3, protocol 8.4 steps 2 to 4: neighbour runs, second measurements, re-check, tables,
# analysis, overall conclusion. Written and started by the coordinator after the six seals
# were logged (LOGBOOK.md). Usage, from the campaign folder:
#   zsh notes/18_test_run_commands/step2to4_run.sh
# The seals are read from notes/18_test_run_commands/seals.txt (lines "<set> <seal>"), which
# the coordinator wrote from the console output of step 1 at the time the seals went into
# LOGBOOK.md. A finished stage is noted in done.txt and is not started again by this script.
# A job stage that ends with jobs in error STOPS this script: the coordinator looks at the
# cause before the stage is started again (at most three such ends; protocol 8.4).
export PYTHONDONTWRITEBYTECODE=1; unset RFI_UNSEAL_LOCKBOX
PY=.env/bin/python; E=experiments/110_round3_test; C=$E/config_round3.json
W=10
D=notes/18_test_run_commands; L=$D/console; RUNLOG=$D/runlog.tsv; DONE=$D/done.txt
T=results/110_round3_test/test_run
touch $DONE
seal_of() { awk -v s="$1" '$1==s {print $2}' $D/seals.txt; }
run_stage() {  # set stage [workers-flag]
  local s=$1 st=$2; local S=$(seal_of $s)
  if grep -qx "$s $st" $DONE; then return 0; fi
  local t0=$(date -u +"%Y-%m-%d %H:%M:%S"); local log=$L/${st}_$s.$(date -u +%H%M%S).log
  if [ "$st" = tables ] || [ "$st" = analyse ]; then
    nice -n 5 $PY -B $E/r3_run.py --config $C --set $s --stage $st --seal $S > $log 2>&1
  else
    nice -n 5 $PY -B $E/r3_run.py --config $C --set $s --stage $st --workers $W --seal $S > $log 2>&1
  fi
  local rc=$?; local extra=""
  case $st in
    neighbours) extra="sha256(neighbours.jsonl)=$(shasum -a 256 $T/$s/neighbours.jsonl 2>/dev/null | cut -d' ' -f1)";;
    second)     extra="sha256(neighbours_long.jsonl)=$(shasum -a 256 $T/$s/neighbours_long.jsonl 2>/dev/null | cut -d' ' -f1)";;
    recheck)    extra="sha256(recheck_tol.jsonl)=$(shasum -a 256 $T/$s/recheck_tol.jsonl 2>/dev/null | cut -d' ' -f1)";;
    tables)     extra="sha256(orbit_table.csv)=$(shasum -a 256 $T/$s/orbit_table.csv 2>/dev/null | cut -d' ' -f1)";;
    analyse)    extra="$(grep -h 'verdict of the set' $log | tail -1)";;
  esac
  printf '%s\t%s\t%s\t%s\tworkers=%s\texit=%s\t%s\n' "$t0" "$(date -u +"%H:%M:%S")" "$s" "$st" "$W" "$rc" "$extra" >> $RUNLOG
  if [ $rc -ne 0 ]; then echo "STOP: stage $st of set $s ended with exit code $rc (see $log)"; exit $rc; fi
  echo "$s $st" >> $DONE
}
for s in A D C2 L H U; do
  run_stage $s neighbours
  if [ $s = D ] || [ $s = U ]; then run_stage $s second; fi
  run_stage $s recheck
done
for s in A D C2 L H U; do
  run_stage $s tables
  run_stage $s analyse
done
t0=$(date -u +"%Y-%m-%d %H:%M:%S")
nice -n 5 $PY -B $E/r3_analyse.py --conclude --config $C > $L/conclude.$(date -u +%H%M%S).log 2>&1
rc=$?
printf '%s\t%s\tall\tconclude\t-\texit=%s\n' "$t0" "$(date -u +"%H:%M:%S")" "$rc" >> $RUNLOG
echo "steps 2 to 4 done, conclude exit $rc"

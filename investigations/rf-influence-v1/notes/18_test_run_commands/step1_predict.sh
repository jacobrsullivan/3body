#!/bin/zsh
# Round 3, protocol 8.4 step 1: predictions of all six sets before any neighbour run.
# Written and started by the coordinator after the freeze (LOGBOOK.md entry 19).
# Usage, from the campaign folder: zsh notes/18_test_run_commands/step1_predict.sh
export PYTHONDONTWRITEBYTECODE=1; unset RFI_UNSEAL_LOCKBOX
PY=.env/bin/python; E=experiments/110_round3_test; C=$E/config_round3.json
M=d388f8ac7f0cc9db6387a89bd208d27f954ffbad6b743522338d4f98ad9930eb
W=10
L=notes/18_test_run_commands/console; RUNLOG=notes/18_test_run_commands/runlog.tsv
for s in A D C2 L H U; do
  t0=$(date -u +"%Y-%m-%d %H:%M:%S")
  nice -n 5 $PY -B $E/r3_run.py --config $C --set $s --stage predict --workers $W --manifest-sha256 $M > $L/predict_$s.$(date -u +%H%M%S).log 2>&1
  rc=$?
  printf '%s\t%s\t%s\tpredict\tworkers=%s\texit=%s\n' "$t0" "$(date -u +"%H:%M:%S")" "$s" "$W" "$rc" >> $RUNLOG
  if [ $rc -ne 0 ]; then echo "STOP: stage predict of set $s ended with exit code $rc"; exit $rc; fi
done
echo "step 1 done"

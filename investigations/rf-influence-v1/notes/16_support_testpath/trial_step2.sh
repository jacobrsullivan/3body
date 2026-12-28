#!/bin/zsh
# DEVELOPMENT PHASE (26 December 2026, before the round-3 freeze). Nothing here is a test result.
# Steps 2 to 4 of PROTOCOL_ROUND3.md section 8.4 in a scratch mirror, on DEVELOPMENT sets that carry
# the names A, D, C2, L, H, U. The seals are read from the console log of step 1, as the
# coordinator will read them from LOGBOOK.md.
#   zsh trial_step2.sh <mirror folder> <console log of step 1> [workers]
cd "$1" || exit 9
. ../support/env.sh || exit 9
LOG1=$2; W=${3:-8}
echo "DEVELOPMENT PHASE trial in a scratch mirror (T = $PY -B $E/trial_main.py); M=$M; workers $W"; date
for s in A D C2 L H U; do
  seal=$(grep "^SEAL of set $s " $LOG1 | head -1 | sed 's/.*: //')
  echo; echo "################ set $s, seal as logged: $seal"
  run /usr/bin/time -p $PY -B $E/trial_main.py --config $C --set $s --stage neighbours --workers $W --seal $seal
  if [ $s = D ] || [ $s = U ]; then run /usr/bin/time -p $PY -B $E/trial_main.py --config $C --set $s --stage second --workers $W --seal $seal; fi
  run /usr/bin/time -p $PY -B $E/trial_main.py --config $C --set $s --stage recheck --workers $W --seal $seal
  run T --config $C --set $s --stage tables --seal $seal
  run T --config $C --set $s --stage analyse --seal $seal
done
echo; echo "################ overall conclusion"
run $PY -B $E/r3_analyse.py --conclude --config $C
date

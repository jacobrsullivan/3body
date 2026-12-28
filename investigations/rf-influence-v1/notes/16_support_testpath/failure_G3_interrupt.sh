#!/bin/zsh
# DEVELOPMENT PHASE (26 December 2026, before the round-3 freeze). Nothing here is a test result.
# An interrupted neighbour stage, resumed with the same command, through r3_run.main() in a scratch
# mirror, on the DEVELOPMENT set that carries the name L (6 orbits, 2,496 neighbour jobs). The stage
# is started in its own process group and the whole group is ended with SIGKILL after some seconds.
#   zsh failure_G3_interrupt.sh <mirror folder> <console log of step 1> <seconds before the kill> [workers]
cd "$1" || exit 9
. ../support/env.sh || exit 9
LOG1=$2; WAIT=$3; W=${4:-8}
TR=results/110_round3_test/test_run
seal() { grep "^SEAL of set $1 " $LOG1 | head -1 | sed 's/.*: //'; }
echo "DEVELOPMENT PHASE trial in a scratch mirror; M=$M; workers $W"; date
rm -rf $TR/L; cp -R ../snapshot_after_predict/L $TR/L
CMD=($PY -B $E/trial_main.py --config $C --set L --stage neighbours --workers $W --seal $(seal L))
echo "\$ $CMD   (own process group; SIGKILL to the group after $WAIT s)"
$PY -B -c "import os,sys; os.setsid(); os.execv(sys.argv[1], sys.argv[1:])" $CMD &
PID=$!
sleep $WAIT
kill -KILL -- -$PID; wait $PID 2>/dev/null; echo "[killed; exit=$?]"
sleep 1
echo "processes of the killed group still alive: $(ps -Ao pgid | grep -c "^ *$PID\$")"
N=$(wc -l < $TR/L/neighbours.jsonl | tr -d ' ')
echo "neighbours.jsonl after the kill: $N lines; last byte is a newline: $([ "$(tail -c 1 $TR/L/neighbours.jsonl | xxd -p)" = 0a ] && echo yes || echo no)"
echo "-- stage_starts.jsonl"; cat $TR/L/stage_starts.jsonl | tail -3
echo "-- stages.jsonl holds $(grep -c '"stage": "neighbours"' $TR/L/stages.jsonl) line(s) for the stage neighbours"
echo "# cut the last line in half as well, as a kill in the middle of a write would leave it"
$PY -B -c "
import pathlib
p=pathlib.Path('$TR/L/neighbours.jsonl'); b=p.read_bytes(); k=b.rstrip(b'\n').rfind(b'\n'); p.write_bytes(b[:k+1+ (len(b)-k)//2]); print('file cut from', len(b), 'to', k+1+(len(b)-k)//2, 'bytes')"
echo "# resume: the same command"
run /usr/bin/time -p $CMD
echo "neighbours.jsonl after the resume: $(wc -l < $TR/L/neighbours.jsonl | tr -d ' ') lines"
echo "-- stage_starts.jsonl"; cat $TR/L/stage_starts.jsonl | tail -3
echo "-- stages.jsonl, lines of the stage neighbours"; grep '"stage": "neighbours"' $TR/L/stages.jsonl | cut -c1-330
ls $TR/L
date

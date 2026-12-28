#!/bin/sh
# Runs the second code on the 855 development orbits and the 24 stand-ins and
# writes the two tables with their SHA-256.  No file of the library is read.
# Usage: sh run_all.sh [workers]     (default 3: three workers and the parent)
# Third run (r4second 1.2, 27 December 2026): the tables of the two earlier
# runs are kept beside the new ones with _round1 and _round2 in their names.
set -e
ROOT=/Users/bob/Developer/3body/wp1-wp4-demo-v1/investigations/rf-influence-v1
CODE=$ROOT/experiments/136_round4_second_code/code
IN=$ROOT/results/136_round4_second_code/inputs
OUT=$ROOT/results/136_round4_second_code/second
W=${1:-3}
mkdir -p $OUT
export PYTHONDONTWRITEBYTECODE=1
cd $CODE
date "+started %Y-%m-%d %H:%M:%S" > $OUT/WRITTEN_AT.txt
$ROOT/.env/bin/python -B r4second.py --input $IN/dev_prep.jsonl --output $OUT/dev_second.csv --workers $W 2> $OUT/dev_second.log
$ROOT/.env/bin/python -B r4second.py --input $IN/standin_prep.jsonl --output $OUT/standin_second.csv --workers $W 2> $OUT/standin_second.log
cd $OUT
shasum -a 256 dev_second.csv standin_second.csv > SHA256.txt
# the tables of the earlier runs (code versions 1.0 and 1.1), kept beside the new ones
for f in dev_second_round2.csv standin_second_round2.csv dev_second_round1.csv standin_second_round1.csv; do
  if [ -f $f ]; then shasum -a 256 $f >> SHA256.txt; fi
done
( cd $CODE && shasum -a 256 r4second.py ) | sed 's#r4second.py#../../../experiments/136_round4_second_code/code/r4second.py#' >> SHA256.txt
( cd $IN && shasum -a 256 dev_prep.jsonl standin_prep.jsonl ) | sed 's#  #  ../inputs/#' >> SHA256.txt
date "+written %Y-%m-%d %H:%M:%S" >> WRITTEN_AT.txt

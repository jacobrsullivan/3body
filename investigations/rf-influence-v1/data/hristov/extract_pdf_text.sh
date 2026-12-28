#!/bin/bash
# Turn the small PDF tables/explanations into plain text with poppler's `pdftotext -layout`.
# Output goes to data/raw/hristov/_derived/ (git-ignored, re-creatable).  The loader reads the
# stability-angle tables of the 821 and 462 databases from these text files, because the source
# publishes those angles only as PDF.  Run after download.sh.
set -eu
HERE="$(cd "$(dirname "$0")" && pwd)"
RAW="$HERE/../raw/hristov"
OUT="$RAW/_derived"
mkdir -p "$OUT"
conv () { pdftotext -layout "$RAW/$1" "$OUT/$2"; echo "$1 -> _derived/$2"; }
conv 3body821/pdffiles/table_all.pdf      3body821_table_all.txt
conv 3body821/pdffiles/table_ls.pdf       3body821_table_ls.txt
conv 3body821/pdffiles/table_2n.pdf       3body821_table_2n.txt
conv 3bodychor462/pdffiles/table_all.pdf  3bodychor462_table_all.txt
conv 3bodychor462/pdffiles/table_eig.pdf  3bodychor462_table_eig.txt
conv 3bodychor462/pdffiles/table_pairs.pdf 3bodychor462_table_pairs.txt
conv 3body123/pdffiles/table.pdf          3body123_table.txt
conv 3bodychor164/stability.pdf           3bodychor164_stability.txt
conv 3bodysym4860/syzygies.pdf            3bodysym4860_syzygies.txt
conv 3bodyeuler/400_thousand.pdf          3bodyeuler_400_thousand.txt
pdftotext -v 2>&1 | head -1 > "$OUT/_pdftotext_version.txt"

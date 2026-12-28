#!/bin/sh
# Fetch the published tables used by tables_check.py and omega_index.py into ./tables (about 6 MB).
# Source: Sofia University database pages cited in the note (db2.fmi.uni-sofia.bg). Fetched 2026-12-24.
set -e
mkdir -p tables && cd tables
B=https://db2.fmi.uni-sofia.bg
g() { curl -sL -A "research-client/1.0" --max-time 300 -o "$2" "$B/$1"; }
g 3bodystab971/res_eig_angles.txt      stab_eig.txt
g 3bodystab971/syzygies971.txt         stab_syz.txt
g 3bodystab971/ics_971_100_num.txt     stab_ics_num.txt
g 3bodystab971/Broucke_num.txt         stab_Broucke.txt
g 3bodystab971/Eight_num.txt           stab_Eight.txt
g 3bodystab971/Intermediate_Moth_num.txt stab_Intermediate_Moth.txt
g 3bodystab971/Shubart_S_num.txt       stab_Shubart_S.txt
g 3bodysym4860/res_eigen.txt           sym_eig.txt
g 3body821/datafiles/all_150_digits.txt sat_all.txt
g 3body821/pdffiles/table_2n.pdf       sat_pairs.pdf
g 3bodychor462/datafiles/digits180.txt chor_all.txt
g 3bodychor462/pdffiles/table_pairs.pdf chor_pairs.pdf
pdftotext -layout sat_pairs.pdf sat_pairs.txt
pdftotext -layout chor_pairs.pdf chor_pairs.txt
shasum -a 256 *.txt *.pdf

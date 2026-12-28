#!/bin/bash
# Re-download the Sofia (Hristov et al.) three-body databases into data/raw/hristov/.
# Usage: bash data/hristov/download.sh            (from the investigation root, or anywhere)
# Writes a tab-separated log data/raw/hristov/_download_log.tsv:
#   url <TAB> relative local path <TAB> http code <TAB> UTC retrieval time
# build_manifest.py then turns the log into MANIFEST.json (bytes, sha256).
# Pictures and animation archives are deliberately skipped (see PROVENANCE.md).
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
RAW="$HERE/../raw/hristov"
BASE="https://db2.fmi.uni-sofia.bg"
UA="research-client/1.0"
LOG="$RAW/_download_log.tsv"
mkdir -p "$RAW"
: > "$LOG"

get () {  # get <url path> <local relative path>
  local url="$BASE/$1" out="$RAW/$2"
  mkdir -p "$(dirname "$out")"
  local code
  code=$(curl -sSL --retry 3 --retry-delay 2 -A "$UA" -o "$out" -w "%{http_code}" "$url")
  printf "%s\t%s\t%s\t%s\n" "$url" "$2" "$code" "$(date -u +%Y-%m-%dT%H:%M:%SZ)" >> "$LOG"
  if [ "$code" != "200" ]; then echo "FAILED $code $url" >&2; fi
}

get "" "index.html"
for s in 3bodystab971 3bodysym4860 3bodyeuler 3bodyfree 3body821 3bodychor164 3bodychor462 3body123; do
  get "$s/" "$s/index.html"
done

for f in ics_971_100.txt ics_971_100_num.txt res_eig_angles.txt syzygies971.txt \
         Shubart_S_num.txt Intermediate_Moth_num.txt Eight_num.txt Broucke_num.txt; do
  get "3bodystab971/$f" "3bodystab971/$f"; done

for f in euler_100_4860.txt free_100_4860.txt res_eigen.txt res_exponents.txt syzygies.txt syzygies.pdf; do
  get "3bodysym4860/$f" "3bodysym4860/$f"; done

for f in 100_12431.txt add_332_100.txt 100_free.txt 100_stable.txt syz_12431.txt eigenvalues_12431.txt \
         400_thousand.pdf 60digits.txt; do
  get "3bodyeuler/$f" "3bodyeuler/$f"; done

for f in supplement.pdf sol_80.txt sd_80.txt res_eigen.txt res_exponents.txt; do
  get "3bodyfree/$f" "3bodyfree/$f"; done

for f in pdffiles/table_all.pdf pdffiles/table_ls.pdf pdffiles/table_2n.pdf datafiles/all_150_digits.txt; do
  get "3body821/$f" "3body821/$f"; done

for f in triv_180.txt nontriv_180.txt words_triv.txt words_nontriv.txt eig_t.txt eig_nt.txt stability.pdf; do
  get "3bodychor164/$f" "3bodychor164/$f"; done

for f in pdffiles/table_all.pdf pdffiles/table_eig.pdf pdffiles/table_pairs.pdf datafiles/digits180.txt; do
  get "3bodychor462/$f" "3bodychor462/$f"; done

for f in pdffiles/table.pdf datafiles/all_150_digits_123.txt; do
  get "3body123/$f" "3body123/$f"; done

# Per-solution text files (one small file per orbit; redundant with the aggregate files,
# kept so the redundancy can be checked).  One request at a time.
i=1; while [ $i -le 236 ]; do get "3bodyfree/table/data$i.txt" "3bodyfree/table/data$i.txt"; i=$((i+1)); done
i=1; while [ $i -le 821 ]; do get "3body821/datafiles/sol$i.txt" "3body821/datafiles/sol$i.txt"; i=$((i+1)); done
i=1; while [ $i -le 462 ]; do get "3bodychor462/datafiles/sol$i.txt" "3bodychor462/datafiles/sol$i.txt"; i=$((i+1)); done
i=1; while [ $i -le 123 ]; do get "3body123/datafiles/sol$i.txt" "3body123/datafiles/sol$i.txt"; i=$((i+1)); done
echo "done: $(wc -l < "$LOG") requests logged in $LOG"

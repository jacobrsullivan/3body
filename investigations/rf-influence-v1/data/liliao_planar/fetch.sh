#!/bin/bash
# Re-download every raw file of source "liliao_planar" and rebuild MANIFEST.json.
# Usage: bash data/liliao_planar/fetch.sh        (run from anywhere; needs curl, shasum, python3)
# All catalogue files are pinned to one commit of github.com/sjtu-liao/three-body so the URLs are immutable.
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"                 # investigation root
RAW="$ROOT/data/raw/liliao_planar"
UA="research-client/1.0"
COMMIT="b96b0193579a9952299d710ed616f529bb7cf898"   # HEAD of branch main on 2026-12-24 (commit date 2026-02-15T11:11:59Z)
RAWBASE="https://raw.githubusercontent.com/sjtu-liao/three-body/$COMMIT"
mkdir -p "$RAW/papers" "$RAW/arxiv"
TSV="$RAW/.manifest.tsv"; : > "$TSV"

get () {  # get <url> <path relative to RAW> <role>
  local url="$1" rel="$2" role="$3" code
  code=$(curl -sL -m 300 -A "$UA" -o "$RAW/$rel" -w "%{http_code}" "$url")
  local ts; ts=$(date -u +%Y-%m-%dT%H:%M:%SZ)
  if [ "$code" != "200" ]; then echo "FAILED $code $url" >&2; rm -f "$RAW/$rel"; return 1; fi
  local bytes sha
  bytes=$(wc -c < "$RAW/$rel" | tr -d ' ')
  sha=$(shasum -a 256 "$RAW/$rel" | cut -d' ' -f1)
  printf '%s\t%s\t%s\t%s\t%s\t%s\n' "$url" "data/raw/liliao_planar/$rel" "$bytes" "$sha" "$ts" "$role" >> "$TSV"
  echo "ok $bytes $rel"
}

# --- catalogue tables (the numbers live in the *-pictures.md files, the words in the *-free-group-word.md files)
get "$RAWBASE/README.md"                                   README.md                                   "repository README (description, papers, links)"
get "$RAWBASE/three-body-pictures.md"                      three-body-pictures.md                      "equal695: v1, v2, T, T*, Lf per orbit"
get "$RAWBASE/three-body-free-group-word.md"               three-body-free-group-word.md               "equal695: free-group word per orbit"
get "$RAWBASE/three-body-unequal-mass-pictures.md"         three-body-unequal-mass-pictures.md         "unequal1349: m3, v1, v2, T, T*, Lf per orbit"
get "$RAWBASE/three-body-unequal-mass-free-group-word.md"  three-body-unequal-mass-free-group-word.md  "unequal1349: free-group word per orbit"
get "$RAWBASE/free-fall-3b-pictures.md"                    free-fall-3b-pictures.md                    "freefall316: masses, x, y, T per orbit"
get "$RAWBASE/free-fall-3b-free-group-word.md"             free-fall-3b-free-group-word.md             "freefall316: free-group word per orbit"
# --- listings (prove that data/, unequal-mass-data/, free-fall-data/ hold only PNG pictures; pin the commit)
get "https://api.github.com/repos/sjtu-liao/three-body/git/trees/$COMMIT?recursive=1" repo_tree_recursive.json "recursive listing of the whole repository at the pinned commit"
get "https://api.github.com/repos/sjtu-liao/three-body/commits?per_page=5&sha=main"   repo_commits_main.json   "last 5 commits of branch main at retrieval time"
get "https://api.github.com/repos/sjtu-liao/three-body"                               repo_metadata.json       "repository metadata (licence field, dates)"
# --- papers, as distributed by the authors in the same repository (read for parametrisation and stability statements)
get "$RAWBASE/paper/2017-SCPMA-3body.pdf" papers/2017-SCPMA-3body.pdf "Li & Liao 2017 (equal695) journal PDF"
get "$RAWBASE/paper/2018-PASJ-3body.pdf"  papers/2018-PASJ-3body.pdf  "Li, Jing & Liao 2018 (unequal1349) journal PDF; Table 1 and Sect. 4 hold the only stability statements"
get "$RAWBASE/paper/2019-NA-3body.pdf"    papers/2019-NA-3body.pdf    "Li & Liao 2019 (freefall316) journal PDF"
# --- arXiv source of the unequal-mass paper: its TeX tables are an independent copy of the 1349 rows (cross-check)
get "https://arxiv.org/e-print/1709.04775v1" arxiv/arXiv-1709.04775v1.tar.gz "arXiv v1 source (TeX with all 1349 rows, no stability columns)"

# --- NOT fetched here (see PROVENANCE.md, section "Stability information"):
#     the PASJ supplementary-data PDF "psy057_supplement_files.pdf" (Tables S I-LXXXVI of Li, Jing & Liao 2018),
#     the only place where stability (S/M/U, nu1, nu2, mu) of the 1349 unequal-mass orbits is recorded.
#     It is not in the GitHub repository; the publisher page (doi:10.1093/pasj/psy057, "Supplementary data")
#     refuses scripted clients. If the owner obtains it, put the PDF at
#         data/raw/liliao_planar/papers/psy057_supplement_files.pdf
#     and its text layer (pdftotext -layout) at
#         data/raw/liliao_planar/papers/psy057_supplement_files.layout.txt
#     loader.py then attaches the stability columns automatically.

python3 - "$TSV" "$HERE/MANIFEST.json" "$COMMIT" <<'PY'
import sys, json
tsv, out, commit = sys.argv[1:4]
files = []
for line in open(tsv, encoding="utf-8"):
    url, path, nbytes, sha, ts, role = line.rstrip("\n").split("\t")
    files.append({"url": url, "local_path": path, "bytes": int(nbytes), "sha256": sha,
                  "retrieved_utc": ts, "role": role})
json.dump({"source": "liliao_planar",
           "repository": "https://github.com/sjtu-liao/three-body",
           "pinned_commit": commit,
           "local_path_relative_to": "investigation root (the folder holding CHARTER.md)",
           "n_files": len(files), "files": files}, open(out, "w", encoding="utf-8"), indent=1)
print("wrote", out, len(files), "files")
PY
rm -f "$TSV"

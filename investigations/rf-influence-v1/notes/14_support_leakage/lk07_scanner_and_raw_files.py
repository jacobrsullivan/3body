"""Red-team check (leakage lens), DEVELOPMENT PHASE. (a) Does the text search that the pipeline uses for its exclusion
check see the ids held in parquet files? (development ids only) (b) Do the raw catalogue files equal the checksums of
data/liliao_large/MANIFEST.json? (files are hashed, not read) Prints counts only."""
import sys, re, glob, json, hashlib, os, pathlib
sys.dont_write_bytecode = True
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'experiments/110_round3_test'))
import r3_sets as S
import pyarrow.parquet as pq
print("DEVELOPMENT PHASE red-team check: development ids only; raw files are hashed, not read")
fam = {'nonhier135445': 'liliao_large/nonhier135445', 'roadmap_case1': 'liliao_large/roadmap_case1', 'roadmap_case2': 'liliao_large/roadmap_case2'}
tot = [0, 0]
for f in sorted(glob.glob(str(ROOT/'results/**/*.parquet'), recursive=True)):
    t = pq.read_table(f); vals = set()
    for name in t.column_names:
        ty = str(t.column(name).type)
        if 'string' in ty or 'dictionary' in ty:
            vals |= {str(v) for v in t.column(name).unique().to_pylist() if v is not None}
    for k, key in fam.items():
        rx = re.compile(S.ID_PATTERNS[key]); seen = S.scan_ids(f, rx); true = {v for v in vals if rx.fullmatch(v.encode())}
        if true:
            tot[0] += len(true); tot[1] += len(true - seen)
            print(f'{os.path.relpath(f, ROOT)} | {k} | ids in the file {len(true)} | seen by the text search {len(true & seen)}')
print('ids held in parquet files (summed over files):', tot[0], '; not seen by the text search:', tot[1])
m = json.load(open(ROOT/'data/liliao_large/MANIFEST.json'))
ok = 0
for e in m['files']:
    h = hashlib.sha256()
    with open(ROOT/e['local_path'], 'rb') as fh:
        for buf in iter(lambda: fh.read(1 << 22), b''):
            h.update(buf)
    ok += h.hexdigest() == e['sha256']
print('raw files of liliao_large listed in MANIFEST.json:', len(m['files']), '; equal to their SHA-256 now:', ok)
src = (ROOT/'data/liliao_large/loader.py').read_text()
print('the loader mentions hashlib or computes a checksum:', 'hashlib' in src or 'sha256(' in src)

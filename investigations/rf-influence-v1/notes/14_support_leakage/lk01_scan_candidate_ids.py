"""Red-team check (leakage lens), DEVELOPMENT PHASE; nothing here is a test result. Red-team scan (ids only): which files under the campaign folder name a candidate of A, D or C2.
Prints file names and counts, never an id. Reads no sealed folder, no raw catalogue, not the prograde folder."""
import sys, re, json, gzip, pathlib, io, collections
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
print("DEVELOPMENT PHASE red-team check: ids and file names only; counts are printed, never an id of a catalogue orbit")
A = json.load(open(ROOT/'results/102_round3_sets/A_candidates.json'))
A_sample = set(); A_listed = set()
for n, s in A['strata'].items():
    A_sample |= set(s['proposed_sample'])
    A_listed |= {r['id'] for r in s['candidates_in_draw_order']}
D = set(json.load(open(ROOT/'results/102_round3_sets/D_candidates.json'))['candidates_in_draw_order'])
C2 = set(json.load(open(ROOT/'results/110_round3_test/sets/C2_candidates.json'))['candidates_in_draw_order'])
print('sizes: A sample', len(A_sample), 'A listed', len(A_listed), 'D', len(D), 'C2', len(C2))
# patterns: id with ':' or with '_' / other separator in place of ':' (file names)
pat = re.compile(rb'liliao_large[:_/\-](nonhier135445|roadmap_case1|roadmap_case2)[:_/\-](\d+\.\d{3,4}_\d+\.\d{3,4})')
def norm(m):
    return ('liliao_large:%s:%s' % (m.group(1).decode(), m.group(2).decode()))
def scan_bytes(b):
    return {norm(m) for m in pat.finditer(b)}
def scan_file(p):
    ids = set()
    ids |= scan_bytes(str(p).encode())
    suf = p.suffix.lower()
    try:
        if suf == '.parquet':
            import pyarrow.parquet as pq
            t = pq.read_table(p)
            for name in t.column_names:
                col = t.column(name)
                ty = str(col.type)
                if 'string' in ty or 'dictionary' in ty or 'binary' in ty:
                    vals = col.to_pylist()
                    ids |= scan_bytes('\n'.join(str(v) for v in vals if v is not None).encode())
            ids |= scan_bytes(str(t.schema).encode())
        elif suf in ('.npz', '.npy'):
            d = np.load(p, allow_pickle=False)
            arrs = d.items() if hasattr(d, 'items') else [('a', d)]
            for k, a in arrs:
                ids |= scan_bytes(str(k).encode())
                if a.dtype.kind in ('U', 'S'):
                    ids |= scan_bytes('\n'.join(str(x) for x in a.ravel().tolist()).encode())
        elif suf == '.gz':
            with gzip.open(p, 'rb') as f:
                tail = b''
                while True:
                    buf = f.read(1 << 24)
                    if not buf: break
                    ids |= scan_bytes(tail + buf); tail = buf[-80:]
        if suf not in ('.gz',):
            with open(p, 'rb') as f:
                tail = b''
                while True:
                    buf = f.read(1 << 24)
                    if not buf: break
                    ids |= scan_bytes(tail + buf); tail = buf[-80:]
    except Exception as exc:
        print('  ERR', p.relative_to(ROOT), repr(exc)[:100])
    return ids
skip_dirs = ('.env', 'env')
rows = []
n = 0
for top in ['results', 'experiments', 'notes', 'data', 'src', 'tests']:
    for p in sorted((ROOT/top).rglob('*')):
        if not p.is_file(): continue
        rel = str(p.relative_to(ROOT))
        if '/sealed/' in rel or rel.startswith('data/raw/') or '/prograde/' in rel or '__pycache__' in rel: continue
        n += 1
        ids = scan_file(p)
        if not ids: continue
        h = (len(ids & A_sample), len((ids & A_listed) - A_sample), len(ids & D), len(ids & C2))
        if any(h):
            rows.append((rel, len(ids), h))
for p in sorted(ROOT.glob('*')):
    if p.is_file():
        ids = scan_file(p)
        h = (len(ids & A_sample), len((ids & A_listed) - A_sample), len(ids & D), len(ids & C2))
        if any(h): rows.append((p.name, len(ids), h))
print('files scanned', n)
print('file | ids named | A sample hit | A listed-not-sample hit | D hit | C2 hit')
for r in rows:
    print(r[0], '|', r[1], '|', *r[2])

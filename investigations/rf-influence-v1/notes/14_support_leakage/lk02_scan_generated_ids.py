"""Red-team check (leakage lens), DEVELOPMENT PHASE; nothing here is a test result. Which files name ids of generated families; counts per id class. No id printed except the class prefix."""
import re, pathlib, collections, json, gzip
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
print("DEVELOPMENT PHASE red-team check: ids and file names only; counts are printed, never an id of a catalogue orbit")
pat = re.compile(rb'\b((?:lag|hier|hpro)\d{3})[-_:]([A-Za-z]+)(\d+)')
tot = collections.defaultdict(lambda: collections.defaultdict(set))
for top in ['results', 'experiments', 'notes', 'data', 'src', 'tests']:
    for p in sorted((ROOT/top).rglob('*')):
        if not p.is_file(): continue
        rel = str(p.relative_to(ROOT))
        if '/sealed/' in rel or rel.startswith('data/raw/') or '__pycache__' in rel: continue
        try:
            if p.suffix == '.parquet':
                import pyarrow.parquet as pq
                t = pq.read_table(p)
                b = b''
                for name in t.column_names:
                    ty = str(t.column(name).type)
                    if 'string' in ty or 'dictionary' in ty:
                        b += '\n'.join(str(v) for v in t.column(name).to_pylist() if v is not None).encode() + b'\n'
            elif p.suffix in ('.npz', '.npy'):
                d = np.load(p, allow_pickle=False); b = b''
                arrs = d.items() if hasattr(d, 'items') else [('a', d)]
                for k, a in arrs:
                    if a.dtype.kind in ('U', 'S'):
                        b += '\n'.join(str(x) for x in a.ravel().tolist()).encode()
            elif p.suffix == '.gz':
                b = gzip.open(p, 'rb').read()
            else:
                b = p.read_bytes()
        except Exception as e:
            print('ERR', rel, repr(e)[:80]); continue
        b += b'\n' + rel.encode()
        for m in pat.finditer(b):
            tot[rel][(m.group(1).decode(), m.group(2).decode())].add(m.group(3))
# aggregate per folder
agg = collections.defaultdict(lambda: collections.defaultdict(set))
for rel, d in tot.items():
    parts = rel.split('/')
    folder = '/'.join(parts[:3]) if parts[0] == 'results' and len(parts) > 3 and parts[1].startswith('11') else '/'.join(parts[:2])
    for k, v in d.items():
        agg[folder][k] |= v
for folder in sorted(agg):
    print(folder, {f'{a}-{b}': len(v) for (a, b), v in sorted(agg[folder].items())})
# files that name a T id (test list) at all
print('--- files naming a test-list id (class T):')
for rel, d in sorted(tot.items()):
    t = {f'{a}-{b}': len(v) for (a, b), v in d.items() if b.upper().startswith('T')}
    if t: print('  ', rel, t)

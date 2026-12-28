"""Red-team check (leakage lens), DEVELOPMENT PHASE; nothing here is a test result. Red-team: identity (orbit_id of data/derived/orbit_index.parquet) of test candidates against every orbit used before. Counts only."""
import json, pandas as pd, numpy as np, pathlib, collections
ROOT = pathlib.Path(__file__).resolve().parents[2]
print("DEVELOPMENT PHASE red-team check: ids and the identity columns of the orbit index only")
ix = pd.read_parquet(ROOT/'data/derived/orbit_index.parquet', columns=['record_id','source','subset','tier','is_view','orbit_id','orbit_n_records','twin_group','identity_basis','fp_quality','prim_mult','family_id'])
ix = ix[~ix.is_view]
A = json.load(open(ROOT/'results/102_round3_sets/A_candidates.json'))
A_sample = [i for s in A['strata'].values() for i in s['proposed_sample']]
D = json.load(open(ROOT/'results/102_round3_sets/D_candidates.json'))['candidates_in_draw_order']
C2 = json.load(open(ROOT/'results/110_round3_test/sets/C2_candidates.json'))['candidates_in_draw_order']
exA = set(json.load(open(ROOT/'results/102_round3_sets/A_exclusions.json'))['excluded_ids'])
exC2 = json.load(open(ROOT/'results/110_round3_test/sets/C2_exclusions.json'))
named_C2 = set(exC2['named_ids'])
dev = pd.read_parquet(ROOT/'results/104_dev_master/dev_orbits.parquet', columns=['set','orbit_id','source','subset'])
dev_ids = set(dev['orbit_id'])
# every catalogue id named in a file under results/ outside whole-family files: recompute by the pipeline's own scanner is costly; use the three exclusion sets + dev master
import re, sys
sys.path.insert(0, str(ROOT/'experiments/110_round3_test'))
used = exA | named_C2 | dev_ids
# D's named ids are not stored in a file; rebuild with the pipeline's scanner for roadmap_case1
sys.dont_write_bytecode = True
import r3_sets as S
rows, namedD, skipped = S.scan_results(re.compile(S.ID_PATTERNS['liliao_large/roadmap_case1']), 29150, skip_folders=('110_round3_test',), skip_files=('results/102_round3_sets/D_candidates.json','results/102_round3_sets/design.json','results/102_round3_sets/tables.md'))
print('roadmap_case1 ids named in result files now:', len(namedD), '(the candidate file says 2,571); whole-family files not counted:', skipped)
print('  candidates of D among them:', len(set(D) & namedD))
used |= namedD
by_rec = ix.drop_duplicates('record_id').set_index('record_id')
used_orbits = set(by_rec.loc[[i for i in used if i in by_rec.index], 'orbit_id'])
print('records used before (named in result files or in the development master):', len(used), '; found in the index:', sum(i in by_rec.index for i in used), '; distinct orbit_id:', len(used_orbits))
for name, ids in (('A (223 proposed)', A_sample), ('D (256)', D), ('C2 (1024)', C2)):
    sub = by_rec.loc[ids]
    print(f'--- {name}: in index {len(sub)}; identity_basis {dict(collections.Counter(sub.identity_basis))}; fp_quality {dict(collections.Counter(sub.fp_quality))}')
    print('    candidates whose orbit_id equals that of a record used before:', int(sub.orbit_id.isin(used_orbits).sum()))
    print('    candidates whose orbit_id is shared with ANY other record of the catalogue (orbit_n_records > 1):', int((sub.orbit_n_records > 1).sum()))
    print('    distinct orbit_id among the candidates:', sub.orbit_id.nunique(), 'of', len(sub))
    print('    candidates in a twin group:', int((sub.twin_group.astype(str).str.len() > 0).sum()))
    tw = set(sub.twin_group[sub.twin_group.astype(str).str.len() > 0])
    if tw:
        used_tw = set(by_rec.loc[[i for i in used if i in by_rec.index], 'twin_group'])
        print('    twin groups shared with a record used before:', len(tw & used_tw))
    print('    prim_mult (stored, from the 24 December index)', dict(collections.Counter(sub.prim_mult)))
    print('    family_id values among candidates:', sub.family_id.nunique())
# cross-subset identities of the three families at large
for sset in ('nonhier135445','roadmap_case1','roadmap_case2'):
    s = ix[ix.subset == sset]
    print(sset, 'records', len(s), 'distinct orbit_id', s.orbit_id.nunique(), 'records sharing an orbit_id with another record', int((s.orbit_n_records>1).sum()), 'singleton_no_good_fingerprint', int((s.identity_basis=='singleton_no_good_fingerprint').sum()))

import os, re, sys, json, hashlib, datetime
ROOT='/Users/bob/Developer/3body/wp1-wp4-demo-v1/investigations/rf-influence-v1'
HERE=os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT+'/experiments/137_round4_test')
import r4_lib as RL
import r4_sentences as T
OUT = sys.argv[1] if len(sys.argv)>1 else os.path.join(HERE,'ROUND4_FREEZE_NOTES.candidate.md')
def sha(p):
    return hashlib.sha256(open(os.path.join(ROOT,p),'rb').read()).hexdigest()
lock=open(os.path.join(ROOT,'PREPILOT_LOCK_ROUND4.md')).read()
design=open(os.path.join(ROOT,'notes/19_round4_design.md')).read()
text=''.join(open(os.path.join(HERE,n)).read() for n in ('part0.md','part2a.md','part2b.md','part3.md','part4.md','part5.md','part6.md','part7.md'))
now=datetime.datetime.now(datetime.timezone.utc).strftime('%H:%M')
problems=[]
# ---- placeholders
conc=open(os.path.join(ROOT,'experiments/137_round4_test/r4_conclude.py')).read()
n1void=re.search(r'^N1_VOID = "(.*)"$', conc, re.M).group(1)
def listed(fn):
    out=set()
    for ln in open(os.path.join(ROOT,fn)):
        ln=ln.rstrip('\n')
        if ln.startswith('#') or not ln.strip(): continue
        parts=ln.split('  ',1)
        if len(parts)==2: out.add(parts[1].strip())
    return out
LOCKLIST=listed('PREPILOT_LOCK_ROUND4.sha256'); R3=listed('ROUND3_FREEZE_MANIFEST.txt')
def marks(p):
    m=[]
    if p in LOCKLIST: m.append('L')
    if p in R3: m.append('R3')
    return ', '.join(m)
def t_freeze():
    rows=['| # | Path | SHA-256, first 12 digits | Marks |','|---|---|---|---|']
    n4=len(RL.ROUND4_FILES)
    for i,p in enumerate(RL.FREEZE_FILES, start=1):
        full=os.path.join(ROOT,p)
        if p=='ROUND4_FREEZE_NOTES.md':
            h='this file; the manifest gives its checksum'
        elif p=='PROTOCOL_ROUND4.md':
            h='built beside this file; the manifest gives its checksum'
        elif not os.path.isfile(full):
            h='did not exist when this file was written'
        else:
            h='`'+sha(p)[:12]+'`'
        grp='round 4' if i<=n4 else ('required at the freeze' if p in RL.REQUIRED_AT_THE_FREEZE else 'first freeze')
        mk=marks(p)
        rows.append(f'| {i} | `{p}` | {h} | {grp}{"; "+mk if mk else ""} |')
    assert len(RL.FREEZE_FILES)==80 and n4==43 and len(RL.REQUIRED_AT_THE_FREEZE)==2
    return '\n'.join(rows)
add=json.load(open(os.path.join(HERE,'additional.json')))
WHY={
 "Generators of the lists and the code they share":"Design 6.2 asks the manifest for \"generators and lists\"; the last three files are imported by the generators of K and U4 or formed the label files.",
 "Scripts and outputs of the two fixed readings":"Lock 5 (4.6): both readings are \"fixed on the manifest\" (rows B10a and B10b).",
 "Simulation scripts":"Lock 11: each change by a simulation is listed \"with its reason and the checksum of the simulation output\"; design 6.2 names \"the simulation notes\".",
 "Simulation reports and outputs":"As the scripts. The five files of S3 that row B1 names are on the list of section 6.1.",
 "The comparison of the second code":"Lock 5 (4.8) and 12: the tolerances \"with the checksum of the comparison\" (row B4).",
 "Pilot result files":"They fix entries of the config: the gate (row B12), the ladders (row B2), the cost (row B3). No checksum in the config ties the gate result to the test (row C15).",
 "The rest of the pipeline folder":"Design 6.2 names \"the pipeline\"; these files compute nothing that enters a result. `README.md` holds the procedure of the test.",
 "Records of the lock and of the earlier freeze":"The checksum list of the lock (as entry 29 gives it) and the manifest of round 3.",
 "The start script of the pilots":"Written by the coordinator after the registration for the procedures of entry 29; it lies outside the lock's checksum list (audit).",
}
def t_additional():
    rows=['| Group, and why | Path | SHA-256, first 12 digits | Marks |','|---|---|---|---|']
    last=None; n=0
    for e in add:
        if e['group']=='OPEN': continue
        p=e['path']; assert os.path.isfile(os.path.join(ROOT,p)), p
        assert p not in RL.FREEZE_FILES, p
        g=e['group']
        cell=('**'+g+'.** '+WHY[g]) if g!=last else ''
        last=g; n+=1
        rows.append(f'| {cell} | `{p}` | `{sha(p)[:12]}` | {marks(p)} |')
    return '\n'.join(rows), n
OPENWHY={
 "experiments/139_round4_freeze/prefreeze_config_check.py":"The check of the filled config (entry 33, decision 15; row C51). Decision 17 names the scripts and outputs of the fixed readings, not this script.",
 "results/139_round4_freeze/prefreeze_config_check.out":"Its output (155 lines, exit code 0); it stores the checksums of the script and of both configs.",
 "experiments/139_round4_freeze/README.md":"Describes `one_radius.py`, the check of the config and the kept files of the folder.",
 "results/139_round4_freeze/config_round4.before_fill.json":"The config as it stood before it was filled (the list of 21:45 GMT of 27 December gives its checksum); the second input of the check of the config.",
 "results/139_round4_freeze/second_computations/my_one_radius.py":"A reviewer's own forming of the one radius, by a second route to the share curves (development data only).",
 "results/139_round4_freeze/second_computations/my_one_radius.out":"Its output: all 39 cuts and counts equal `one_radius.json`.",
 "results/139_round4_freeze/second_computations/my_label_rule.py":"A reviewer's own fit of the label rule (exact rational arithmetic). It reads the 32 pilot radii.",
 "results/139_round4_freeze/second_computations/my_label_rule.json":"Its output: the eight numbers and nothing else.",
 "results/139_round4_freeze/second_computations/my_label_rule.out":"Its comparison with `label_rule.json` and with the config (largest relative difference 1.23e-14).",
 "results/134_round4_sims/S9_W_development/MIX_for_the_walks.md":"The note of the task `w-mix` (section 2.4, point 12); needed if the protocol cites it. No second agent has read it.",
 "results/134_round4_sims/S9_W_development/MIX_for_the_walks.json":"Its figures.",
 "notes/20_round4_audit_seen.md":"The audit of entry 25, decision 11 (first half).",
 "notes/21_round4_lock_vs_pipeline.md":"The base of this file.",
 "notes/21_support_freeze_prep/returns_wf_6ac95d99-46b.json":"The full returns of the four agents of entry 33.",
 "notes/21_support_freeze_prep/returns_wf_a931615a-650.json":"The full returns of the twelve agents of the run that entry 34 reports.",
}
def t_open():
    rows=['| Path | SHA-256, first 12 digits | What it is |','|---|---|---|']
    for e in add:
        if e['group']!='OPEN' or e['path'] not in OPENWHY: continue
        p=e['path']; assert os.path.isfile(os.path.join(ROOT,p)), p
        rows.append(f'| `{p}` | `{sha(p)[:12]}` | {OPENWHY[p]} |')
    return '\n'.join(rows)
tadd,nadd=t_additional()
def ph(m):
    k=m.group(1)
    if k.startswith('sha12:'): return sha(k[6:])[:12]
    if k.startswith('sha:'): return sha(k[4:])
    if k.startswith('own:'): return T.OWN[k[4:]]
    if k=='const:EVERY_SET_SENTENCE': return T.EVERY_SET_SENTENCE
    if k.startswith('s5what:'):
        _,a,b=k.split(':'); return T.S5_WHAT[a][int(b)]
    if k.startswith('s5filled:'):
        a=k.split(':')[1]
        v=T.num(0.00045, nd=4) if a=='K' else T.num(0.9312)
        return T.fill(T.OWN["S5_no_figure"], {"{what}": T.S5_WHAT[a][0], "{v}": v, "{when}": T.S5_WHAT[a][1]})
    if k.startswith('cut:'): return T.CUT_PARTS[int(k[4:])]
    if k.startswith('family:'): return T.FAMILY[k[7:]]
    if k=='n1void': return n1void
    if k=='notrun:gate': return RL.NOT_RUN_TEXT['gate']
    if k=='table:freeze_files': return t_freeze()
    if k=='table:additional': return tadd
    if k=='table:open': return t_open()
    if k=='time': return now
    raise KeyError(k)
op=open(os.path.join(os.path.dirname(HERE),'open_points.md')).read().strip('\n')
assert text.count('@@OPEN_POINTS@@')==1
text=text.replace('@@OPEN_POINTS@@', op)
text=re.sub(r'\{\{([^{}]+?)\}\}', ph, text)
# config figures used by the filled S5 texts and S1
cfg=json.load(open(os.path.join(ROOT,'experiments/137_round4_test/config_round4.json')))
assert cfg['simulation_figures']['S5']['no_figure_by_the_rule_of_row_S5']=={"K":0.00045,"C":0.9312}
s1=cfg['simulation_figures']['S1']['by_quota']['64']
frag=T.s1_texts({"within_0.03_of_the_bar": True}, s1)
want="; within 0.03 of the bar; in simulation S1, sets of this size drawn from stand-in families whose own difference lay between 0.00 and +0.06 met the bar in 0.00 to 0.36 of the samples; standard deviation of the difference in simulation S1 at this size 0.046"
if frag!=want: problems.append('S1 fragment differs: '+frag)
if want[2:] not in text: problems.append('S1 fragment not in the text')
for k,v in T.FAMILY.items():
    if v not in lock: problems.append('FAMILY entry not in lock: '+k)
if T.EVERY_SET not in lock: problems.append('EVERY_SET not in lock')
# ---- quotations
nq=0
def quote(src, name):
    def f(m):
        global nq
        q=m.group(1)
        parts=q.split(' [...] ')
        pos=0
        for part in parts:
            j=src.find(part, pos)
            if j<0:
                problems.append(f'{name} quotation not found: {part[:90]!r}')
                break
            pos=j+len(part)
        nq+=1
        return '"'+' ... '.join(parts).replace('"',"'")+'"'
    return f
text=re.sub(r'⟦(.*?)⟧', quote(lock,'lock'), text, flags=re.S)
text=re.sub(r'⟪(.*?)⟫', quote(design,'design'), text, flags=re.S)
for ch in '⟦⟧⟪⟫':
    if ch in text: problems.append('marker left: '+ch)
if '{{' in text or '}}' in text: problems.append('placeholder left')
# ---- identifiers named in the text exist in the code
code={n:open(os.path.join(ROOT,'experiments/137_round4_test',n)).read() for n in ('r4_lib.py','r4_run.py','r4_workers.py','r4_tables.py','r4_stats.py','r4_analyse.py','r4_conclude.py','r4_sentences.py')}
missing=[]
for mod,name in re.findall(r'`(r4_[a-z]+)\.([A-Za-z_0-9]+)', text):
    src=code.get(mod+'.py')
    if src is None: continue
    if name=='py': continue
    if not re.search(r'(def |class |^)\s*'+re.escape(name)+r'\b', src, re.M):
        missing.append(mod+'.'+name)
if missing: problems.append('identifiers not found: '+', '.join(sorted(set(missing))))
# ---- banned words
low=text
for pat,why in ((r'\bforever\b','forever'),(r'\bproves?\b','proves'),(r'\bproved\b','proved'),(r'\bvalidated?\b','validated'),(r'\bconfirm(ed|s)?\b','confirmed'),(r'\bworks\b','works'),(r'\bmostly\b','mostly'),(r'\blargely\b','largely'),(r'\bpartly\b','partly'),(r'\bnovel\b','novel'),(r'\bdiscover','discover'),(r'\bbreakthrough','breakthrough')):
    for m in re.finditer(pat, low, re.I):
        problems.append(f'banned word {why!r} at: ...{low[max(0,m.start()-60):m.end()+30]!r}')
for m in re.finditer(r'\b(un)?stable\b', low):
    pre=low[max(0,m.start()-9):m.start()].lower()
    if not pre.endswith('linearly '):
        problems.append('bare stable: ...'+low[max(0,m.start()-60):m.end()+20])
# ---- 64-digit strings: each must be an ordinary existing file or the registered lock
known={}
for dp,dn,fn in os.walk(ROOT):
    pass
hexes=sorted(set(re.findall(r'\b[0-9a-f]{64}\b', text)))
ordinary={}
cands=['PREPILOT_LOCK_ROUND4.md']+[e['path'] for e in add]+list(RL.FREEZE_FILES)+['results/134_round4_sims/S3/s3_run_log.json','experiments/134_round4_sims/s3_t3_band.py']
for p in cands:
    if os.path.isfile(os.path.join(ROOT,p)): ordinary[sha(p)]=p
forbidden={sha('ROUND3_FREEZE_MANIFEST.txt'):'round-3 manifest', sha('experiments/080_lockbox/FREEZE_MANIFEST.txt'):'first freeze manifest', sha('PREPILOT_LOCK_ROUND4.sha256'):'lock checksum list'}
for h in hexes:
    if h in forbidden: problems.append('full checksum of a manifest: '+forbidden[h])
    elif h not in ordinary: problems.append('64-digit string that is no listed ordinary file: '+h)
print('quotations checked:', nq, '| 64-digit strings:', len(hexes), '| additional files:', nadd, '| bytes:', len(text.encode()), '| lines:', text.count('\n'))
for h in hexes: print('  ', h[:12], ordinary.get(h))
if problems:
    print('PROBLEMS:'); [print(' -',p) for p in problems]
open(OUT,'w').write(text)
print('written', OUT)
sys.exit(1 if problems else 0)

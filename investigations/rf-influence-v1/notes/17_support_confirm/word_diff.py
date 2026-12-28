import difflib, sys, re
a = open(sys.argv[1]).read().splitlines()
b = open(sys.argv[2]).read().splitlines()
sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
CTX = 10
def words(s): return re.findall(r'\S+|\s+', s)
n = 0
for tag, i1, i2, j1, j2 in sm.get_opcodes():
    if tag == 'equal': continue
    n += 1
    print(f"\n##### HUNK {n} [{tag}] old {i1+1}-{i2} new {j1+1}-{j2}")
    if tag == 'insert':
        for l in b[j1:j2]: print("  + " + l)
        continue
    if tag == 'delete':
        for l in a[i1:i2]: print("  - " + l)
        continue
    # replace: pair lines greedily
    olds, news = a[i1:i2], b[j1:j2]
    if len(olds) == len(news):
        pairs = list(zip(olds, news)); extra_old, extra_new = [], []
    else:
        pairs = []; extra_old, extra_new = olds, news
        # try to match lines by similarity
        used = set(); rem_old = []
        for o in olds:
            best, bj = 0, None
            for j, nw in enumerate(news):
                if j in used: continue
                r = difflib.SequenceMatcher(None, o[:400], nw[:400], autojunk=False).quick_ratio()
                if r > best: best, bj = r, j
            if bj is not None and best > 0.6:
                used.add(bj); pairs.append((o, news[bj]))
            else: rem_old.append(o)
        extra_old = rem_old; extra_new = [nw for j, nw in enumerate(news) if j not in used]
    for o, nw in pairs:
        wo, wn = words(o), words(nw)
        s2 = difflib.SequenceMatcher(None, wo, wn, autojunk=False)
        print(f"  ~ line starts: {nw[:70]!r}")
        for t, a1, a2, b1, b2 in s2.get_opcodes():
            if t == 'equal': continue
            pre = "".join(wo[max(0, a1-CTX):a1])
            post = "".join(wo[a2:a2+CTX])
            print(f"     ...{pre}[-{''.join(wo[a1:a2])}-]{{+{''.join(wn[b1:b2])}+}}{post}...")
    for l in extra_old: print("  - " + l)
    for l in extra_new: print("  + " + l)

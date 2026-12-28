import pathlib, sys; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from rt import *
print("DEVELOPMENT PHASE: development orbits only; nothing here is a test result.")
rng=np.random.default_rng(987654321)
NS=4000
C3={'A':0.001316074012952492,'D':0.13341664064126332,'C2':0.002408224685280692,'L':0.0038959562960614804,'H':0.12834240872314703,'U':0.015058015228275377}
BARS={'A':[('diff','>=',0.10),('absmed','<=',0.10)],'D':[('absmed','<=',0.15),('hw','<=',0.14)],'C2':[('absmed','<=',0.20),('diff','>=',0.03)],
      'L':[('absmed','<=',0.20),('diff','>=',0.03)],'H':[('absmed','<=',0.25)]}
def met(st,bars):
    out=[]
    for name,op,v in bars:
        val=abs(st['med']) if name=='absmed' else st[name]
        out.append(bool(val>=v) if op=='>=' else bool(val<=v))
    return out
def c0_stats(A,idx,cuts):
    """C0 in the place of P: radius = best cut (smallest on tie)"""
    tot=A['kcut'][idx].sum(axis=0); j=int(np.argmax(tot)); cut=cuts[j]
    lr=A['lr'][idx]; code=A['code'][idx]; x=lr[code==0]-np.log10(cut)
    nn=A['nn'][idx].sum()
    return dict(nearP=tot[j]/nn,nearC0=tot[j]/nn,diff=0.0,med=np.median(x),hw=(np.percentile(x,84)-np.percentile(x,16))/2)
def run(k, pool_mask=None, n_draw=96, label='', two_stage=False, extra_preds=None):
    o,s,orbs=load(k)
    ins=o[o.in_scope] if pool_mask is None else o[pool_mask(o)]
    ol=[orbs[i] for i in ins.orbit]
    cuts=cuts_of(sorted(set(s.rho)))
    preds={'PE':ins.PE.values,'C3':np.full(len(ins),C3[k]),'rho_geo':ins.rho_geo.values,'rho_S2':ins.rho_S2.values}
    if extra_preds: preds.update({a:f(ins) for a,f in extra_preds.items()})
    A=prep(ol,preds,cuts)
    n=len(ol); res={c:[] for c in list(preds)+['shuf','C0']}
    for b in range(NS):
        pool=rng.integers(0,n,n) if two_stage else np.arange(n)
        idx=pool[rng.integers(0,n,n_draw)]
        for c in preds: res[c].append(met(stats_idx(A,idx,c),BARS[k]))
        res['C0'].append(met(c0_stats(A,idx,cuts),BARS[k]))
        # shuffle: P permuted among the sampled orbits
        perm=rng.permutation(n_draw); pv=preds['PE'][idx][perm]
        kk=np.array([ol[i].right(float(p)) for i,p in zip(idx,pv)],float); xx=np.array([ol[i].x(float(p)) for i,p in zip(idx,pv)])
        nn=A['nn'][idx].sum(); c0=A['kcut'][idx].sum(axis=0).max()/nn; xx=xx[~np.isnan(xx)]
        st=dict(nearP=kk.sum()/nn,diff=kk.sum()/nn-c0,med=np.median(xx),hw=(np.percentile(xx,84)-np.percentile(xx,16))/2)
        res['shuf'].append(met(st,BARS[k]))
    print(f"{k} {label} pool {n} draw {n_draw} {'two-stage' if two_stage else 'plain'}")
    for c,v in res.items():
        v=np.array(v); print(f"   {c:8s} bars {[b[0] for b in BARS[k]]}: "+' '.join(f'{p:.3f}' for p in v.mean(axis=0))+f"  all {v.all(axis=1).mean():.3f}")
if __name__=='__main__':
    for ts in (False,True):
        run('D',n_draw=96,two_stage=ts)
        run('C2',n_draw=96,two_stage=ts)
        run('L',n_draw=64,two_stage=ts,label='all 55')
        run('L',pool_mask=lambda o:o.in_scope&(o.half=='scoring'),n_draw=64,two_stage=ts,label='scoring half')
        run('H',n_draw=64,two_stage=ts)

import pathlib, sys; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from rt import *
print("DEVELOPMENT PHASE: development orbits only; nothing here is a test result.")
rng=np.random.default_rng(13572468)
o,s,orbs=load('A')
o=o.reset_index(drop=True)
C3=0.001316074012952492
ol=[orbs[i] for i in o.orbit]
rungs=np.array(sorted(set(s.rho))); cuts=cuts_of(rungs); j3=int(np.argmin(abs(np.log10(rungs/1e-3))))
P=o.PE.values.astype(float)
zref=np.array([ob.s[j3]>=0.5 for ob in ol])
k=np.array([ob.right(float(p)) if st else 0 for ob,p,st in zip(ol,P,o.linearly_stable)],float)
x=np.array([ob.x(float(p)) if st else np.nan for ob,p,st in zip(ol,P,o.linearly_stable)])
nn=np.array([ob.nn for ob in ol],float)
kcut=np.array([[ob.right(float(c)) for c in cuts] for ob in ol],float)
kc3=np.array([ob.right(C3) for ob in ol],float)
xc3=np.array([ob.x(C3) for ob in ol])
lr=np.log10([ob.r50 for ob in ol])
strat=o.stratum.values; stab=o.linearly_stable.values; sc=o.in_scope.values
pools={b:np.flatnonzero((strat==b)) for b in ['st2','st3','st4','un3','un4','un5']}
plan={'st2':15,'st3':32,'st4':96,'un3':16,'un4':32,'un5':32}
def ba(say,z):
    tp=(say&z).sum(); fn=(~say&z).sum(); tn=(~say&~z).sum(); fp=(say&~z).sum()
    return 0.5*(tp/max(tp+fn,1)+tn/max(tn+fp,1))
def one(two_stage=False, scale=1.0):
    idx=[]
    for b,nb in plan.items():
        p=pools[b]
        if two_stage: p=p[rng.integers(0,len(p),len(p))]
        idx.append(p[rng.integers(0,len(p),nb)])
    idx=np.concatenate(idx)
    i_s=idx[sc[idx]]; i_u=idx[~stab[idx]]
    out={}
    N=nn[i_s].sum(); c0=kcut[i_s].sum(axis=0).max()/N
    out['A1']=k[i_s].sum()/N-c0>=0.10
    xx=x[i_s]; xx=xx[~np.isnan(xx)]; out['A2']=abs(np.median(xx))<=0.10
    say=np.concatenate([1e-3<=P[i_s], np.zeros(len(i_u),bool)]); z=np.concatenate([zref[i_s],zref[i_u]])
    out['ba']=ba(say,z); out['A3']=out['ba']>=0.88
    out['ba_in']=ba(1e-3<=P[i_s],zref[i_s])
    out['ba_allyes']=ba(np.concatenate([np.ones(len(i_s),bool),np.zeros(len(i_u),bool)]),z)
    out['ba_c3']=ba(np.concatenate([np.full(len(i_s),1e-3<=C3),np.zeros(len(i_u),bool)]),z)
    # shuffled P among in-scope
    pv=P[i_s][rng.permutation(len(i_s))]
    ks=np.array([ol[i].right(float(p)) for i,p in zip(i_s,pv)],float); xs=np.array([ol[i].x(float(p)) for i,p in zip(i_s,pv)]); xs=xs[~np.isnan(xs)]
    out['sA1']=ks.sum()/N-c0>=0.10; out['sA2']=abs(np.median(xs))<=0.10
    out['sba']=ba(np.concatenate([1e-3<=pv,np.zeros(len(i_u),bool)]),z); out['sA3']=out['sba']>=0.88
    out['cA2']=abs(np.median(xc3[i_s][~np.isnan(xc3[i_s])]))<=0.10
    out['n_in']=len(i_s); out['n_no_in']=int((~zref[i_s]).sum()); out['n_yes_in']=int(zref[i_s].sum()); out['n_u_yes']=int(zref[i_u].sum())
    # a rule with weak in-scope skill: P's answer flipped at random with probability q on measured-no orbits only is one way; instead noisy P
    for q in (0.3,0.5):
        noisy=P[i_s]*10**rng.normal(0,q,len(i_s))
        out[f'ba_noise{q}']=ba(np.concatenate([1e-3<=noisy,np.zeros(len(i_u),bool)]),z)
        out[f'ba_in_noise{q}']=ba(1e-3<=noisy,zref[i_s])
    return out
for ts in (False,True):
    R=pd.DataFrame([one(ts) for _ in range(4000)])
    print('two-stage' if ts else 'plain', {c:round(float(R[c].mean()),3) for c in R.columns})
    print('   ba P pct 5/50/95', np.round(np.percentile(R.ba,[5,50,95]),3), ' in-scope-only ba 5/50/95', np.round(np.percentile(R.ba_in,[5,50,95]),3))
    print('   all three P', round(float((R.A1&R.A2&R.A3).mean()),3), ' A1&A2', round(float((R.A1&R.A2).mean()),3), ' shuffled all', round(float((R.sA1&R.sA2&R.sA3).mean()),3))
    for q in (0.3,0.5): print(f'   P x lognormal noise {q} dex: BA with controls median {R[f"ba_noise{q}"].median():.3f}, P(>=0.88) {(R[f"ba_noise{q}"]>=0.88).mean():.3f}; in-scope-only BA median {R[f"ba_in_noise{q}"].median():.3f}')
# point values on dev in-scope + all unstable
i_s=np.flatnonzero(sc); i_u=np.flatnonzero(~stab)
z=np.concatenate([zref[i_s],zref[i_u]])
print('dev point: BA with all 276 unstable', round(ba(np.concatenate([1e-3<=P[i_s],np.zeros(len(i_u),bool)]),z),4), 'in-scope only', round(ba(1e-3<=P[i_s],zref[i_s]),4),
      'in-scope yes/no', int(zref[i_s].sum()), int((~zref[i_s]).sum()), 'unstable measured yes by stratum', {b:int(zref[pools2].sum()) for b,pools2 in {b:np.flatnonzero(strat==b) for b in ['un1','un2','un3','un4','un5']}.items()})

import pathlib, sys; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from rt import *
print("DEVELOPMENT PHASE: development orbits only (set R3 of roadmap_case1); nothing here is a test result.")
rng=np.random.default_rng(24681357)
o,s,orbs=load('D')
ins=o[o.in_scope].reset_index(drop=True)
C3=0.13341664064126332
LAD=np.array([0.01,0.018,0.03,0.056,0.1,0.178,0.3,0.56]); CUTS=cuts_of(LAD)
data=[]
for i in ins.orbit:
    g=s[s.orbit==i].sort_values('rho'); data.append((g.rho.values, g.n_regular.values.astype(float), g.n.values.astype(float)))
lg=np.linspace(np.log(0.02),np.log(0.4),600)
def prof(sl):
    tot=0; rc=[]
    for r,k,n in data:
        p=np.clip(1/(1+np.exp(sl*(np.log(r)[None,:]-lg[:,None]))),1e-9,1-1e-9)
        ll=(k*np.log(p)+(n-k)*np.log(1-p)).sum(axis=1); j=ll.argmax(); tot+=ll[j]; rc.append(np.exp(lg[j]))
    return tot,np.array(rc)
grid=np.arange(2,20.01,0.25); L=[prof(g)[0] for g in grid]; sl=grid[int(np.argmax(L))]
ok=[g for g,l in zip(grid,L) if l>=max(L)-1.92]
print('ML common exponent (per-orbit centre refitted):',sl,' 95 % profile range',min(ok),max(ok),' (experiment 112 model: 4.7 with centre = stored rho_50)')
_,rc=prof(sl)
r50=np.array([orbs[i].r50 for i in ins.orbit]); nlad=np.array([len(orbs[i].r) for i in ins.orbit])
print('stored rho_50 vs refitted centre: median log10(centre/stored), 9-rung orbits %.3f (n=%d), 13-rung orbits %.3f (n=%d)'%(np.median(np.log10(rc/r50)[nlad==9]),(nlad==9).sum(),np.median(np.log10(rc/r50)[nlad==13]),(nlad==13).sum()))
def hw(v): return (np.percentile(v,84)-np.percentile(v,16))/2
print('half width of log10 radius: stored %.3f, refitted centres %.3f; median stored %.4f, refitted %.4f'%(hw(np.log10(r50)),hw(np.log10(rc)),np.median(r50),np.median(rc)))
print('x of P: 9-rung orbits median %.3f, 13-rung %.3f; with refitted centres: median %.3f, half width %.3f'%(np.median(np.log10(r50/ins.PE.values)[nlad==9]),np.median(np.log10(r50/ins.PE.values)[nlad==13]),np.median(np.log10(rc/ins.PE.values)),hw(np.log10(rc/ins.PE.values))))
P=ins.PE.values.astype(float)
def sim(centres, slope, two_stage, NS=3000, nn=32, n_draw=96):
    n=len(centres); res={k:[] for k in ['P','C3','C0','shuf']}; aux=[]
    for b in range(NS):
        pool=rng.integers(0,n,n) if two_stage else np.arange(n)
        idx=pool[rng.integers(0,n,n_draw)]
        p=1/(1+(LAD[None,:]/centres[idx][:,None])**slope)
        sh=rng.binomial(nn,p)/nn
        ol=[Orb(LAD,sh[i]) for i in range(n_draw)]
        code=np.array([ob.code for ob in ol]); lr=np.log10([ob.r50 for ob in ol])
        def xs(pv): 
            v=np.array([ob.x(float(q)) for ob,q in zip(ol,pv)]); return v[~np.isnan(v)]
        def bars(x): return [abs(np.median(x))<=0.15, hw(x)<=0.14]
        res['P'].append(bars(xs(P[idx]))); res['C3'].append(bars(xs(np.full(n_draw,C3))))
        tot=np.array([[ob.right(float(c)) for c in CUTS] for ob in ol]).sum(axis=0); cut=CUTS[int(tot.argmax())]
        res['C0'].append(bars(xs(np.full(n_draw,cut)))); res['shuf'].append(bars(xs(P[idx][rng.permutation(n_draw)])))
        aux.append((hw(lr[code==0]), hw(xs(P[idx])), np.median(xs(P[idx])), (code!=0).mean(), np.median(xs(np.full(n_draw,C3)))))
    aux=np.array(aux)
    out={k:(np.array(v).mean(axis=0).round(3).tolist(), round(float(np.array(v).all(axis=1).mean()),3)) for k,v in res.items()}
    return out, aux.mean(axis=0).round(3)
for name,cen,slp in [('experiment-112 model: centre = stored rho_50, exponent 4.7',r50,4.7),(f'centre refitted per orbit, common exponent {sl}',rc,sl),
                     ('centre refitted, exponent at low end of range',prof(min(ok))[1],min(ok)),('centre refitted, exponent at high end',prof(max(ok))[1],max(ok))]:
    for ts in (False,True):
        out,aux=sim(cen,slp,ts)
        print(f"{name} | {'two-stage' if ts else 'plain'}: [D1, D2] and both -> "+'; '.join(f'{k} {v[0]} {v[1]}' for k,v in out.items()))
        print(f"      mean half width of log rho_50 (=half width of x of any one radius) {aux[0]}, of x of P {aux[1]}, median x of P {aux[2]}, share outside ladder {aux[3]}, median x of C3 {aux[4]}")

import pathlib, sys; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from rt import *
print("DEVELOPMENT PHASE: development orbits only. An 'oracle' rule (predicted radius = the centre of a fitted share curve, with a stated error) is scored on simulated ladders to see what the ladder alone costs a good rule. Not a test result.")
rng=np.random.default_rng(31415)
def hw(v): return (np.percentile(v,84)-np.percentile(v,16))/2
def fit(k, lo, hi):
    o,s,orbs=load(k); ins=o[o.in_scope].reset_index(drop=True)
    data=[]
    for i in ins.orbit:
        g=s[s.orbit==i].sort_values('rho'); data.append((g.rho.values,g.n_regular.values.astype(float),g.n.values.astype(float)))
    lg=np.linspace(np.log(lo),np.log(hi),800)
    def prof(sl):
        tot=0; rc=[]
        for r,kk,n in data:
            p=np.clip(1/(1+np.exp(sl*(np.log(r)[None,:]-lg[:,None]))),1e-9,1-1e-9)
            ll=(kk*np.log(p)+(n-kk)*np.log(1-p)).sum(axis=1); j=ll.argmax(); tot+=ll[j]; rc.append(np.exp(lg[j]))
        return tot,np.array(rc)
    grid=np.arange(1,20.01,0.25); L=[prof(g)[0] for g in grid]; sl=grid[int(np.argmax(L))]
    return ins,prof(sl)[1],sl
def score(cen, slope, LAD, n_draw, bars, err, NS=1500, nnb=32):
    CUTS=cuts_of(LAD); out=[]
    for b in range(NS):
        idx=rng.integers(0,len(cen),n_draw); c=cen[idx]
        sh=rng.binomial(nnb,1/(1+(LAD[None,:]/c[:,None])**slope))/nnb
        ol=[Orb(LAD,sh[i]) for i in range(n_draw)]
        P=c*10**rng.normal(0,err,n_draw)
        nn=sum(ob.nn for ob in ol); kr=sum(ob.right(float(p)) for ob,p in zip(ol,P))
        c0=np.array([[ob.right(float(q)) for q in CUTS] for ob in ol]).sum(0).max()
        x=np.array([ob.x(float(p)) for ob,p in zip(ol,P)]); x=x[~np.isnan(x)]
        out.append((kr/nn-c0/nn, np.median(x), hw(x), kr/nn))
    out=np.array(out)
    return out
A_LAD=np.array([1e-05,3e-05,0.0001,0.0003,0.001,0.003,0.01,0.03,0.1])
for k,lo,hi,nd,dbar,mbar in [('A',3e-6,0.3,138,0.10,0.10),('C2',3e-6,0.3,96,0.03,0.20)]:
    ins,cen,sl=fit(k,lo,hi)
    print(f'{k}: common exponent {sl}; development orbits {len(cen)}')
    for err in (0.0,0.05,0.10,0.15,0.20):
        o=score(cen,sl,A_LAD,nd,None,err)
        print(f'   oracle with error {err:.2f} dex (sd): share of near pairs right {o[:,3].mean():.3f}; P(P - C0 >= {dbar}) {np.mean(o[:,0]>=dbar):.3f}; median x mean {o[:,1].mean():+.3f} (5 %..95 %: {np.percentile(o[:,1],5):+.3f}..{np.percentile(o[:,1],95):+.3f}); P(abs median x <= {mbar}) {np.mean(np.abs(o[:,1])<=mbar):.3f}; half width of x {o[:,2].mean():.3f}')

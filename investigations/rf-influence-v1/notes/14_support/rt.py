"""Red-team statistics: independent re-implementation (DEVELOPMENT PHASE, development orbits only)."""
import numpy as np, pandas as pd, math, json
import pathlib
ROOT=str(pathlib.Path(__file__).resolve().parents[2])+'/'
S=ROOT+'results/112_round3_stats/standins/'

def rho50(r, s):
    r=np.asarray(r,float); s=np.asarray(s,float)
    if s[0]<0.5: return r[0]/3., -1
    for i in range(len(r)-1):
        if s[i]>=0.5 and s[i+1]<0.5:
            t=(s[i]-0.5)/(s[i]-s[i+1])
            return r[i]*(r[i+1]/r[i])**t, 0
    return r[-1]*3., 1

class Orb:
    """one orbit: rungs, shares, derived radius and near pairs"""
    def __init__(self, rungs, shares):
        self.r=np.asarray(rungs,float); self.s=np.asarray(shares,float)
        self.r50,self.code=rho50(self.r,self.s)
        self.near=np.abs(np.log10(self.r/self.r50))<=0.5+1e-12
        self.z=self.s>=0.5
        self.nn=int(self.near.sum())
    def right(self,p):
        if p is None or (isinstance(p,float) and math.isnan(p)): return 0
        return int((((self.r<=p)==self.z)&self.near).sum())
    def x(self,p):
        if self.code!=0 or not np.isfinite(p) or p<=0: return np.nan
        return math.log10(self.r50/p)

def load(k):
    o=pd.read_parquet(S+f'{k}_orbits.parquet'); s=pd.read_parquet(S+f'{k}_shares.parquet')
    orbs={}
    for oid,g in s.groupby('orbit'):
        g=g.sort_values('rho')
        orbs[oid]=Orb(g.rho.values, (g.n_regular/g.n).values)
    return o,s,orbs

def cuts_of(rungs):
    r=np.asarray(rungs,float)
    return np.concatenate([[r[0]/2], np.sqrt(r[:-1]*r[1:]), [r[-1]*2]])

def prep(orbs_list, preds, cuts):
    """arrays per orbit for fast resampling. preds: dict name->array"""
    nn=np.array([o.nn for o in orbs_list],float)
    out={'nn':nn,'code':np.array([o.code for o in orbs_list]),'lr':np.log10([o.r50 for o in orbs_list])}
    out['kcut']=np.array([[o.right(float(c)) for c in cuts] for o in orbs_list],float)
    out['k']={c:np.array([o.right(float(p)) for o,p in zip(orbs_list,pv)],float) for c,pv in preds.items()}
    out['x']={c:np.array([o.x(float(p)) for o,p in zip(orbs_list,pv)],float) for c,pv in preds.items()}
    return out

def stats_idx(A, idx, cand='PE'):
    """bar statistics on a sample given as index array (with repeats)"""
    nn=A['nn'][idx].sum()
    nearP=A['k'][cand][idx].sum()/nn
    c0=A['kcut'][idx].sum(axis=0).max()/nn
    x=A['x'][cand][idx]; x=x[~np.isnan(x)]
    med=np.median(x) if len(x) else np.nan
    hw=(np.percentile(x,84)-np.percentile(x,16))/2 if len(x) else np.nan
    return dict(nearP=nearP,nearC0=c0,diff=nearP-c0,med=med,hw=hw)

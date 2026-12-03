"""Post-hoc pooled-flow H5 diagnostics, preserving issuer-level overlap.
This script is supplementary and must not be described as preregistered.
"""
from pathlib import Path
import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy.stats import norm

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'data'
OUT=ROOT/'reproduced_outputs'
OUT.mkdir(exist_ok=True)
F=pd.read_csv(BASE/'prime_ownership_1476.csv',dtype={'code':str})
F['code']=F.code.astype(str)
assert len(F)==1476 and F.code.nunique()==1476
idmap={c:i for i,c in enumerate(F.code)}

def select_model(typ):
    x=F.copy()
    if typ=='baseline': x['y']=x.mat_any_2023
    elif typ=='scope':
        x=x[x.mat_status_2024=='Unavailable'].copy(); x['y']=x.mat_full_2025
    elif typ=='early':
        x=x[x.mat_status_2023=='Unavailable'].copy(); x['y']=x.mat_any_2024
    elif typ=='upgrade':
        x=x[x.mat_status_2024=='Partially available'].copy(); x['y']=x.mat_full_2025
    else: raise ValueError(typ)
    x=x.dropna(subset=['y','foreign_pct','log_cap','sector']).copy()
    cnt=x.sector.value_counts()
    x['sector_pool']=x.sector.where(x.sector.map(cnt)>=15,'Other sectors')
    x['type']=typ
    return x

X={}; ys={}; fos={}; ids={}; samples={}
for typ in ['baseline','early','scope','upgrade']:
    x=select_model(typ)
    dummies=pd.get_dummies(x.sector_pool,prefix='s',drop_first=True,dtype=float)
    Z=np.column_stack([np.ones(len(x)),x.log_cap.to_numpy(dtype=float),dummies.to_numpy(dtype=float)])
    X[typ]=Z
    ys[typ]=x.y.to_numpy(dtype=float)
    fos[typ]=x.foreign_pct.to_numpy(dtype=float)
    ids[typ]=np.array([idmap[c] for c in x.code])
    samples[typ]=x
    print('Model',typ,'N',len(x),'events',x.y.sum(),'sector_cats',x.sector_pool.nunique(),flush=True)

def residual_cross(typ,weights):
    Z=X[typ]; yy=ys[typ]; ff=fos[typ]
    good=weights>0
    sw=np.sqrt(weights[good])
    Zw=Z[good]*sw[:,None]
    tw=np.column_stack([ff[good]*sw,yy[good]*sw])
    residual=tw-Zw@np.linalg.lstsq(Zw,tw,rcond=None)[0]
    rfo=residual[:,0]; ry=residual[:,1]
    return np.dot(rfo,ry),np.dot(rfo,rfo)

def estimate(freq,flow_style='type_specific',weight_style='observation'):
    n0,d0=residual_cross('baseline',freq[ids['baseline']])
    bg=n0/d0
    if flow_style=='type_specific':
        num=den=0.0
        for typ in ['early','scope','upgrade']:
            w=freq[ids[typ]].astype(float)
            if weight_style=='equal_type':w=w/len(ids[typ])
            a,b=residual_cross(typ,w)
            num+=a; den+=b
        bf=num/den
    else:
        raise ValueError('flow style')
    return np.array([bg,bf,bg-bf])

f0=np.ones(len(F),dtype=int)
point_obs=estimate(f0,weight_style='observation')
point_eq=estimate(f0,weight_style='equal_type')
print('Point estimates: obs-weighted baseline, pooled flow, gap:',point_obs)
print('Point estimates: type-balanced baseline, pooled flow, gap:',point_eq)

# Cross-check FWL pooled with explicit block-diagonal stacked OLS using model-specific controls.
stack=[]
for typ in ['early','scope','upgrade']:
    x=samples[typ].copy()
    for tp in ['early','scope','upgrade']:
        x[f'cx_{tp}']=(x.type==tp).astype(float)
        x[f'cap_{tp}']=x.log_cap*x[f'cx_{tp}']
    stack.append(x)
pooled=pd.concat(stack,ignore_index=True)
parts=[np.column_stack([pooled[f'cx_{tp}'],pooled[f'cap_{tp}']]) for tp in ['early','scope','upgrade']]
# Sector controls from each group's separately pooled sector dummies
for tp in ['early','scope','upgrade']:
    x=samples[tp]
    dummies=pd.get_dummies(x.sector_pool,prefix='sec',drop_first=True,dtype=float)
    for col in dummies:
        colval=np.zeros(len(pooled))
        idx=np.flatnonzero(pooled.type==tp)
        colval[idx]=dummies[col].values
        parts.append(colval[:,None])
Z=np.hstack(parts)
mat=np.column_stack([pooled.foreign_pct.to_numpy(dtype=float),Z])
res=sm.OLS(pooled.y.to_numpy(dtype=float),mat).fit(cov_type='cluster',cov_kwds={'groups':pooled.code.to_numpy()})
print('Explicit stacked pooled FO',res.params[0],'clustered SE',res.bse[0],'cluster p',res.pvalues[0])
assert abs(res.params[0]-point_obs[1])<1e-9

# For transparency, alternative simpler shared sector and size controls, type intercepts only.
pooled2=pd.concat(stack,ignore_index=True)
sector_cnt=pooled2.sector.value_counts()
pooled2['pool_all']=pooled2.sector.where(pooled2.sector.map(sector_cnt)>=15,'Other sectors')
Z_alt=pd.get_dummies(pooled2[['type','pool_all']],drop_first=True,dtype=float)
X_alt=sm.add_constant(pd.concat([pooled2[['foreign_pct','log_cap']].reset_index(drop=True),Z_alt.reset_index(drop=True)],axis=1))
res2=sm.OLS(pooled2.y.to_numpy(dtype=float),X_alt).fit(cov_type='cluster',cov_kwds={'groups':pooled2.code})
print('Simple pooled slope',res2.params['foreign_pct'],'cluster SE',res2.bse['foreign_pct'])

import os
B=int(os.environ.get('JAPAN_BOOTSTRAP_REPS','5000'))
rng=np.random.default_rng(20261205)
results=np.zeros((B,6))
for i in range(B):
    freq=np.bincount(rng.integers(0,len(F),len(F)),minlength=len(F))
    results[i,:3]=estimate(freq,weight_style='observation')
    results[i,3:]=estimate(freq,weight_style='equal_type')
    if (i+1)%1000==0:print('Bootstrap',i+1,'of',B,flush=True)

summ=[]
for name,p,arr in [('Pooled flow, observation-weighted',point_obs,results[:,:3]),('Pooled flow, equal-type-weighted',point_eq,results[:,3:])]:
    d=arr[:,2]; s=d.std(ddof=1);z=p[2]/s; ci=np.quantile(d,[.025,.975]);p_norm=2*norm.sf(abs(z));p_sign=2*min(np.mean(d<=0),np.mean(d>=0))
    row={'specification':name,'n_firms_resampled':len(F),'n_stacked_flow_rows':len(pooled),'n_unique_flow_firms':pooled.code.nunique(),
         'slope_baseline':p[0],'slope_pooled_flow':p[1],'slope_contrast':p[2],
         'bootstrap_se':s,'z':z,'p_normal_approx':p_norm,'p_boot_sign_tail':p_sign,
         'ci_low_95':ci[0],'ci_high_95':ci[1], 'replications':B,
         'test_type':'post-hoc exploratory; joint firm bootstrap, all model controls by type'}
    summ.append(row)
    print(name,row,flush=True)

out=OUT/f'pooled_h5_bootstrap_{B}.csv'
pd.DataFrame(summ).to_csv(out,index=False)
np.savez_compressed(OUT/f'pooled_h5_draws_{B}.npz',replicates=results,observed_point=point_obs,equal_type_point=point_eq)
print('Created',out,flush=True)

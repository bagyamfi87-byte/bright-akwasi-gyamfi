import numpy as np, pandas as pd
from scipy.stats import norm
from pathlib import Path
import os
ROOT=Path(__file__).resolve().parents[1]
p=ROOT/'data'
OUT=ROOT/'reproduced_outputs'
OUT.mkdir(exist_ok=True)
F=pd.read_csv(p/'prime_ownership_1476.csv',dtype={'code':str});F['code']=F.code.astype(str)
assert len(F)==1476 and F.code.nunique()==1476
codes=F.code.to_list(); idx={c:i for i,c in enumerate(codes)}
models={}
for typ in ['baseline','scope','early','upgrade']:
 x=F.copy()
 if typ=='baseline': x['y']=x.mat_any_2023
 if typ=='scope': x=x[x.mat_status_2024=='Unavailable'].copy(); x['y']=x.mat_full_2025
 if typ=='early': x=x[x.mat_status_2023=='Unavailable'].copy(); x['y']=x.mat_any_2024
 if typ=='upgrade': x=x[x.mat_status_2024=='Partially available'].copy(); x['y']=x.mat_full_2025
 x=x.dropna(subset=['y','foreign_pct','log_cap','sector']).copy()
 sc=x.sector.value_counts();x['pool']=x.sector.where(x.sector.map(sc)>=15,'Other sectors')
 cat=sorted(x.pool.unique())
 X=np.column_stack([np.ones(len(x)),x.foreign_pct.to_numpy(),x.log_cap.to_numpy()]+[(x.pool==c).astype(float).to_numpy() for c in cat[1:]])
 y=x.y.to_numpy();ids=np.array([idx[c] for c in x.code]); models[typ]=(X,y,ids)
 print('model',typ, 'n',len(x),'k',X.shape[1],flush=True)
orig=[]
for typ,(X,y,ids) in models.items():orig.append(np.linalg.lstsq(X,y,rcond=None)[0][1])
orig=np.array(orig)
for B,seed in [(int(os.environ.get('JAPAN_BOOTSTRAP_REPS','5000')),20261204)]:
 rng=np.random.default_rng(seed); draw=np.empty((B,4))
 for b in range(B):
  freq=np.bincount(rng.integers(0,len(F),len(F)),minlength=len(F))
  for j,(typ,(X,y,ids)) in enumerate(models.items()):
   w=freq[ids];include=w>0;z=np.sqrt(w[include]);draw[b,j]=np.linalg.lstsq(X[include]*z[:,None],y[include]*z,rcond=None)[0][1]
  if (b+1)%1000==0: print(B,'bootstrap',b+1,flush=True)
 D=draw[:,[0]]-draw[:,[1,2,3]]
 est=orig[0]-orig[1:];SE=D.std(axis=0,ddof=1);t_obs=abs(est/SE)
 star=np.abs((D-est)/SE)
 order=np.argsort(-t_obs); probs=[]
 for j, ind in enumerate(order):probs.append((1 + np.sum(np.max(star[:,order[j:]],axis=1)>=t_obs[ind]))/(B+1))
 rw=np.empty(3);rw[order]=np.maximum.accumulate(probs)
 unadj=2*norm.sf(t_obs)
 rank=np.argsort(unadj); hsort=np.maximum.accumulate((3-np.arange(3))*unadj[rank]);holm=np.empty(3);holm[rank]=np.minimum(1,hsort)
 D_avg=D.mean(axis=1);Eavg=est.mean();seavg=D_avg.std(ddof=1)
 global_p=2*norm.sf(abs(Eavg/seavg))
 print('\nB=',B,'original',orig,'est',est,'standard errors',SE,'t=',t_obs)
 print('Unadjusted Gaussian p',unadj,'Holm p',holm,'joint bootstrap max-t RW stepdown p',rw)
 print('Correlation between 3 joint slopes',np.corrcoef(D,rowvar=False))
 print('AVERAGE contrast',Eavg,'SE',seavg,'normal p=',global_p,'bootstrap percentile CI',np.quantile(D_avg,[.025,.975]))
 names=['baseline - scope','baseline - early adoption','baseline - upgrade']
 tbl=pd.DataFrame({'test':names,'estimate':est,'bootstrap_SE':SE,'p_normal':unadj,'p_holm':holm,'p_joint_RW_max_t':rw,'CI_low':np.quantile(D,.025,axis=0),'CI_high':np.quantile(D,.975,axis=0)})
 tbl.to_csv(OUT/f'joint_multiplicity_{B}.csv',index=False)
 np.savez_compressed(OUT/f'joint_bootstrap_{B}.npz',replicate_model_slopes=draw,replicate_differences=D,original_model_slopes=orig,orig_contrasts=est,bootstrap_SE=SE)

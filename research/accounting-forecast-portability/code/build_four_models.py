import pandas as pd,numpy as np
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler
from pathlib import Path
OUT=Path(__file__).resolve().parent.parent / "results"
OUT.mkdir(exist_ok=True)
P=Path(__file__).resolve().parent.parent / "source_inputs"
t=pd.read_csv(P/'Accounting_Reconstructed_Training_Candidates.csv.gz')
e=pd.read_csv(P/'Accounting_SEC_Evaluation_Candidates.csv.gz')
h=pd.read_csv(P.parent/'source_extracts'/'01_extracted_records.csv.gz',usecols=['CIK','DATADATE','CAPX'])
t['CIK']=pd.to_numeric(t.CIK,errors='coerce').astype('Int64')
h['CIK']=pd.to_numeric(h.CIK,errors='coerce').astype('Int64')
t['next_date']=pd.to_datetime(t.next_date)
h['DATADATE']=pd.to_datetime(h.DATADATE)
assert not h.duplicated(['CIK','DATADATE']).any()
t=t.merge(h.rename(columns={'DATADATE':'next_date','CAPX':'next_comp_CAPX'}),on=['CIK','next_date'],how='left',validate='m:1')
t['COMP_target']=t.next_comp_CAPX/t.AT_historical
t=t[(t.INV_target.ge(0)&t.INV_target.le(1))&(t.COMP_target.ge(0)&t.COMP_target.le(1))].copy()
variables=['inv_sec_current','cash_sec','inv_comp_current','cash_che','cash_ch','AT_sec','AT_historical']
t=t.dropna(subset=variables)
t=t[(t.AT_sec>0)&(t.AT_historical>0)]
for name in ['sec','comp']:
 t[f'ln_{name}']=np.log(t['AT_sec'] if name=='sec' else t['AT_historical'])
e=e[(e.outcome>=0)&(e.outcome<=1)&(e.AT>0)&(e.CAPX>=0)&(e.CHE>=0)].copy()
e['inv_sec_current']=e.CAPX/e.AT
e['cash_sec']=e.CHE/e.AT
e['ln_sec']=np.log(e.AT)
e=e.replace([np.inf,-np.inf],np.nan).dropna(subset=['outcome','inv_sec_current','cash_sec','ln_sec'])
assert not e.duplicated(['cik','fye']).any()
assert len(t)==5349 and len(e)==19966,(len(t),len(e))
mods={
 'SEC / SEC target':(['inv_sec_current','cash_sec','ln_sec'],'INV_target'),
 'Comp CHE / SEC target':(['inv_comp_current','cash_che','ln_comp'],'INV_target'),
 'Comp CH / SEC target':(['inv_comp_current','cash_ch','ln_comp'],'INV_target'),
 'SEC / Comp target':(['inv_sec_current','cash_sec','ln_sec'],'COMP_target')
}
preds={'cik':e.cik,'fye':e.fye,'actual':e.outcome};stats=[]
y=e.outcome.to_numpy(float)
for label,(features,target) in mods.items():
 x=t[features].to_numpy(float)
 xe=e[['inv_sec_current','cash_sec','ln_sec']].to_numpy(float)
 lo=np.quantile(x,.01,axis=0);hi=np.quantile(x,.99,axis=0)
 sx=np.clip(x,lo,hi);sxe=np.clip(xe,lo,hi)
 sc=StandardScaler().fit(sx)
 model=Ridge(alpha=20).fit(sc.transform(sx),t[target].to_numpy(float))
 pr=np.clip(model.predict(sc.transform(sxe)),0,1)
 preds[label]=pr
 err=pr-y
 slope=np.cov(pr,y,ddof=1)[0,1]/np.var(pr,ddof=1)
 stats.append(dict(model=label,training_n=len(t),evaluation_n=len(e),evaluation_firms=e.cik.nunique(),MAE=np.mean(np.abs(err)),MSE=np.mean(err**2),RMSE=np.sqrt(np.mean(err**2)),bias=np.mean(err),median_AE=np.median(np.abs(err)),P90_AE=np.quantile(np.abs(err),.9),prediction_sd=np.std(pr,ddof=1),intercept=np.mean(y)-slope*np.mean(pr),slope=slope))
pd.DataFrame(stats).to_csv(OUT/'Accounting_Four_Model_Primary_Accuracy.csv',index=False)
pred=pd.DataFrame(preds)
pred.to_csv(OUT/'Accounting_Four_Model_Primary_Predictions.csv.gz',index=False,compression='gzip')
t.to_csv(OUT/'Accounting_Four_Model_Common_Training.csv.gz',index=False,compression='gzip')
labels=list(mods)
ids,inv=np.unique(e.cik.to_numpy(),return_inverse=True)
K=len(ids)
n=np.bincount(inv).astype(float)
M=[]
for label in labels:
 p=pred[label].to_numpy(float);loss=p-y
 M.append(np.column_stack([np.bincount(inv,weights=w,minlength=K) for w in [np.abs(loss),loss*loss,p,p*p,p*y]]))
rng=np.random.default_rng(20261130)
B=3000
from collections import defaultdict
buff=defaultdict(list)
Ysum=np.bincount(inv,weights=y,minlength=K)
for start in range(0,B,100):
 z=rng.multinomial(K,np.full(K,1/K),size=min(100,B-start))
 N=z@n
 Y=z@Ysum
 base=z@M[0]
 bm=base[:,2]/N
 bv=base[:,3]/N-bm*bm
 bc=base[:,4]/N-bm*Y/N
 bslope=np.where(bv>1e-14,bc/bv,np.nan)
 bsd=np.sqrt(np.maximum(bv,0))
 binter=Y/N-bslope*bm
 for j in range(1,4):
  a=z@M[j]
  pm=a[:,2]/N
  v=a[:,3]/N-pm*pm
  cov=a[:,4]/N-pm*Y/N
  slope=np.where(v>1e-14,cov/v,np.nan)
  sd=np.sqrt(np.maximum(v,0))
  intercept=Y/N-slope*pm
  for metric,vector in {'MAE':(a[:,0]-base[:,0])/N,'MSE':(a[:,1]-base[:,1])/N,'SD':sd-bsd,'slope':slope-bslope,'intercept':intercept-binter}.items():
   buff[(labels[j],metric)].append(vector)
ref=pd.DataFrame(stats).set_index('model')
results=[]
for (model,metric),pieces in buff.items():
 a=np.concatenate(pieces)
 column={'SD':'prediction_sd'}.get(metric,metric)
 difference=ref.loc[model,column]-ref.loc[labels[0],column]
 results.append(dict(comparison=model+' minus SEC / SEC target',metric=metric,difference=difference,ci_low=np.quantile(a,.025),ci_high=np.quantile(a,.975),bootstraps=B,cluster='CIK',conditioning='fixed fitted models'))
pd.DataFrame(results).to_csv(P/'Accounting_Four_Model_Primary_Clustered_CIs.csv',index=False)
pd.DataFrame(results).to_csv(OUT/'Accounting_Four_Model_Primary_Clustered_CIs.csv',index=False)
print('training',len(t),'firms',t.CIK.nunique(),'evaluation',len(e),'firms',e.cik.nunique())
print(pd.DataFrame(stats).to_string(index=False))

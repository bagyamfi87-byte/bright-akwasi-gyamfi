"""Re-estimate investment-only and CHE-only models, then conditional firm bootstrap."""
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler
ROOT=Path(__file__).resolve().parent.parent
T=pd.read_csv(ROOT/'results'/'Accounting_Four_Model_Common_Training.csv.gz')
E=pd.read_csv(ROOT/'source_inputs'/'Accounting_SEC_Evaluation_Candidates.csv.gz')
E=E[(E.outcome>=0)&(E.outcome<=1)&(E.AT>0)&(E.CAPX>=0)&(E.CHE>=0)].copy()
E['inv_sec_current']=E.CAPX/E.AT;E['cash_sec']=E.CHE/E.AT;E['ln_sec']=np.log(E.AT)
E=E.replace([np.inf,-np.inf],np.nan).dropna(subset=['outcome','inv_sec_current','cash_sec','ln_sec'])
assert len(T)==5349 and len(E)==19966
Y=E.outcome.to_numpy(float)
DEP=E[['inv_sec_current','cash_sec','ln_sec']].to_numpy(float)
def predict(feats):
 X=T[feats].to_numpy(float)
 lo=np.quantile(X,.01,axis=0);hi=np.quantile(X,.99,axis=0)
 scaler=StandardScaler().fit(np.clip(X,lo,hi))
 model=Ridge(alpha=20).fit(scaler.transform(np.clip(X,lo,hi)),T.INV_target.to_numpy(float))
 return np.clip(model.predict(scaler.transform(np.clip(DEP,lo,hi))),0,1)
base=np.abs(predict(['inv_sec_current','cash_sec','ln_sec'])-Y)
variants={'Investment only':['inv_comp_current','cash_sec','ln_sec'],
          'CHE cash only':['inv_sec_current','cash_che','ln_sec']}
firm_id,Eidx=np.unique(E.cik.to_numpy(),return_inverse=True)
K=len(firm_id);counts=np.bincount(Eidx,minlength=K)
rng=np.random.default_rng(20261130);B=3000
res=[]
for name,features in variants.items():
 loss_diff=np.abs(predict(features)-Y)-base
 firm_sums=np.bincount(Eidx,weights=loss_diff,minlength=K)
 boot=[]
 for _ in range(B):
  sampled=rng.integers(0,K,size=K)
  boot.append(firm_sums[sampled].sum()/counts[sampled].sum())
 res.append(dict(model=name,delta_mae=float(loss_diff.mean()),ci_low=float(np.quantile(boot,.025)),ci_high=float(np.quantile(boot,.975)),bootstrap_draws=B,firm_clusters=K,assumption='conditional on fixed fitted models'))
out=ROOT/'results'/'Accounting_Recomputed_Feature_CIs.csv'
pd.DataFrame(res).to_csv(out,index=False)
print(pd.DataFrame(res).to_string(index=False))

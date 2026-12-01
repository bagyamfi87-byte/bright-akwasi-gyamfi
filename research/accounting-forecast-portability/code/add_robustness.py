import pandas as pd,numpy as np
from pathlib import Path
OUT=Path(__file__).resolve().parent.parent / "results"
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge,LinearRegression
P=Path(__file__).resolve().parent.parent / "source_inputs";t=pd.read_csv(OUT/'Accounting_Four_Model_Common_Training.csv.gz');e=pd.read_csv(P/'Accounting_SEC_Evaluation_Candidates.csv.gz');e=e[(e.outcome>=0)&(e.outcome<=1)&(e.AT>0)&(e.CAPX>=0)&(e.CHE>=0)].copy();e['inv_sec_current']=e.CAPX/e.AT;e['cash_sec']=e.CHE/e.AT;e['ln_sec']=np.log(e.AT);e=e.replace([np.inf,-np.inf],np.nan).dropna(subset=['outcome','inv_sec_current','cash_sec','ln_sec']);print(len(e));assert len(e)==19966
xev=e[['inv_sec_current','cash_sec','ln_sec']].to_numpy();y=e.outcome.to_numpy()
def run(feats,alpha):
 xx=t[feats].to_numpy();lo=np.quantile(xx,.01,axis=0);hi=np.quantile(xx,.99,axis=0);sc=StandardScaler().fit(np.clip(xx,lo,hi));x=sc.transform(np.clip(xx,lo,hi));xe=sc.transform(np.clip(xev,lo,hi));model=LinearRegression().fit(x,t.INV_target) if alpha==0 else Ridge(alpha=alpha).fit(x,t.INV_target);pp=np.clip(model.predict(xe),0,1);return float(np.abs(pp-y).mean()),float(np.sqrt(np.mean((pp-y)**2)))
base=['inv_sec_current','cash_sec','ln_sec']; tests=[('All SEC',base),('Only investment from Compustat',['inv_comp_current','cash_sec','ln_sec']),('Only cash from Compustat CHE',['inv_sec_current','cash_che','ln_sec']),('Only cash from Compustat CH',['inv_sec_current','cash_ch','ln_sec']),('Only log assets from Compustat',['inv_sec_current','cash_sec','ln_comp']),('All Compustat CHE',['inv_comp_current','cash_che','ln_comp']),('All Compustat CH',['inv_comp_current','cash_ch','ln_comp'])]
rows=[]
for name,fs in tests:
 mae,rmse=run(fs,20);rows.append(dict(spec=name,MAE=mae,RMSE=rmse,training_n=len(t),evaluation_n=len(e)))
pd.DataFrame(rows).to_csv(OUT/'Accounting_One_Predictor_Source_Analyses.csv',index=False)
rows=[]
for alpha in [0,1,5,20,50]:
 for name,fs in [('SEC',base),('Comp CHE',tests[-2][1]),('Comp CH',tests[-1][1])]:
  mae,rmse=run(fs,alpha);rows.append(dict(alpha=alpha,source=name,MAE=mae,RMSE=rmse,train_n=len(t),test_n=len(e)))
pd.DataFrame(rows).to_csv(OUT/'Accounting_OLS_Ridge_Alpha_Robustness.csv',index=False)
print(pd.read_csv(OUT/'Accounting_One_Predictor_Source_Analyses.csv').to_string(index=False));print(pd.read_csv(OUT/'Accounting_OLS_Ridge_Alpha_Robustness.csv').to_string(index=False))

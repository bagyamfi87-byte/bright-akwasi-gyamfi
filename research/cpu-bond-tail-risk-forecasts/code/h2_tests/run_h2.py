import numpy as np,pandas as pd,pickle,sys
from pathlib import Path
from scipy.stats import norm
from statsmodels.stats.multitest import multipletests
root=Path(sys.argv[1]); out=Path(__file__).parent
rows=[]; daily=[]
for k in ['GB','BWX','BNDX','AGG']:
 a,b=[pickle.load(open(root/f'{k}_{s}.pkl','rb')) for s in ['RV','RV3']]
 assert np.array_equal(a['dates'],b['dates']) and np.allclose(a['r'],b['r'])
 y=np.asarray(a['r']); dates=pd.DatetimeIndex(a['dates'])
 for t in [.01,.025,.05]:
  z=pd.DataFrame(index=dates)
  for obj,m,n in [(a,'GM-CREDIT','credit'),(a,'GM-CREDIT-CPU','credit_cpu'),(b,'GM-RV-CREDIT','rates_credit'),(b,'GM-RV-CREDIT-CPU','rates_credit_cpu')]:
   q,e=np.asarray(obj['out'][m,t]); assert np.all(e[np.isfinite(e)]<0); z[n]=(y<=q)*(y-q)/(t*e)+q/e+np.log(-e)-1
  z=z.dropna();z['D']=z.credit-z.credit_cpu-z.rates_credit+z.rates_credit_cpu
  daily.append(z.assign(portfolio=k,alpha=t).rename_axis('date').reset_index())
  for label,mask in [('full',np.ones(len(z),bool)),('exclude_2020',z.index.year!=2020),('exclude_2025',z.index.year!=2025),('exclude_2020_03_13',z.index!=pd.Timestamp('2020-03-13'))]:
   x=z.D.values[mask]; n=len(x); m=x.mean(); u=x-m; lag=int(4*(n/100)**(2/9)); var=u@u+sum(2*(1-j/(lag+1))*(u[j:]@u[:-j]) for j in range(1,lag+1)); se=np.sqrt(var)/n; p=2*norm.sf(abs(m/se)); rng=np.random.default_rng(2026); draws=[]
   for block in [20,60]:
    st=rng.integers(n,size=(4999,int(np.ceil(n/block)))); idx=(st[:,:,None]+np.arange(block))%n; means=x[idx.reshape(4999,-1)[:,:n]].mean(1); lo,hi=np.quantile(means,[.025,.975]); pb=(1+np.sum(abs(means-m)>=abs(m)))/5000; draws.extend([lo,hi,pb])
   rows.append([k,t,label,n,m,se,m/se,p,*draws])
res=pd.DataFrame(rows,columns='portfolio alpha sample N contrast HAC_SE HAC_t HAC_p block20_low block20_high block20_p block60_low block60_high block60_p'.split());
for col in ['HAC_p','block20_p','block60_p']:res[col+'_Holm']=res.groupby('sample')[col].transform(lambda x:multipletests(x,method='holm')[1])
res.to_csv(out/'H2_tests.csv',index=False);pd.concat(daily).to_csv(out/'daily_losses.csv',index=False);print(res[res['sample']=='full'].to_string(index=False));print(res[(res.alpha==.025)].loc[:,['portfolio','sample','contrast','HAC_p','HAC_p_Holm']].to_string(index=False))

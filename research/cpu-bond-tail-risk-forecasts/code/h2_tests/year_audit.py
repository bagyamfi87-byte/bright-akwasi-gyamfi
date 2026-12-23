import pandas as pd,numpy as np
from scipy.stats import norm
from statsmodels.stats.multitest import multipletests
from pathlib import Path
p=Path(__file__).parent
d=pd.read_csv(p/'daily_losses.csv',parse_dates=['date']);d['year']=d.date.dt.year
assert np.allclose(d.D,d.credit-d.credit_cpu-d.rates_credit+d.rates_credit_cpu)
a=d.groupby(['portfolio','alpha','year']).D.agg(N='size',contrast='mean',total='sum').reset_index();a['share_of_total']=a.total/a.groupby(['portfolio','alpha']).total.transform('sum');a.to_csv(p/'annual_decomposition.csv',index=False)
rows=[]
for (k,t),g in d.groupby(['portfolio','alpha']):
 x=g.loc[g.year!=2022,'D'].to_numpy();n=len(x);m=x.mean();u=x-m;lag=int(4*(n/100)**(2/9));v=u@u+sum(2*(1-j/(lag+1))*(u[j:]@u[:-j]) for j in range(1,lag+1));se=np.sqrt(v)/n;ps=[2*norm.sf(abs(m/se))];rng=np.random.default_rng(2026)
 for b in [20,60]:
  st=rng.integers(n,size=(4999,int(np.ceil(n/b))));idx=(st[:,:,None]+np.arange(b))%n;means=x[idx.reshape(4999,-1)[:,:n]].mean(1);ps.append((1+sum(abs(means-m)>=abs(m)))/5000)
 rows.append([k,t,n,m,*ps])
r=pd.DataFrame(rows,columns=['portfolio','alpha','N','contrast','HAC_p','block20_p','block60_p']);
for c in ['HAC_p','block20_p','block60_p']:r[c+'_Holm']=multipletests(r[c],method='holm')[1]
r.to_csv(p/'exclude_2022.csv',index=False);print(r.to_string(index=False));print(a.query("portfolio=='AGG' and alpha==0.025").to_string(index=False))

from pathlib import Path
import os
for u in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS']:os.environ[u]='1'
import pandas as pd,numpy as np
from scipy.optimize import linprog
from scipy.stats import norm,chi2
import warnings
warnings.filterwarnings('ignore',message='Unrecognized options')
base=Path('author_only/original');P=base/'data/processed';out=Path('results');out.mkdir(exist_ok=True)
keys=['GB','BWX','BNDX','AGG'];tau=[.01,.025,.05]
def ar(k):return pd.read_csv(next(Path('portfolio/tables').glob(k+'*.csv')))
names=ar('Table3B_boot').Asset.unique()[:4]
r=pd.read_csv(P/'returns.csv',index_col=0,parse_dates=True)
def monthly(f):
 q=pd.read_csv(P/f,index_col=0);q.index=pd.PeriodIndex(q.index,freq='M');return q
C=monthly('controls_monthly.csv');U=monthly('cpu_monthly.csv').loc['2012-01':'2026-04']
B=pd.read_csv(next((base/'data/raw').glob('Basaglia*')));B.index=pd.PeriodIndex(pd.to_datetime(dict(year=B.year,month=B.month,day=1)),freq='M')
def z(x):return (x-x.mean())/x.std()
def panel(k):
 s=r[k].dropna();d=pd.DataFrame(dict(y=s,z=s/s.std(),lag=(s/s.std()).shift(),vix=z(np.log(r.VIX.dropna()).shift().reindex(s.index,method='ffill')),one=1.))
 pm=d.index.to_period('M')
 for c in C:d[c]=C[c].reindex(pm-1).values
 for c,x in [('cpu',U.cpu_index_narrow),('broad',U.cpu_index_broad),('news',U.cpnews_index_narrow),('alt',B.CPU_US.loc['2012-01':])]:
  d[c]=z(np.log(x)).reindex(pm-1).values
 d['delay']=z(np.log(U.cpu_index_narrow)).reindex(pm-2).values
 return d.dropna(subset=['vix','lag','cpu']+list(C))
def lp(X,y,q,wt=None,score=False):
 if wt is None:wt=np.ones(len(y))
 a=linprog(y,A_eq=X.T,b_eq=q*(wt@X),bounds=np.column_stack((np.zeros(len(y)),wt)),method='highs-ds',options={'threads':1,'presolve':False,'primal_feasibility_tolerance':1e-8,'dual_feasibility_tolerance':1e-8})
 if not a.success:raise ValueError(a.message)
 b=a.eqlin.marginals
 if score:
  u=y-X@b;loss=wt@(u*(q-(u<0)))
  assert abs(loss-(q*(wt@y)-a.fun))<1e-5
  return b,q-a.x,loss
 return b
def hac(x,L=None):
 x=np.array(x).reshape(len(x),-1);n=len(x);x=x-x.mean(0);L=L or int(4*(n/100)**(2/9));v=x.T@x
 for j in range(1,L+1):
  a=x[j:].T@x[:-j];v+=(1-j/(L+1))*(a+a.T)
 return v/n**2
def test(x):
 se=hac(x)[0,0]**.5;m=np.mean(x);return m,se,m/se,2*norm.sf(abs(m/se))
def holm(p):
 p=np.array(p);idx=np.argsort(p);a=np.zeros_like(p);a[idx]=np.minimum(1,np.maximum.accumulate(p[idx]*np.arange(len(p),0,-1)));return a

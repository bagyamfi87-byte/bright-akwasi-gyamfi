from common import *
from scipy.optimize import minimize
from scipy.signal import lfilter
from scipy.special import gammaln,stdtrit
from multiprocessing import Pool
# Rolling sensitivity: Hansen skewed-t innovations. Shared, fixed beta(1,3) lag weights.
def shape(n,l):
 lc=gammaln((n+1)/2)-gammaln(n/2)-.5*np.log(np.pi*(n-2))
 a=4*l*np.exp(lc)*(n-2)/(n-1);b=np.sqrt(1+3*l*l-a*a)
 return a,b,lc
def innov(n,l):
 a,b,_=shape(n,l);p=np.array(tau)[:,None]*np.r_[1.,(np.arange(400)+.5)/400]
 assert p.max()<=(1-l)/2+1e-10
 v=(stdtrit(n,p/(1-l))*np.sqrt((n-2)/n)*(1-l)-a)/b
 return np.stack([v[:,0],v[:,1:].mean(1)],axis=1)
def vol(p,y,X):
 m,a,b,c,n,l=p[:6];t=np.exp(c+X@p[6:]);x=(y-m)**2/t
 h=lfilter([1.],[1.,-b],np.r_[1.,1-a-b+a*x[:-1]])
 return t*h
def fit(y,X,starts):
 v=np.log(y.var())
 def fun(p):
  m,al,be,c,n,l=p[:6]
  if al+be>=1:return 1e7+1e6*(al+be-1)
  s=vol(p,y,X)
  if np.min(s)<=0:return 1e8
  a,b,lc=shape(n,l);u=(y-m)/np.sqrt(s)*b+a
  f=(.5*np.log(s)+.5*(n+1)*np.log1p((u/(1+np.sign(u)*l))**2/(n-2))).sum()-len(y)*(lc+np.log(b))
  return f
 bounds=[(-1,1),(.0001,.5),(.3,.999),(v-5,v+5),(2.1,100),(-.89,.89)]+[(-5,5)]*X.shape[1]
 best=None
 for start in starts:
  z1=minimize(fun,start,bounds=bounds,method='SLSQP',constraints=[dict(type='ineq',fun=lambda p:.9999-p[1]-p[2])],options={'ftol':1e-7,'maxiter':300})
  if z1.success and (best is None or z1.fun<best.fun):best=z1
 if best is None:raise RuntimeError('optimization failed')
 return best
def run(k):
 def fred(key):
  df=pd.read_csv(next((base/'data/raw/fred').glob('*'+key+'.csv')),index_col=0,parse_dates=True)
  return pd.to_numeric(df[key],errors='coerce').loc['2013-01':'2026-05-08']
 y=r[k].dropna().loc[:'2026-01'];pm=y.index.to_period('M');d=fred('DGS10');cr=fred('BAA10Y')
 rv=np.log(d.diff().groupby(d.index.to_period('M')).std());credit=cr.groupby(cr.index.to_period('M')).mean()
 def mid(x,lag=1):
  w=np.arange(12,0,-1)**2;v=np.array([z(x).reindex(pm-lag-i).values for i in range(12)]);return (w/w.sum())@v
 X=np.column_stack([mid(rv.loc[:'2026-04']),mid(credit.loc[:'2026-04']),mid(np.log(U.cpu_index_narrow)),mid(np.log(U.cpu_index_narrow),2),mid(np.log(U.cpu_index_broad)),mid(np.log(B.CPU_US.loc['2012-01':]))])
 assert np.isfinite(X).all()
 y=y.values;warm={};loss={i:[] for i in range(5)}
 for t in range(1000,len(y),20):
  win=slice(t-1000,t);ext=slice(t-1000,t+20);u=y[win];v=np.log(u.var())
  for i in range(5):
   xx=X[:,[0,1]+([i+1] if i else [])]
   ini=[np.r_[baseline.x,0.]] if i else [np.r_[u.mean(),.06,.92,v,6.,-.05,0.,0.]]
   if i in warm:ini.append(warm[i])
   fit1=fit(u,xx[win],ini)
   if i==0:baseline=fit1
   p=fit1.x if not i or fit1.fun<=baseline.fun+1e-5 else np.r_[baseline.x,0.]
   warm[i]=p
   sg=np.sqrt(vol(p,y[ext],xx[ext])[1000:]);pr=p[0]+sg[:,None,None]*innov(*p[4:6])
   q,e=pr[:,:,0],pr[:,:,1];a=y[t:t+20,None]
   loss[i].append((a<=q).astype(float)*(a-q)/(np.array(tau)*e)+q/e+np.log(-e)-1)
  if t%500==0: print(k,t,flush=True)
 loss={i:np.concatenate(v) for i,v in loss.items()}
 rows=[]
 for i in range(1,5):
  for j,a in enumerate(tau):
   m,s,ts,p=test((loss[0]-loss[i])[:,j]);rows.append([k,a,['cpu','delay','broad','alt'][i-1],len(y)-1000,m,s,ts,p])
 return rows
if __name__=='__main__':
 with Pool(4) as p:v=sum(p.map(run,keys),[])
 z1=pd.DataFrame(v,columns='key tau variable N gain se t p'.split());z1['holm']=holm(z1.p);z1.to_csv(out/'joint.csv',index=False)

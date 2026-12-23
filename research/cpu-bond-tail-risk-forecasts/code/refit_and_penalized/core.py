
import os
for u in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS']:os.environ[u]='1'
import ctypes,numpy as np,pandas as pd,glob
from scipy.optimize import minimize
from scipy.special import gammaln,stdtrit
H=os.path.dirname(os.path.abspath(__file__));lib=ctypes.CDLL(H+'/gm.so');dp=ctypes.POINTER(ctypes.c_double);ip=ctypes.POINTER(ctypes.c_int)
A=H+'/data/'
c=lambda x:x.ctypes.data_as(dp)
def gm(p,r,mi,L,grad=True,var=False):
    p=np.ascontiguousarray(p,float);k=L.shape[0];g=np.zeros(len(p));v=np.zeros(len(r));val=ctypes.c_double()
    rc=lib.gm(c(p),k,c(r),len(r),mi.ctypes.data_as(ip),L.shape[1],c(L),ctypes.byref(val),c(g) if grad else None,c(v) if var else None)
    if rc or not np.isfinite(val.value): return (1e9,np.zeros(len(p))) if not var else None
    return v if var else (val.value,g)
R=pd.read_csv(A+'returns.csv',index_col=0,parse_dates=True)
U=pd.read_csv(A+'cpu_monthly.csv',index_col=0);U.index=pd.PeriodIndex(U.index,freq='M')
def fred(k):
    d=pd.read_csv(A+k+'.csv',index_col=0,parse_dates=True).iloc[:,0];return pd.to_numeric(d,errors='coerce').loc['2013-01-01':'2026-05-08']
y=fred('DGS10');cr=fred('BAA10Y')
rv=np.log(y.diff().groupby(y.index.to_period('M')).std());cr=cr.groupby(cr.index.to_period('M')).mean()
lc=np.log(U.cpu_index_narrow)
def rec(fun,m=60):
    o=lc*np.nan
    for i in range(m,len(lc)): o.iloc[i]=fun(lc.values[:i],lc.values[i])
    return o
def trend(h,x):
    i=np.arange(len(h));b=np.polyfit(i,h,1);return x-np.polyval(b,len(h))
def ar1(h,x):
    b=np.polyfit(h[:-1],h[1:],1);return x-np.polyval(b,h[-1])
CPU={'level':lc,'detrend':rec(trend),'ar1':rec(ar1),'change':lc.diff()}
def const(eta,lam):
    l=gammaln((eta+1)/2)-gammaln(eta/2)-.5*np.log(np.pi*(eta-2));a=4*lam*np.exp(l)*(eta-2)/(eta-1);return a,np.sqrt(1+3*lam**2-a*a)
def quant(eta,lam,p):
    a,b=const(eta,lam);p=np.asarray(p);lo=p<(1-lam)/2;v=np.where(lo,p/(1-lam),.5+(p-(1-lam)/2)/(1+lam))
    return (stdtrit(eta,v)*np.sqrt((eta-2)/eta)*np.where(lo,1-lam,1+lam)-a)/b

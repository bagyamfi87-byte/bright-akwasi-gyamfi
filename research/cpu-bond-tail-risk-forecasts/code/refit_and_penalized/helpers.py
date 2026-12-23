import pickle,sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from core import *
from scipy.stats import norm,chi2
AL=[.01,.025,.05];PT=['GB','BWX','BNDX','AGG']
def fz(y,q,e,a): return (y<=q)*(y-q)/(a*e)+q/e+np.log(-e)-1
def frame(f):
    O=pickle.load(open(f,'rb'));rows=[];dg=[]
    rr={k:R[k].dropna() for k in PT}
    for k,name,s,dt,x,nll,near,ns,res in O:
        y=rr[k];n=len(res[0][0]);d=y.index[s:s+n];v=y.values[s:s+n]
        for a,(q,e) in zip(AL,res): rows.append(pd.DataFrame({'portfolio':k,'alpha':a,'model':name,'date':d,'y':v,'q':q,'e':e,'L':fz(v,q,e,a)}))
        th=x[6::2];w=x[7::2];dg.append([k,name,dt,nll,near,ns,x[1]+x[2],np.abs(th).max() if len(th) else 0,int((np.abs(th)>4.99).any()),int(((w>49.9)|(w<1.0002)).any()),x[4]])
    return pd.concat(rows,ignore_index=True),pd.DataFrame(dg,columns='portfolio model date nll near nstart persist maxtheta thbound wbound eta'.split())
def hac(x,L=None):
    n=len(x);m=x.mean();u=x-m;L=int(4*(n/100)**(2/9)) if L is None else L
    v=u@u+sum(2*(1-j/(L+1))*(u[j:]@u[:-j]) for j in range(1,L+1));se=np.sqrt(v)/n;return m,se,2*norm.sf(abs(m/se))
def holm(p):
    p=np.asarray(p);o=p.argsort();r=np.empty(len(p));c=0
    for j,i in enumerate(o): c=max(c,min(1,(len(p)-j)*p[i]));r[i]=c
    return r
def bootp(x,b,B=99999,seed=2026):
    rng=np.random.default_rng(seed+b);n=len(x);k=int(np.ceil(n/b));m=x.mean();c_=np.r_[0,np.cumsum(np.r_[x,x])];L=np.full(k,b);L[-1]=n-b*(k-1);cnt=0
    for z in range(0,B,10000):
        st=rng.integers(n,size=(min(10000,B-z),k));cnt+=(np.abs((c_[st+L]-c_[st]).sum(1)/n-m)>=abs(m)-1e-15).sum()
    return (1+cnt)/(B+1)
def wide(F,v='level'):
    P=F.pivot_table(index=['portfolio','alpha','date'],columns='model',values='L').reset_index()
    P=P.rename(columns={'C':'credit','CR':'rates_credit',f'C+{v}':'credit_cpu',f'CR+{v}':'rates_credit_cpu'})
    P['Gc']=P.credit-P.credit_cpu;P['Gcr']=P.rates_credit-P.rates_credit_cpu;P['D']=P.Gc-P.Gcr;P['year']=P.date.dt.year;return P
def fam(P,var,ex=None,boot=False):
    Rr=[]
    for k in PT:
        for a in AL:
            q=P[(P.portfolio==k)&(P.alpha==a)].sort_values('date')
            if ex: q=q[q.year!=ex]
            x=q[var].to_numpy();m,se,p=hac(x);Rr.append([k,a,len(x),m,se,p]+([bootp(x,20),bootp(x,60)] if boot else []))
    t=pd.DataFrame(Rr,columns=['portfolio','alpha','N','mean','se','p']+(['b20','b60'] if boot else []))
    for c_ in [c for c in ('p','b20','b60') if c in t]: t[c_+'_H']=holm(t[c_])
    return t
_s={}
def supsim(m,S=40000,N=2000):
    if m not in _s:
        rng=np.random.default_rng(7);w=int(m*N);o=[]
        for _ in range(40):
            B=np.concatenate([np.zeros((S//40,1)),np.cumsum(rng.standard_normal((S//40,N)),1)],1);o.append(np.abs(B[:,w:]-B[:,:-w]).max(1)/np.sqrt(w))
        _s[m]=np.concatenate(o)
    return _s[m]
def fluct(P,var,m):
    T=[]
    for k in PT:
        for a in AL:
            q=P[(P.portfolio==k)&(P.alpha==a)].sort_values('date');x=q[var].to_numpy();n=len(x);w=int(m*n);s2=hac(x)[1]**2*n;c_=np.r_[0,np.cumsum(x)];f=(c_[w:]-c_[:-w])/np.sqrt(w*s2);i=np.abs(f).argmax();s=supsim(m)
            T.append([k,a,w,f[i],(1+(s>=abs(f[i])).sum())/(len(s)+1),str(q.date.iloc[i])[:10],str(q.date.iloc[i+w-1])[:10]])
    t=pd.DataFrame(T,columns='portfolio alpha window maxF p start end'.split());t['p_H']=holm(t.p);return t

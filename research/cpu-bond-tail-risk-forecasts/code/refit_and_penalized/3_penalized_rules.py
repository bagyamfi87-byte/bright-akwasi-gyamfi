import sys,pickle,time
import os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from core import *
from multiprocessing import Pool
AL=[.01,.025,.05]
LAM=[0.,1.,3.,10.,30.,100.,1000.]
CON=lambda m:[{'type':'ineq','fun':lambda x:.9999-x[1]-x[2],'jac':lambda x:np.r_[0.,-1.,-1.,np.zeros(m-3)]}]
def pen(p,r,mi,L,lam):
    v,g=gm(p,r,mi,L)
    if lam: th=p[6::2];g=g.copy();g[6::2]+=2*lam*th;v=v+lam*(th@th)
    return v,g
def best(st,r,mi,L,lam,b):
    z=[]
    for x in st:
        try:
            f=minimize(pen,x,args=(r,mi,L,lam),jac=True,method='SLSQP',bounds=b,constraints=CON(len(x)),options={'maxiter':600,'ftol':1e-8})
            if np.isfinite(f.fun) and f.x[1]+f.x[2]<=.99991: z.append((f.x,f.fun))
        except Exception: pass
    return min(z,key=lambda f:f[1])[0]
def dl(x,r,v):
    eta,lam=x[4:6];a,b=const(eta,lam);l=gammaln((eta+1)/2)-gammaln(eta/2)-.5*np.log(np.pi*(eta-2));z=(r-x[0])/np.sqrt(v);q=(b*z+a)/np.where(z>=-a/b,1+lam,1-lam)
    return -(np.log(b)+l-.5*np.log(v)-(eta+1)/2*np.log1p(q*q/(eta-2)))
def fzl(y,q,e,a): return (y<=q)*(y-q)/(a*e)+q/e+np.log(-e)-1
def qe(x,sg): return [(x[0]+sg*quant(x[4],x[5],al),x[0]+sg*quant(x[4],x[5],(np.arange(400)+.5)/400*al).mean()) for al in AL]
def setup(k):
    s=R[k].dropna();d=s.index;r=np.ascontiguousarray(s.values);pm=d.to_period('M')
    X={n:np.column_stack([v.reindex(pm-j).values for j in range(1,13)]) for n,v in {'C':cr,'R':rv,**CPU}.items()}
    ok=np.logical_and.reduce([np.isfinite(X[n]).all(1) for n in ('C','R','level')]);return d,r,pm,X,int(np.argmax(ok))+1000
def slsqp(x0,a,b):
    f=minimize(gm,x0,args=a,jac=True,method='SLSQP',bounds=b,constraints=[{'type':'ineq','fun':lambda x:.9999-x[1]-x[2],'jac':lambda x:np.r_[0.,-1.,-1.,np.zeros(len(x)-3)]}],options={'maxiter':800,'ftol':1e-9})
    return f.x,f.fun,f.success
def lbfgs(x0,a,b):
    # persistence s=al+be and share u=al/s make the constraint a simple bound
    def F(z):
        x=z.copy();x[1]=z[1]*z[2];x[2]=z[2]*(1-z[1]);v,g=gm(x,*a);h=g.copy();h[1]=z[2]*(g[1]-g[2]);h[2]=z[1]*g[1]+(1-z[1])*g[2];return v,h
    z=np.array(x0,float);s=min(x0[1]+x0[2],.9998);z[1]=x0[1]/(x0[1]+x0[2]);z[2]=s
    bb=list(b);bb[1]=(1e-4,.62);bb[2]=(.31,.9999)
    f=minimize(F,z,jac=True,method='L-BFGS-B',bounds=bb,options={'maxiter':1500,'ftol':1e-12,'gtol':1e-6,'maxcor':20});z=f.x;x=z.copy();x[1]=z[1]*z[2];x[2]=z[2]*(1-z[1])
    good=x[1]<=.5+1e-9 and x[2]>=.3-1e-9;return x,(f.fun if good else 1e9),f.success
def job(t):
    k,lo,hi,mode,seed,NS=t;d,r,pm,X,start=setup(k);out=[]
    M=[('G',[]),('C',['C']),('CR',['C','R']),('C+level',['C','level']),('CR+level',['C','R','level'])]
    for s in list(range(start,len(r),20))[lo:hi]:
        rng=np.random.default_rng([seed,s]);e=min(s+20,len(r));w=slice(s-1000,s);wx=slice(s-1000,e);rw=r[w].copy();lv=np.log(rw.var());p=pm[wx];per=pd.PeriodIndex(sorted(set(p)));mx=np.searchsorted(per.asi8,p.asi8).astype(np.int32);first=[int(np.argmax(mx==j)) for j in range(len(per))]
        # scales for the validation split use its own 750 fitting days
        def scale(n,z): return np.ascontiguousarray((X[n][wx][first]-X[n][z].mean())/X[n][z].std())
        for name,dr in M:
            q=len(dr);b=[(-1,1),(1e-4,.5),(.3,.999),(lv-5,lv+5),(2.1,100),(-.9,.9)]+[(-5,5),(1.0001,50)]*q
            mk=lambda z:np.ascontiguousarray(np.stack([scale(n,z) for n in dr])) if q else np.zeros((0,len(per),12))
            L1=mk(slice(s-1000,s-250));L2=mk(slice(s-1000,s-400));L=mk(w);xs=[]
            for _ in range(NS):
                al=rng.uniform(.02,.15);xs.append(np.r_[rw.mean(),al,rng.uniform(.6,.97-al),lv+rng.normal(0,.3),rng.uniform(3.5,20),rng.uniform(-.3,.3),np.ravel([[rng.uniform(-.7,.7),np.exp(rng.uniform(np.log(1.05),np.log(30)))] for _ in dr])])
            base=np.r_[rw.mean(),.06,.92,lv,8.,0.,np.tile([.05,3.],q)];grid=LAM if q else [0.];pv=pf=p2=None;res={}
            for lam in grid[::-1]:                     # from strong to no penalty, warm started
                st=[base]+xs
                x1=best(st+([pv] if pv is not None else []),rw[:750].copy(),mx[:750].copy(),L1,lam*.75,b);pv=x1
                v=gm(x1,rw,mx[:1000].copy(),L1,False,True)[750:];y=rw[750:];ls=dl(x1,y,v).mean();fs=np.mean([fzl(y,*z,a).mean() for z,a in zip(qe(x1,np.sqrt(v)),AL)])
                x2=best(st+([p2] if p2 is not None else []),rw[:600].copy(),mx[:600].copy(),L2,lam*.6,b);p2=x2
                v=gm(x2,rw,mx[:1000].copy(),L2,False,True)[600:];l2=dl(x2,rw[600:],v).mean()
                x=best(st+([pf] if pf is not None else []),rw,mx[:1000].copy(),L,lam,b);pf=x
                res[lam]=(x,(ls,fs,l2),fs,qe(x,np.sqrt(gm(x,r[wx].copy(),mx,L,False,True)[1000:])))
            for l in grid: out.append((k,f'{name}|{l:g}',s,str(d[s].date()),res[l][0],res[l][1],0,1,res[l][3]))
    return out
if __name__=='__main__':
    H=os.path.dirname(os.path.abspath(__file__));mode,seed,NS=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);only=sys.argv[4:]or['GB','BWX','BNDX','AGG'];T=[]
    for k in only:
        d,r,pm,X,st=setup(k);n=len(range(st,len(r),20))
        T+=[(k,i,min(i+13,n),mode,seed,NS) for i in range(0,n,13)]
    t=time.time();O=[]
    with Pool(2) as P:
        for i,o in enumerate(P.imap_unordered(job,T)): O+=o;print(i+1,len(T),round(time.time()-t),flush=True);pickle.dump(O,open(f'{H}/fits/reg2_{mode}{seed}.pkl','wb'))

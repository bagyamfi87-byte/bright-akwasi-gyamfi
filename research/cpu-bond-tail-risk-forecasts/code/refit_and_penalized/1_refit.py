import sys,pickle,time
import os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from core import *
from multiprocessing import Pool
AL=[.01,.025,.05]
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
    k,lo,hi,mode,seed,NS=t;d,r,pm,X,start=setup(k);opt=slsqp if mode=='A' else lbfgs;out=[];warm={}
    S=list(range(start,len(r),20))[lo:hi]
    cp=list(CPU) if mode=='A' else ['level']
    M=[('C',['C'],None),('CR',['C','R'],'C')]+[x for v in cp for x in ((f'C+{v}',['C',v],'C'),(f'CR+{v}',['C','R',v],'CR'))]
    for s in S:
        rng=np.random.default_rng([seed,s]);e=min(s+20,len(r));w=slice(s-1000,s);wx=slice(s-1000,e);rw=r[w];lv=np.log(rw.var());p=pm[wx];per=pd.PeriodIndex(sorted(set(p)));mx=np.searchsorted(per.asi8,p.asi8).astype(np.int32);first=[int(np.argmax(mx==j)) for j in range(len(per))]
        Z={n:np.ascontiguousarray((X[n][wx][first]-X[n][w].mean())/X[n][w].std()) for n in set(sum((m[1] for m in M),[]))}
        fit={}
        for name,dr,par in M:
            L=np.ascontiguousarray(np.stack([Z[n] for n in dr]));q=len(dr);a=(rw,mx[:1000].copy(),L);b=[(-1,1),(1e-4,.5),(.3,.999),(lv-5,lv+5),(2.1,100),(-.9,.9)]+[(-5,5),(1.0001,50)]*q
            st=[np.r_[rw.mean(),.06,.92,lv,8.,0.,np.tile([0.,3.],q)]]
            if par: st+=[np.r_[fit[par][0],0.,3.],np.r_[fit[par][0],.3,3.],np.r_[fit[par][0],-.3,3.]]
            if name in warm: st.append(warm[name])
            while len(st)<NS:
                al=rng.uniform(.02,.15);x=np.r_[rw.mean(),al,rng.uniform(.6,.97-al),lv+rng.normal(0,.3),rng.uniform(3.5,20),rng.uniform(-.3,.3),np.ravel([[rng.uniform(-1,1),np.exp(rng.uniform(np.log(1.05),np.log(30)))] for _ in dr])];st.append(x)
            z=[]
            for x in st:
                try: z.append(opt(x,a,b))
                except Exception: pass
            z=[f for f in z if np.isfinite(f[1]) and f[0][1]+f[0][2]<=.99991];f=min(z,key=lambda f:f[1])
            if par and fit[par][1]<f[1]-1e-7: f=(np.r_[fit[par][0],0.,3.],fit[par][1],True)
            fit[name]=(f[0],f[1]);warm[name]=f[0];x=f[0]
            v=gm(x,r[wx].copy(),mx,L,False,True)[1000:];sg=np.sqrt(v);res=[]
            for al in AL:
                qq=x[0]+sg*quant(x[4],x[5],al);es=x[0]+sg*quant(x[4],x[5],(np.arange(400)+.5)/400*al).mean();res.append((qq,es))
            near=sum(g[1]<f[1]+1e-2 for g in z)
            out.append((k,name,s,str(d[s].date()),x,f[1],near,len(z),res))
    return out
if __name__=='__main__':
    H=os.path.dirname(os.path.abspath(__file__));mode,seed,NS=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);only=sys.argv[4:]or['GB','BWX','BNDX','AGG'];T=[]
    for k in only:
        d,r,pm,X,st=setup(k);n=len(range(st,len(r),20))
        T+=[(k,i,min(i+13,n),mode,seed,NS) for i in range(0,n,13)]
    t=time.time();O=[]
    with Pool(2) as P:
        for i,o in enumerate(P.imap_unordered(job,T)): O+=o;print(i+1,len(T),round(time.time()-t),flush=True);pickle.dump(O,open(f'{H}/fits/fit_{mode}{seed}.pkl','wb'))

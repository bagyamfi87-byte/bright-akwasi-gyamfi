"""Builds the refit and penalized-forecast results (Table 10 B-D, Tables A20-A26) from the saved fits."""
from helpers import *
OUT=H+'/output/';FI=H+'/fits/';M4=['C','CR','C+level','CR+level'];GRID=[0.,1.,3.,10.,30.,100.,1000.]
def load(f): return pickle.load(open(FI+f,'rb'))
def losses(rows,v='level'):
    pickle.dump(rows,open(FI+'_tmp.pkl','wb'));F,_=frame(FI+'_tmp.pkl');os.remove(FI+'_tmp.pkl');return F
def supboot(x,mu,B=9999,bl=20,seed=5):
    rg=np.random.default_rng(seed);N=len(x);m=int(mu*N);L=int(4*(N/100)**(2/9))
    def st(X):
        z=X-X.mean(1,keepdims=True);v=(z*z).mean(1)
        for j in range(1,L+1): v=v+2*(1-j/(L+1))*(z[:,j:]*z[:,:-j]).sum(1)/N
        c=np.concatenate([np.zeros((len(X),1)),X.cumsum(1)],1);return np.abs(c[:,m:]-c[:,:-m]).max(1)/np.sqrt(m*v)
    s0=st(x[None])[0];z=x-x.mean();k=int(np.ceil(N/bl));cnt=d=0
    while d<B:
        n=min(500,B-d);ix=(rg.integers(0,N,(n,k))[:,:,None]+np.arange(bl))%N;cnt+=(st(z[ix.reshape(n,-1)[:,:N]])>=s0).sum();d+=n
    return (1+cnt)/(B+1)
def report(P,name,windows=(.12,)):
    t=fam(P,'D',boot=True);e=fam(P,'D',2022);t['p_H_without_2022']=e.p_H.values;t['mean_without_2022']=e['mean'].values
    for v in ('Gc','Gcr'): g=fam(P,v);t[v]=g['mean'].values;t[v+'_H']=g.p_H.values
    for mu in windows:
        f=fluct(P,'D',mu);p=[supboot(P[(P.portfolio==r.portfolio)&(P.alpha==r.alpha)].sort_values('date').D.to_numpy(),mu) for r in f.itertuples()]
        for c in ('maxF','start','end','p_H'): t[f'fluct{mu}_{c}']=f[c].values
        t[f'fluct{mu}_boot_H']=holm(p)
    t.to_csv(OUT+name+'.csv',index=False);print(name);print(t[t.portfolio=='AGG'][['alpha','mean','p_H','b20_H','b60_H',f'fluct{windows[0]}_boot_H']].round(4).to_string(index=False),flush=True)
def dq(h,q,a,L=4):
    hs=h.astype(float)-a;y=hs[L:];X=np.column_stack([np.ones(len(y))]+[hs[L-j:-j] for j in range(1,L+1)]+[q[L:]]);b=np.linalg.lstsq(X,y,rcond=None)[0];return chi2.sf(b@X.T@X@b/(a*(1-a)),X.shape[1])
def extras(F,name):
    o=[]
    for (k,a,m),q in F[F.model.isin(M4)].groupby(['portfolio','alpha','model']):
        q=q.sort_values('date');h=(q.y<=q.q).to_numpy();o.append([k,a,m,100*h.mean(),dq(h,q.q.to_numpy(),a)])
    pd.DataFrame(o,columns=['portfolio','alpha','model','hit','dq_p']).to_csv(OUT+name+'_calibration.csv',index=False);o=[]
    for b in ('C','CR'):
        for k in PT:
            N={}
            for m in (b,b+'+level'):
                q=F[(F.portfolio==k)&(F.alpha==.025)&(F.model==m)].sort_values('date');w=np.minimum(1,.5/-q.e.to_numpy());r=np.expm1(q.y.to_numpy()/100);g=w*r;old=w*(1+r)/(1+g);N[m]=g-5e-4*np.abs(w-np.r_[0,old[:-1]])
            m0,se,p=hac((N[b+'+level']-N[b])*252e4);o.append([b,k,m0,se,p])
    pd.DataFrame(o,columns=['benchmark','portfolio','net_gain_bp','se','p']).to_csv(OUT+name+'_returns.csv',index=False)
if __name__=='__main__':
    # complete refit: keep the better optimum of the two optimizers for each fit
    A,B=load('fit_A2026.pkl'),{(o[0],o[1],o[2]):o for o in load('fit_B777.pkl')}
    best=[min([o]+([B[o[0],o[1],o[2]]] if (o[0],o[1],o[2]) in B else []),key=lambda z:z[5]) for o in A];F=losses(best)
    report(wide(F),'refit_level',(.12,.24));extras(F,'refit_level')
    for v in ('detrend','ar1','change'): report(wide(F,v),'refit_'+v)
    # main penalized run: each model selects its own penalty by log score
    O=[(o[0],o[1].split('|')[0])+tuple(o[2:]) for o in load('reg_A2027.pkl') if o[1].endswith('|ls')];F=losses(O);report(wide(F),'penalized_main',(.12,.24));extras(F,'penalized_main')
    # alternative rules (second set of fits): validation scores are (log score 750/250, FZ0 750/250, log score 600/400)
    S={}
    for o in load('reg2_A99.pkl'): nm,l=o[1].split('|');S[o[0],o[2],nm,float(l)]=o
    keys=sorted({(k,s) for k,s,_,_ in S})
    for rule in ('own_new_starts','own_fz0','own_600_400','same_within_pair','common','common_600_400'):
        out=[]
        for k,s in keys:
            sc=lambda m,l,j:S[k,s,m,l][5][j]
            if rule.startswith('common'):
                j=2 if '600' in rule else 0;l=min(GRID,key=lambda l:sum(sc(m,l,j) for m in M4));ch={m:l for m in M4}
            elif rule=='same_within_pair':
                ch={}
                for a,b in (('C','C+level'),('CR','CR+level')): ch[a]=ch[b]=min(GRID,key=lambda l:sc(a,l,0)+sc(b,l,0))
            else:
                j={'own_new_starts':0,'own_fz0':1,'own_600_400':2}[rule];ch={m:min(GRID,key=lambda l:sc(m,l,j)) for m in M4}
            for m in M4: o=S[k,s,m,ch[m]];out.append((k,m,s,o[3],o[4],ch[m],0,1,o[8]))
        report(wide(losses(out)),'penalized_'+rule)

exec(COMMON, globals())
S0['cb96']=S0.cb96&(S0.confirmed_buyback==True)
S,UU,Sp=build(P); d0=panel(S,UU)
os.makedirs(B+'rev46/data',exist_ok=True); os.makedirs(B+'rev46/figs',exist_ok=True)
# ---------- 1. event study with covariance ----------
d0['hb']=np.floor(d0.et/2).astype(int); bins=[b for b in sorted(d0.hb.unique()) if b!=-1]
dE=d0.copy()
for b in bins: dE[f'e{b+10}']=(dE.high*(dE.hb==b)).astype(int)
ev=[f'e{b+10}' for b in bins]; TE,_,_=ppml(dE,ev)
beta=TE['b']; V=TE['V']; hb=np.array(bins)
pre=hb<-1; post=hb>=0
pickle.dump(dict(beta=beta,V=V,hb=hb),open(B+'rev46/data/es_turnover.pkl','wb'))
def bounds(b,Mbar,kind,target):
    bpre=np.r_[b[pre],0.0]  # include reference 0 at hb=-1
    if kind=='RM':
        dmax=np.max(np.abs(np.diff(bpre)))
        tt=np.array([h+1 for h in hb[post]])  # t=1 for hb=0
        bias=Mbar*dmax*tt
        lo_t=b[post]-bias; hi_t=b[post]+bias
    else: # SD: linear extrapolation from last pre slope +/- M t(t+1)/2
        slope=bpre[-1]-bpre[-2]; tt=np.array([h+1 for h in hb[post]])
        ext=slope*tt; bias=Mbar*tt*(tt+1)/2
        lo_t=b[post]-ext-bias; hi_t=b[post]-ext+bias
    w=target
    return float(w@lo_t), float(w@hi_t)
hp=hb[post]
targets={'peak 2023H2':(hp==3).astype(float),'buyback era average (2023H2-2025H2)':np.isin(hp,[3,4,5,6,7]).astype(float)/5}
rng=np.random.default_rng(11); draws=rng.multivariate_normal(beta,V,size=5000)
HD=[]
for tn,w in targets.items():
    for kind,Ms in [('RM',[0,0.25,0.5,0.75,1.0,1.5,2.0]),('SD',[0,0.02,0.05,0.1,0.2])]:
        for M in Ms:
            lo,hi=bounds(beta,M,kind,w)
            sims=np.array([bounds(d,M,kind,w) for d in draws])
            HD.append(dict(target=tn,restriction=kind,M=M,set_lo=lo,set_hi=hi,ci_lo=float(np.percentile(sims[:,0],2.5)),ci_hi=float(np.percentile(sims[:,1],97.5))))
HD=pd.DataFrame(HD)
# breakdown values
def breakdown(kind,w,grid):
    for M in grid:
        sims=np.array([bounds(d,M,kind,w)[0] for d in draws[:2000]])
        if np.percentile(sims,2.5)<=0: return float(M)
    return float(grid[-1])
BRK={tn:{'RM':breakdown('RM',w,np.round(np.arange(0,3.01,0.01),2)),'SD':breakdown('SD',w,np.round(np.arange(0,0.5,0.0025),4))} for tn,w in targets.items()}
# linear pre-trend extrapolation (all pre points)
xp=np.r_[hb[pre],-1]; yp=np.r_[beta[pre],0]; sl,ic=np.polyfit(xp,yp,1)
lin={tn:float(w@(beta[post]-(ic+sl*hp))) for tn,w in targets.items()}
print(HD.round(3).to_string()); print('breakdown',BRK); print('linear-trend adjusted',lin,'slope',sl)
pickle.dump(dict(HD=HD,BRK=BRK,lin=lin,slope=float(sl),dmax=float(np.max(np.abs(np.diff(np.r_[beta[pre],0]))))),open(B+'rev46/data/honestdid.pkl','wb'))
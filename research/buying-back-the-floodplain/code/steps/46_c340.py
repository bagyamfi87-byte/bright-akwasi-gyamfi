import statsmodels.api as sm
T=S[era&(S.high==1).values].copy()
ar=np.where(T.area_type.astype(str).str.upper().str.startswith('H'),T.area*10000,T.area)
T['lla']=np.log(pd.Series(ar,index=T.index).where(lambda v:v>0)); T['la_miss']=T.lla.isna().astype(float); T['lla']=T.lla.fillna(T.lla.median())
T['lp']=np.log(T.price); T['p12']=(T.prio<=2).astype(float); T['lis']=(T.town=='Lismore').astype(float); T['offer']=(T.q<=pd.Period('2023Q2')).astype(float)
Xp=sm.add_constant(T[['lp','lla','la_miss','p12','lis','offer']]); yp=T.cb96.astype(float)
lg=sm.Logit(yp,Xp).fit(disp=0); print('n',len(T),'pseudoR2',round(lg.prsquared,3)); print(lg.params.round(3))
T['ps']=lg.predict(Xp)
elig=(T.afteroffer&~T.later&T.pricerange&T.nonstrata&~T.cb96).values
pool_idx=T.index[elig]; w=T.ps[elig].values; w=w/w.sum()
Mi=S.index[S.cb96.values&era]   # 96 matched removed always
rng=np.random.default_rng(20261218)
levels=[78,150,250,350,433,509,559]; SIM={}
for wname,ww in [('propensity',w),('uniform',None)]:
    nd=1000 if wname=='propensity' else 500
    for G in levels:
        m=G-78; bs=[]
        for _ in range(nd if m>0 else 1):
            drop=rng.choice(pool_idx,size=m,replace=False,p=ww) if m>0 else []
            bs.append(fastppml(panel(S.drop(index=Mi.union(pd.Index(drop))),UU),X3))
        bs=np.array(bs); e=np.exp(bs[:,2])-1
        SIM[(wname,G)]=dict(b=bs,mean=e.mean(),lo=np.percentile(e,2.5),hi=np.percentile(e,97.5),mcse=e.std(ddof=1)/np.sqrt(len(e)) if len(e)>1 else 0,nd=len(e),offer=np.exp(bs[:,1]).mean()-1)
        print(wname,G,len(e),'era %.1f%% [%.1f, %.1f] mcse %.2f | offer %.1f%%'%(100*e.mean(),100*np.percentile(e,2.5),100*np.percentile(e,97.5),100*SIM[(wname,G)]['mcse'],100*SIM[(wname,G)]['offer']))
pickle.dump(dict(SIM=SIM,logit=lg.params,pr2=lg.prsquared,npool=len(pool_idx)),open(B+'rev47/data/ppml_sim.pkl','wb'))
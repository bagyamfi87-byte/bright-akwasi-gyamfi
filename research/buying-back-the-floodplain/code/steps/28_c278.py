if 'S0' not in globals() or 'cb74x' not in S0:
    exec(COMMON, globals()); S0['cb96']=S0.cb96&(S0.confirmed_buyback==True)
BD3=pickle.load(open(B+'rev43/data/res_b.pkl','rb'))['BD']
BR={}; PT={}; EQV={}
M=np.log(1.10)
for h in [100,250,500]:
    s,U_,sp=build(P[P.dbound<=h],unit='seg',minp=5)
    dpan=panel(s,U_); both=U_.groupby('seg').high.nunique(); segs=set(both[both==2].index)
    dpan=dpan[dpan.seg.isin(segs)].copy(); sp=sp[sp.seg.isin(segs)].copy()
    # covariates
    pre=dpan[dpan.et<0].groupby('unit').n.sum()/dpan.groupby('unit').parcels.first()/3*1000
    dpan['prer']=dpan.unit.map(pre).fillna(0); 
    for p_ in 'FOC': dpan['r'+p_]=dpan.prer*dpan['p'+p_]/100
    BR[f'T_b{h}c'],_,_=ppml(dpan,X3+['rF','rO','rC'],cl='seg')
    sp['la']=np.log(sp.area.where(sp.area>0)); sp=sp.dropna(subset=['la'])
    for p_ in 'FOC': sp['la'+p_]=sp.la*sp['p'+p_]
    BR[f'P_b{h}c']=feols(sp,X3+['la','laF','laO','laC'],fes=('unit','th','segper'),cl='seg')
    # P4 buybacks removed
    if h==250:
        keep=~(s.cb96&s.cadid.isin(P[P.prio==4].cadid))
        BR['T_b250np4'],_,_=ppml(dpan.drop(columns='n').merge(s[keep].groupby(['unit','q']).size().rename('n').reset_index(),on=['unit','q'],how='left').fillna({'n':0}),X3,cl='seg')
        BR['P_b250np4']=feols(sp[~(sp.cb96&(sp.prio==4))],X3+['la','laF','laO','laC'],fes=('unit','th','segper'),cl='seg')
    # pre-trend event study within boundary sample
    dpan['hb']=np.floor(dpan.et/2).astype(int); sp['hb']=np.floor(sp.et/2).astype(int)
    bins=[b for b in sorted(dpan.hb.unique()) if b!=-1]; ev=[f'e{b+10}' for b in bins]
    for b in bins: dpan[f'e{b+10}']=(dpan.high*(dpan.hb==b)).astype(int); sp[f'e{b+10}']=(sp.high*(sp.hb==b)).astype(int)
    pre_i=[i for i,b in enumerate(bins) if b<-1]
    te,_,_=ppml(dpan,ev,cl='seg'); pe=feols(sp,ev,fes=('unit','th'),cl='seg')
    def wald(r):
        bb=r['b'][pre_i]; V=r['V'][np.ix_(pre_i,pre_i)]; W=float(bb@np.linalg.pinv(V)@bb); return W,float(1-stats.chi2.cdf(W,len(pre_i)))
    PT[h]={'T':wald(te),'P':wald(pe)}
    # equivalence (TOST) on buyback-era price, base boundary model and covariate model
    for lab,r in [('base',BD3[f'P_b{h}']),('cov',BR[f'P_b{h}c'])]:
        i=r['xs'].index('hC'); b,se,G=r['b'][i],r['se'][i],r['ncl']
        tcrit=stats.t.ppf(0.95,G-1); lo,hi=b-tcrit*se,b+tcrit*se
        p1=stats.t.sf((b+M)/se,G-1); p2=stats.t.cdf((b-M)/se,G-1)
        EQV[f'{h}_{lab}']=(float(b),float(lo),float(hi),float(max(p1,p2)))
    print(h,'cov T',np.round(BR[f'T_b{h}c']['b'][:3],3),np.round(BR[f'T_b{h}c']['p'][:3],3),'cov P',np.round(BR[f'P_b{h}c']['b'][:3],3),np.round(BR[f'P_b{h}c']['p'][:3],3),'pretrend',PT[h])
print('noP4',{k:(np.round(v['b'][:3],3).tolist(),np.round(v['p'][:3],3).tolist()) for k,v in BR.items() if 'np4' in k})
print('TOST',{k:tuple(round(x,3) for x in v) for k,v in EQV.items()})
pickle.dump(dict(BR=BR,PT=PT,EQV=EQV),open(B+'rev43/data/res_v4b.pkl','wb'))
if 'RA' not in globals():
    exec(COMMON, globals()); S,UU,Sp=build(P); d0=panel(S,UU)
rng=np.random.default_rng(2026)
WEBB=np.array([-np.sqrt(1.5),-1,-np.sqrt(.5),np.sqrt(.5),1,np.sqrt(1.5)])
# ---- wild cluster restricted bootstrap, price, 5 km blocks ----
def wcr_price(df,k='hC',reps=4999):
    r=feols(df,X3,cl='blk',ret=True); Z,gi=r['Z'],r['gi']; y,X=Z[:,0],Z[:,1:]; j=X3.index(k)
    Xr=np.delete(X,j,axis=1); br=np.linalg.lstsq(Xr,y,rcond=None)[0]; fit=Xr@br; er=y-fit
    G=gi.max()+1; XtX=np.linalg.inv(X.T@X)
    def tstat(yy):
        b=XtX@X.T@yy; e=yy-X@b; sc=np.zeros((G,X.shape[1])); np.add.at(sc,gi,X*e[:,None]); V=XtX@(sc.T@sc)@XtX
        return b[j]/np.sqrt(V[j,j])
    t0=tstat(y); ts=np.array([tstat(fit+er*rng.choice(WEBB,G)[gi]) for _ in range(reps)])
    return float(t0),float(np.mean(np.abs(ts)>=abs(t0))),int(G)
WB={}
WB['P_hC']=wcr_price(Sp,'hC'); WB['P_hO']=wcr_price(Sp,'hO'); WB['P_hF']=wcr_price(Sp,'hF')
# ---- wild score bootstrap, turnover PPML, 5 km blocks ----
r,m,dd=ppml(d0,X3,cl='blk')
X=m.model.exog; y=m.model.endog; mu=m.mu; names=m.model.exog_names
H=X.T@(X*mu[:,None]); Hi=np.linalg.pinv(H)
gi=pd.factorize(dd.blk)[0]; G=gi.max()+1
Sg=np.zeros((G,X.shape[1])); np.add.at(Sg,gi,X*(y-mu)[:,None])
for k in X3:
    j=names.index(k); se=m.bse[k]; t0=m.params[k]/se
    a=Hi[j]@Sg.T   # contribution of each cluster to beta_j deviation
    ts=np.array([(a@rng.choice(WEBB,G))/se for _ in range(9999)])
    WB['T_'+k]=(float(t0),float(np.mean(np.abs(ts)>=abs(t0))),int(G))
print(WB)
# ---- boundary design: bandwidths with segment x period controls ----
BD={}; BAL={}
for h in [100,250,500]:
    s,U_,sp=build(P[P.dbound<=h],unit='seg',minp=5)
    dpan=panel(s,U_)
    # keep segments with both sides present
    both=U_.groupby('seg').high.nunique(); segs=set(both[both==2].index)
    dpan=dpan[dpan.seg.isin(segs)]; sp=sp[sp.seg.isin(segs)]
    try:
        BD[f'T_b{h}'],_,_=ppml(dpan,X3,cl='seg',extra='+C(segper)')
    except Exception as e: print('turnover',h,e)
    BD[f'P_b{h}']=feols(sp,X3,fes=('unit','th','segper'),cl='seg')
    # balance: pre-flood sales characteristics, treated vs control within segment
    pre=sp[sp.et<0].copy(); pre['la']=np.log(pre.area.where(pre.area>0))
    bal={}
    for v in ['lp','la']:
        q=pre.dropna(subset=[v]); q=q.assign(lp=q[v])
        rr=feols(q.assign(hh=q.high),['hh'],fes=('seg',),cl='seg'); bal[v]=(float(rr['b'][0]),float(rr['se'][0]),float(rr['p'][0]),rr['n'])
    pt=dpan[dpan.et<0].groupby(['unit','high','seg','parcels']).n.sum().reset_index(); pt['rate']=pt.n/pt.parcels/3*1000
    rr=feols(pt.assign(lp=pt.rate,hh=pt.high),['hh'],fes=('seg',),cl='seg'); bal['rate']=(float(rr['b'][0]),float(rr['se'][0]),float(rr['p'][0]),rr['n'])
    BAL[h]=bal; BAL[h]['segs']=len(segs); BAL[h]['parcels']=int(U_[U_.seg.isin(segs)].parcels.sum())
    print(h,len(segs),{k:(np.round(v['b'],3).tolist(),np.round(v['p'],3).tolist(),v['n']) for k,v in BD.items() if k.endswith(str(h))},bal)
pickle.dump(dict(WB=WB,BD=BD,BAL=BAL),open(B+'rev43/data/res_b.pkl','wb'))
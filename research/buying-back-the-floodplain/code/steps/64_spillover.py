exec(COMMON, globals())
X3=['hF','hO','hC']
CMP=P[P.high==0].copy()
def spill(near_m, far_m, excl_p4=False, drop_matched=False):
    Q=CMP.copy()
    if excl_p4: Q=Q[Q.prio==0]
    Q['band']=np.where(Q.dbound<=near_m,'N',np.where(Q.dbound>far_m,'F','X')); Q=Q[Q.band!='X'].copy()
    Q['high']=(Q.band=='N').astype(int); Q['zc']=Q.zc+'_'+Q.band
    sales=S0[~S0.cb96] if drop_matched else S0
    s,UU,sp=build(Q,sales=sales)
    d=panel(s,UU)
    T,_,_=ppml(d,X3); Pz=feols(sp,X3)
    return dict(T=T,P=Pz,nNp=int(Q.high.sum()),nFp=int((Q.high==0).sum()),cellsN=int(UU.high.sum()),cellsF=int((UU.high==0).sum()),sales=len(sp))
R={}
for key,args in {'base':(500,1000),'b250':(250,1000),'noP4':(500,1000,True),'nomatch':(500,1000,False,True)}.items():
    r=spill(*args); R[key]=r
    print(key,'T b',np.round(r['T']['b'],3),'se',np.round(r['T']['se'],3),'p',np.round(r['T']['p'],3),'| P b',np.round(r['P']['b'],3),'se',np.round(r['P']['se'],3),'p',np.round(r['P']['p'],3),'| parcels N/F',r['nNp'],r['nFp'],'cells',r['cellsN'],r['cellsF'],'G',r['T']['G'],'sales',r['sales'],'Pn',r['P']['n'])
import pickle; pickle.dump(R,open('rev47/data/spillover.pkl','wb'))
exec(COMMON, globals())
S0['cb96']=S0.cb96&(S0.confirmed_buyback==True); S0['cb74']=S0.cb74&(S0.confirmed_buyback==True)
bad=REC[REC.address.str.contains('64 ELLIOTT ST|63-65 ALEXANDRA|23 OSTROM S,')]
badk=set(zip(bad.dealing_no.astype(str),bad.price))
S0['cb74x']=S0.cb74&np.array([k not in badk for k in zip(S0.dealing_no.astype(str),S0.price)])
S,UU,Sp=build(P); d0=panel(S,UU)
print('flags',Sp.cb96.sum(),Sp.cb74.sum(),Sp.cb74x.sum(),'P4 buys',(Sp.cb96&(Sp.prio==4)).sum())
R4={}
R4['T_excl74x'],_,_=ppml(panel(S[~S.cb74x],UU),X3); R4['P_excl74x']=feols(Sp[~Sp.cb74x],X3)
p4b=S.cb96&S.cadid.isin(P[P.prio==4].cadid)
R4['T_noP4buy'],_,_=ppml(panel(S[~p4b],UU),X3); R4['P_noP4buy']=feols(Sp[~(Sp.cb96&(Sp.prio==4))],X3)
c2=S[~S.cb96].groupby(['unit','q']).size().rename('n2')
d=d0.merge(c2.reset_index(),on=['unit','q'],how='left').fillna({'n2':0})
d=d[(d.groupby('unit').n2.transform('sum')>0)&(d.groupby('tq').n2.transform('sum')>0)&(d.groupby('unit').n.transform('sum')>0)]
def fitIF(y):
    m=smf.glm(y+'~'+'+'.join(X3)+'+C(unit)+C(tq)',d,family=sm.families.Poisson(),offset=np.log(d.parcels)).fit()
    X=m.model.exog; mu=m.mu; H=X.T@(X*mu[:,None]); Hi=np.linalg.pinv(H)
    gi=pd.factorize(d.unit)[0]; Sg=np.zeros((gi.max()+1,X.shape[1])); np.add.at(Sg,gi,X*(m.model.endog-mu)[:,None])
    idx=[m.model.exog_names.index(k) for k in X3]
    return m.params[X3].values,(Sg@Hi.T)[:,idx]
b1,IF1=fitIF('n'); b2,IF2=fitIF('n2')
G=IF1.shape[0]; D=IF1-IF2; Vd=D.T@D*G/(G-1)
ATT={k:(float(b1[i]-b2[i]),float(np.sqrt(Vd[i,i])),float(2*stats.norm.sf(abs((b1[i]-b2[i])/np.sqrt(Vd[i,i]))))) for i,k in enumerate(X3)}
ATT['share_era']=float(1-(np.exp(b2[2])-1)/(np.exp(b1[2])-1)); ATT['b1']=b1.tolist(); ATT['b2']=b2.tolist()
print('attenuation',ATT)
d0['hb']=np.floor(d0.et/2).astype(int); bins=[b for b in sorted(d0.hb.unique()) if b!=-1]
dE=d0.copy()
for b in bins: dE[f'e{b+10}']=(dE.high*(dE.hb==b)).astype(int)
ev=[f'e{b+10}' for b in bins]; TE,_,_=ppml(dE,ev)
def lin(r,w):
    w=np.array(w); est=float(w@r['b']); se=float(np.sqrt(w@r['V']@w)); return est,se,float(2*stats.norm.sf(abs(est/se)))
idx=lambda b: ev.index(f'e{b+10}')
w1=np.zeros(len(ev)); w1[idx(3)]=1; w1[idx(7)]=-1
w2=np.zeros(len(ev)); w2[idx(3)]=.5; w2[idx(4)]=.5; w2[idx(6)]=-.5; w2[idx(7)]=-.5
FADE={'2023H2 - 2025H2':lin(TE,w1),'avg(2023H2,2024H1) - avg(2025H1,2025H2)':lin(TE,w2)}
print('fade',FADE)
pickle.dump(dict(R4=R4,ATT=ATT,FADE=FADE,n=dict(cb96=int(Sp.cb96.sum()),cb74x=int(Sp.cb74x.sum()),p4=int((Sp.cb96&(Sp.prio==4)).sum()))),open(B+'rev43/data/res_v4a.pkl','wb'))
print({k:(np.round(v['b'],3).tolist(),np.round(v['p'],3).tolist()) for k,v in R4.items()})
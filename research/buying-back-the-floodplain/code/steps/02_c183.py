bins=[b for b in sorted(d0.hb.unique()) if b!=-1]
dE=d0.copy(); Spe=Sp.copy()
for b in bins:
    dE[f'e{b+10}']=(dE.high*(dE.hb==b)).astype(int); Spe[f'e{b+10}']=(Spe.high*(Spe.hb==b)).astype(int)
ev=[f'e{b+10}' for b in bins]
TE=ppml(dE,ev); PE=feols(Spe,ev)
def wald(b,V,idx): 
    bb=b[idx]; W=float(bb@np.linalg.inv(V[np.ix_(idx,idx)])@bb); return W,1-stats.chi2.cdf(W,len(idx))
pre=[i for i,b in enumerate(bins) if b<-1]
Vt=TE['m'].cov_params().loc[ev,ev].values
wt=wald(TE['b'],Vt,pre); wp=wald(PE['b'],PE['V'],pre)
ES=pd.DataFrame({'hb':bins,'turn_b':TE['b'],'turn_se':TE['se'],'price_b':PE['b'],'price_se':PE['se']})
ES=pd.concat([ES,pd.DataFrame({'hb':[-1],'turn_b':[0.],'turn_se':[0.],'price_b':[0.],'price_se':[0.]})]).sort_values('hb')
ES['label']=[f"{2022+int(np.floor(b/2))}H{1+(b%2)}" for b in ES.hb]
ES.to_csv('rev41/data/event_study_turnover_price.csv',index=False)
print(ES.round(3).to_string()); print('pretrend turnover W,p',np.round(wt,3),'price',np.round(wp,3))
# descriptives
zmap={1:'P1–2',2:'P1–2',3:'P3',4:'P4',0:'Outside'}
A=P.assign(zone=P.prio.map(zmap)).groupby(['town','zone']).size().unstack(fill_value=0)[['P1–2','P3','P4','Outside']]; A['Total']=A.sum(1)
sal=S.assign(zone=S.prio.map(zmap)).groupby('town').agg(sales=('price','size'),conf=('cb','sum'),med=('price','median'))
print(A.join(sal).to_string())
gp=pd.read_csv('rev39/data/nr_turnover_price_pooled_by_zone_period.csv'); print(gp.to_string())
diag=pd.read_csv('rev39/data/map_georeferencing_diagnostics.csv'); print(diag.to_string())
print('panel cells',d0.unit.nunique(),'high',d0[d0.high==1].unit.nunique(),'cell-quarters',len(d0),'sales',d0.n.sum(),'price obs',len(Sp))
print(d0.groupby('town').unit.nunique().to_dict(), d0[d0.high==1].groupby('town').unit.nunique().to_dict())
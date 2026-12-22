exec(COMMON, globals())
S0['cb96']=S0.cb96&(S0.confirmed_buyback==True)
S,UU,Sp=build(P); d0=panel(S,UU)
elev=pd.read_csv('rev8/data/au_lismore_parcels_overlay_with_elevation.csv')
Sp=Sp.merge(elev[['cadid','elev_m_nsw5m','in_feb','in_mar','dist_m']],on='cadid',how='left')
Sp['la']=np.log(Sp.area.where(Sp.area>0))
# selection diagnostics: sales in buyback-zone (P1-3) cells and in P4 cells, offer phase + buyback era
W=Sp[(Sp.et>=4)&Sp.prio.isin([1,2,3,4])].copy()
W['grp']=np.where(W.cb96,'matched','unmatched')
def row(g):
    return pd.Series(dict(n=len(g),lp=g.lp.mean(),la=g.la.mean(),p12=(g.prio.isin([1,2])).mean(),p3=(g.prio==3).mean(),p4=(g.prio==4).mean(),lis=(g.town=='Lismore').mean(),
        elev=g.elev_m_nsw5m.mean(),inflood=g.in_feb.fillna(False).astype(float)[g.town=='Lismore'].mean(),era=(g.et>=6).mean()))
SEL=W.groupby('grp').apply(row).T
tests={}
for v,c in [('lp','lp'),('la','la'),('elev','elev_m_nsw5m')]:
    a=W.loc[W.cb96,c].dropna(); b=W.loc[~W.cb96,c].dropna(); tests[v]=stats.ttest_ind(a,b,equal_var=False).pvalue
for v,cond in [('p12',W.prio.isin([1,2])),('p3',W.prio==3),('p4',W.prio==4),('lis',W.town=='Lismore'),('era',W.et>=6)]:
    tab=pd.crosstab(W.cb96,cond); tests[v]=stats.chi2_contingency(tab)[1] if tab.shape==(2,2) else np.nan
li=W[W.town=='Lismore']; tab=pd.crosstab(li.cb96,li.in_feb.fillna(False)); tests['inflood']=stats.chi2_contingency(tab)[1]
SEL['p']=pd.Series(tests)
print(SEL.round(3).to_string())
COV=W.groupby(['town','prio']).agg(sales=('cb96','size'),matched=('cb96','sum')); COV['share']=COV.matched/COV.sales
print(COV.to_string())
T=W[W.prio.isin([1,2,3])].dropna(subset=['la']).copy()
X=pd.get_dummies(T[['town']],drop_first=True).astype(float); X['p12']=T.prio.isin([1,2]).astype(float); X['la']=T.la; X['era']=(T.et>=6).astype(float); X=sm.add_constant(X)
lg=sm.Logit(T.cb96.astype(float),X).fit(disp=0); T['ps']=lg.predict(X); print(lg.params.round(3).to_dict(), 'pseudoR2',round(lg.prsquared,3))
pickle.dump(dict(SEL=SEL,COV=COV,lgparams=lg.params,prsq=lg.prsquared,nT=len(T),nmatchedT=int(T.cb96.sum())),open(B+'rev46/data/selection.pkl','wb'))
T[['property_id','sale_counter','dealing_no','price','ps','cb96','town','prio','et','unit','q']].to_pickle(B+'rev46/data/treated_offer_era_sales.pkl')
print('treated-zone offer+era sales',len(T),'matched',int(T.cb96.sum()),'unmatched',int((~T.cb96).sum()))
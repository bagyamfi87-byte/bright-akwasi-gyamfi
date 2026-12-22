import pandas as pd, numpy as np, statsmodels.api as sm, statsmodels.formula.api as smf, os
from scipy import stats
os.makedirs('rev41/data',exist_ok=True)
P=pd.read_csv('rev39/data/nr_parcels_final_priority_all_maps.csv'); P=P[P.prio>=0].copy()
S=pd.read_csv('rev39/data/nr_residential_sales_with_priority_all_towns.csv',low_memory=False,parse_dates=['contract_date'])
P['high']=P.prio.isin([1,2,3]).astype(int)
P['unit']=P.town+'_'+P.prio.map({1:'H12',2:'H12',3:'H3',4:'L4',0:'L0'})+'_'+(P.E//1000).astype(int).astype(str)+'_'+(P.N//1000).astype(int).astype(str)
U=P.groupby('unit').agg(parcels=('cadid','size'),town=('town','first'),high=('high','first'),prio=('prio','max')).reset_index()
UU=U[U.parcels>=10].copy()
S=S.drop(columns=[c for c in ['unit'] if c in S]).merge(P[['cadid','unit']],on='cadid',how='left')
S=S[(S.contract_date>='2019-01-01')&(S.contract_date<='2025-12-31')&S.unit.notna()].copy()
S['q']=S.contract_date.dt.to_period('Q'); S['cb']=(S.confirmed_buyback==True)
qs=pd.period_range('2019Q1','2025Q4',freq='Q'); Q0=pd.Period('2022Q1','Q')
def panel(sales,units=UU):
    c=sales.groupby(['unit','q']).size().rename('n')
    idx=pd.MultiIndex.from_product([units.unit,qs],names=['unit','q'])
    d=c.reindex(idx,fill_value=0).reset_index().merge(units,on='unit')
    d['tq']=d.town+'_'+d.q.astype(str); d['et']=[(x-Q0).n for x in d.q]
    d['pB']=((d.et>=0)&(d.et<=5)).astype(int); d['pC']=(d.et>=6).astype(int)
    d['hB']=d.high*d.pB; d['hC']=d.high*d.pC
    d['h12']=d.prio.isin([1,2]).astype(int); d['h3']=(d.prio==3).astype(int)
    for v in ['h12','h3']: d[v+'B']=d[v]*d.pB; d[v+'C']=d[v]*d.pC
    d['hb']=np.floor(d.et/2).astype(int)
    return d
def ppml(d,xs):
    d=d[d.groupby('unit').n.transform('sum')>0]; d=d[d.groupby('tq').n.transform('sum')>0]
    m=smf.glm('n~'+'+'.join(xs)+'+C(unit)+C(tq)',d,family=sm.families.Poisson(),offset=np.log(d.parcels)).fit(cov_type='cluster',cov_kwds={'groups':pd.factorize(d.unit)[0]})
    return dict(b=m.params[xs].values,se=m.bse[xs].values,p=m.pvalues[xs].values,n=int(m.nobs),G=d.unit.nunique(),Gh=d[d.high==1].unit.nunique(),m=m,xs=xs)
def demean(df,cols,fes,it=500,tol=1e-10):
    X=df[cols].astype(float).values.copy(); g=[pd.factorize(df[f])[0] for f in fes]
    for _ in range(it):
        old=X.copy()
        for gi in g:
            s=np.zeros((gi.max()+1,X.shape[1])); np.add.at(s,gi,X); X-=(s/np.bincount(gi)[:,None])[gi]
        if np.abs(X-old).max()<tol: break
    return X
def feols(df,xs,fes=('unit','th')):
    df=df.copy(); Z=demean(df,['lp']+xs,list(fes)); y,X=Z[:,0],Z[:,1:]
    keep=np.abs(X).sum(0)>1e-9; X=X[:,keep]; xk=[x for x,k in zip(xs,keep) if k]
    XtX=np.linalg.inv(X.T@X); b=XtX@X.T@y; e=y-X@b
    gi=pd.factorize(df.unit)[0]; G=gi.max()+1; n=len(df); k=len(xk)+sum(df[f].nunique() for f in fes)
    sc=np.zeros((G,len(xk))); np.add.at(sc,gi,X*e[:,None]); V=XtX@(sc.T@sc)@XtX*(G/(G-1))*((n-1)/(n-k))
    se=np.sqrt(np.diag(V)); p=2*stats.t.sf(abs(b/se),G-1)
    r2w=1-(e@e)/(y@y)
    return dict(b=b,se=se,p=p,n=n,G=G,Gh=df[df.high==1].unit.nunique(),xs=xk,V=V,r2w=r2w)
Sp=S.merge(UU[['unit','high','prio','parcels']].rename(columns={'prio':'uprio'}),on='unit')
Sp['lp']=np.log(Sp.price); Sp['half']=Sp.contract_date.dt.year.astype(str)+'H'+np.where(Sp.contract_date.dt.month<=6,'1','2')
Sp['th']=Sp.town+'_'+Sp.half; Sp['et']=[(x-Q0).n for x in Sp.q]
Sp['pB']=((Sp.et>=0)&(Sp.et<=5)).astype(int); Sp['pC']=(Sp.et>=6).astype(int); Sp['hB']=Sp.high*Sp.pB; Sp['hC']=Sp.high*Sp.pC
Sp['h12']=Sp.uprio.isin([1,2]).astype(int); Sp['h3']=(Sp.uprio==3).astype(int)
for v in ['h12','h3']: Sp[v+'B']=Sp[v]*Sp.pB; Sp[v+'C']=Sp[v]*Sp.pC
Sp['hb']=np.floor(Sp.et/2).astype(int)
d0=panel(S)
specs={'Baseline':(S,Sp),'Excl. confirmed buybacks':(S[~S.cb],Sp[~Sp.cb]),'Drop Lismore':(S[S.town!='Lismore'],Sp[Sp.town!='Lismore']),
 'Drop Casino':(S[S.town!='Casino'],Sp[Sp.town!='Casino']),'Drop Woodburn/Coraki':(S[S.town!='Woodburn_Coraki'],Sp[Sp.town!='Woodburn_Coraki']),
 'Drop 2020 (COVID)':(S[S.contract_date.dt.year!=2020],Sp[Sp.contract_date.dt.year!=2020])}
TU={};PRc={}
for k,(s,sp) in specs.items():
    dpan=panel(s)
    if k.startswith('Drop ') and 'COVID' not in k:
        t={'Drop Lismore':'Lismore','Drop Casino':'Casino','Drop Woodburn/Coraki':'Woodburn_Coraki'}[k]; dpan=dpan[dpan.town!=t]
    if 'COVID' in k: dpan=dpan[dpan.q.dt.year!=2020]
    TU[k]=ppml(dpan,['hB','hC']); PRc[k]=feols(sp,['hB','hC'])
TU['By zone']=ppml(d0,['h12B','h12C','h3B','h3C']); PRc['By zone']=feols(Sp,['h12B','h12C','h3B','h3C'])
for k in TU: print(k, np.round(TU[k]['b'],3), np.round(TU[k]['p'],4),'|',np.round(PRc[k]['b'],3),np.round(PRc[k]['p'],4))
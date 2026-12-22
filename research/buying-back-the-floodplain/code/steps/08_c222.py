import pandas as pd, numpy as np, statsmodels.api as sm, statsmodels.formula.api as smf, os, json, pickle
from scipy import stats
from scipy.spatial import cKDTree
os.makedirs('rev42/data',exist_ok=True)
P=pd.read_csv('rev39/data/nr_parcels_final_priority_all_maps.csv'); P=P[P.prio>=0].copy()
P['high']=P.prio.isin([1,2,3]).astype(int); P['zc']=P.prio.map({1:'H12',2:'H12',3:'H3',4:'L4',0:'L0'})
S0=pd.read_csv('rev39/data/nr_residential_sales_with_priority_all_towns.csv',low_memory=False,parse_dates=['contract_date'])
S0=S0.drop(columns=[c for c in ['unit'] if c in S0])
S0=S0[(S0.contract_date>='2019-01-01')&(S0.contract_date<='2025-12-31')].copy()
S0['q']=S0.contract_date.dt.to_period('Q'); S0['cb']=(S0.confirmed_buyback==True)
# distance to nearest parcel of opposite treatment status, same town
P['dbound']=np.nan
for t,d in P.groupby('town'):
    for h in [0,1]:
        a=d[d.high==h]; b=d[d.high!=h]
        if len(b)==0: continue
        dist,_=cKDTree(b[['E','N']].values).query(a[['E','N']].values); P.loc[a.index,'dbound']=dist
qs=pd.period_range('2019Q1','2025Q4',freq='Q'); Q0=pd.Period('2022Q1','Q')
def mkunits(Psub,g=1000):
    Psub=Psub.copy(); Psub['unit']=Psub.town+'_'+Psub.zc+'_'+(Psub.E//g).astype(int).astype(str)+'_'+(Psub.N//g).astype(int).astype(str)
    Psub['blk']=Psub.town+'_'+(Psub.E//5000).astype(int).astype(str)+'_'+(Psub.N//5000).astype(int).astype(str)
    U=Psub.groupby('unit').agg(parcels=('cadid','size'),town=('town','first'),high=('high','first'),prio=('prio','max'),blk=('blk','first')).reset_index()
    return Psub,U[U.parcels>=10].copy()
def periods(d):
    d['pF']=((d.et>=0)&(d.et<=3)).astype(int); d['pO']=((d.et>=4)&(d.et<=5)).astype(int); d['pC']=(d.et>=6).astype(int)
    d['h12']=d.prio.isin([1,2]).astype(int) if 'prio' in d else 0; d['h3']=(d.prio==3).astype(int)
    for p_ in ['F','O','C']:
        d['h'+p_]=d.high*d['p'+p_]; d['h12'+p_]=d.h12*d['p'+p_]; d['h3'+p_]=d.h3*d['p'+p_]
    return d
def panel(sales,UU):
    c=sales.groupby(['unit','q']).size().rename('n')
    idx=pd.MultiIndex.from_product([UU.unit,qs],names=['unit','q'])
    d=c.reindex(idx,fill_value=0).reset_index().merge(UU,on='unit')
    d['tq']=d.town+'_'+d.q.astype(str); d['et']=[(x-Q0).n for x in d.q]
    return periods(d)
def ppml(d,xs,cl='unit'):
    d=d[d.groupby('unit').n.transform('sum')>0]; d=d[d.groupby('tq').n.transform('sum')>0]
    m=smf.glm('n~'+'+'.join(xs)+'+C(unit)+C(tq)',d,family=sm.families.Poisson(),offset=np.log(d.parcels)).fit(cov_type='cluster',cov_kwds={'groups':pd.factorize(d[cl])[0]})
    V=m.cov_params().loc[xs,xs].values
    return dict(b=m.params[xs].values,se=m.bse[xs].values,p=m.pvalues[xs].values,n=int(m.nobs),G=d.unit.nunique(),Gh=d[d.high==1].unit.nunique(),xs=xs,V=V,ncl=d[cl].nunique())
def demean(df,cols,fes,it=1000,tol=1e-10):
    X=df[cols].astype(float).values.copy(); g=[pd.factorize(df[f])[0] for f in fes]
    for _ in range(it):
        old=X.copy()
        for gi in g:
            s=np.zeros((gi.max()+1,X.shape[1])); np.add.at(s,gi,X); X-=(s/np.bincount(gi)[:,None])[gi]
        if np.abs(X-old).max()<tol: break
    return X
def feols(df,xs,fes=('unit','th'),cl='unit'):
    df=df.copy()
    if 'property_id' in fes: df=df[df.groupby('property_id').lp.transform('size')>1]
    Z=demean(df,['lp']+xs,list(fes)); y,X=Z[:,0],Z[:,1:]
    XtX=np.linalg.inv(X.T@X); b=XtX@X.T@y; e=y-X@b
    gi=pd.factorize(df[cl])[0]; G=gi.max()+1; n=len(df); k=len(xs)+sum(df[f].nunique() for f in fes)
    sc=np.zeros((G,len(xs))); np.add.at(sc,gi,X*e[:,None]); V=XtX@(sc.T@sc)@XtX*(G/(G-1))*((n-1)/max(n-k,1))
    se=np.sqrt(np.diag(V)); p=2*stats.t.sf(abs(b/se),G-1)
    return dict(b=b,se=se,p=p,n=n,G=df.unit.nunique(),Gh=df[df.high==1].unit.nunique(),xs=xs,V=V,ncl=G)
def build(Psub,g=1000,sales=None):
    Pu,UU=mkunits(Psub,g)
    s=(S0 if sales is None else sales).merge(Pu[['cadid','unit']],on='cadid')
    sp=s.merge(UU[['unit','high','prio','parcels','blk']].rename(columns={'prio':'uprio'}),on='unit').copy()
    sp['lp']=np.log(sp.price); sp['half']=sp.contract_date.dt.year.astype(str)+'H'+np.where(sp.contract_date.dt.month<=6,'1','2')
    sp['th']=sp.town+'_'+sp.half; sp['et']=[(x-Q0).n for x in sp.q]; sp['prio']=sp.uprio
    return s,UU,periods(sp)
X3=['hF','hO','hC']; XZ=['h12F','h12O','h12C','h3F','h3O','h3C']
S,UU,Sp=build(P)
d0=panel(S,UU)
RES={}
RES['T_base']=ppml(d0,X3); RES['P_base']=feols(Sp,X3)
RES['T_excl']=ppml(panel(S[~S.cb],UU),X3); RES['P_excl']=feols(Sp[~Sp.cb],X3)
RES['T_zone']=ppml(d0,XZ); RES['P_zone']=feols(Sp,XZ)
print({k:np.round(v['b'],3).tolist() for k,v in RES.items()})
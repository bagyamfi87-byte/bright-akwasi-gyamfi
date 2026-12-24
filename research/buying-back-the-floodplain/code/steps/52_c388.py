import warnings, pickle; warnings.filterwarnings('ignore')
exec(COMMON, globals()); S0['cb96']=S0.cb96&(S0.confirmed_buyback==True)
S,UU,Sp=build(P); S=S.merge(UU[['unit','high']],on='unit',how='left')
OUT={}
# ---------- 1. bounds: A0 + endpoint allocations + frontier ----------
from scipy.optimize import linprog
BX=pickle.load(open(B+'rev47/data/bounds_exact.pkl','rb')); th0=BX['th0']; NT=BX['NT']; NC=BX['NC']; k=1000/12
S['era']=S.q>=pd.Period('2023Q1'); S['cd']=pd.to_datetime(S.contract_date,errors='coerce')
S['lga']=S.town.map({'Lismore':'Lismore','Casino':'RV','Woodburn_Coraki':'RV','Ballina':'Ballina'})
S=S.sort_values(['property_id','cd']); S['later']=S.groupby('property_id').cd.shift(-1).notna()
era=S.era.values; mp=S[S.cb96.values&era].price; plo,phi=mp.quantile(0.01),mp.quantile(0.99)
S['ok_E']=(S.cd>=pd.Timestamp('2023-02-16'))&~S.later&S.price.between(plo,phi)&S.strata_lot.isna()
cells=[(l,z) for l in ['Lismore','RV','Ballina'] for z in [1,0]]
alloc={'Lismore':793*119/156,'RV':793*9/156,'Ballina':793*1/156}
def bounds(mask,tot,town=False,prio=False,capT=None):
    E=S[era&mask]; M=S[era&S.cb96.values]
    lo={c:((M.lga==c[0])&(M.high==c[1])).sum() for c in cells}
    up={c:max(((E.lga==c[0])&(E.high==c[1])).sum(),lo[c]) for c in cells}
    cT=np.array([-(k/NT) if z==1 else (k/NC) for (l,z) in cells]); A=[np.ones(6)]; b=[tot]
    if town:
        for l in alloc: A.append(np.array([1. if c[0]==l else 0 for c in cells])); b.append(alloc[l])
    if prio: s=18/96; A.append(np.array([(1-s) if z==0 else -s for (l,z) in cells])); b.append(0)
    if capT: A.append(np.array([1. if z==1 else 0 for (l,z) in cells])); b.append(capT)
    out={}
    for sg,nm in [(1,'min'),(-1,'max')]:
        r=linprog(sg*cT,A_ub=np.array(A),b_ub=b,bounds=[(lo[c],up[c]) for c in cells],method='highs'); G=r.x
        out[nm]=dict(theta=th0+cT@G,GT=sum(G[i] for i,c in enumerate(cells) if c[1]==1),GC=sum(G[i] for i,c in enumerate(cells) if c[1]==0))
    # break-even range on the frontier theta=0 within constraints: min/max GT s.t. theta=0
    fr={}
    for sg,nm in [(1,'min'),(-1,'max')]:
        c=np.array([sg*(1. if z==1 else 0) for (l,z) in cells])
        r=linprog(c,A_ub=np.array(A),b_ub=b,A_eq=cT.reshape(1,-1),b_eq=[-th0],bounds=[(lo[c_],up[c_]) for c_ in cells],method='highs')
        fr[nm]=dict(GT=sum(r.x[i] for i,c_ in enumerate(cells) if c_[1]==1),GC=sum(r.x[i] for i,c_ in enumerate(cells) if c_[1]==0)) if r.status==0 else None
    out['frontier']=fr; return out
allm=np.ones(len(S),bool)
GF=int(np.floor(793*129/156*3068/3950))
sets={'A0':dict(mask=allm,tot=793),'A1':dict(mask=allm,tot=793*129/156),'B':dict(mask=allm,tot=793*129/156,town=True),
      'C':dict(mask=allm,tot=793*129/156,town=True,prio=True),'D':dict(mask=(S.cd>=pd.Timestamp('2023-02-16')).values,tot=793*129/156,town=True,prio=True),
      'E':dict(mask=S.ok_E.values,tot=793*129/156,town=True,prio=True),'F':dict(mask=S.ok_E.values,tot=793*129/156,town=True,prio=True,capT=GF)}
BN={}
for nm,kw in sets.items():
    BN[nm]=bounds(**kw); o=BN[nm]; f=o['frontier']
    print(nm,'[%.2f, %.2f]'%(o['min']['theta'],o['max']['theta']),'min at GT/GC %.0f/%.0f'%(o['min']['GT'],o['min']['GC']),'max at %.0f/%.0f'%(o['max']['GT'],o['max']['GC']),
          '| break-even GT range', None if f['min'] is None else ('%.1f (GC %.0f) - %.1f (GC %.0f)'%(f['min']['GT'],f['min']['GC'],f['max']['GT'],f['max']['GC'])))
FRT=pd.DataFrame({'GC':[18,50,100,150,200,250,300]}); FRT['GT_star']=(th0+FRT.GC*k/NC)*NT/k
print(FRT.round(2)); OUT.update(BN=BN,FRT=FRT,GF=GF,th0=th0)
# ---------- 2. exposure shares on Table 2 parcel universe ----------
E8=pd.read_csv(B+'rev8/data/au_lismore_parcels_overlay_with_elevation.csv')
L=P[P.town=='Lismore'].merge(E8[['cadid','elev_m_nsw5m','in_feb','in_mar']],on='cadid',how='left')
L['ext']=(L.in_feb.astype(str)=='True')|(L.in_mar.astype(str)=='True')
OUT['expo']=dict(n=len(L),below=(L.elev_m_nsw5m<14.4).mean(),ext=L.ext.mean(),below_box=(E8.elev_m_nsw5m<14.4).mean(),nbox=len(E8),
                 ext_box=((E8.in_feb.astype(str)=='True')|(E8.in_mar.astype(str)=='True')).mean(),below_out=(L[L.prio==0].elev_m_nsw5m<14.4).mean())
print(OUT['expo'])
# ---------- 3. PPML GLM matched-only ----------
d_all=panel(S.drop(columns=['high','era','cd','lga','later','ok_E']),UU); r_all,_,_=ppml(d_all,X3)
Sm=S[~S.cb96.values].drop(columns=['high','era','cd','lga','later','ok_E']); r_m,_,_=ppml(panel(Sm,UU),X3)
print('GLM all',r_all['b'],'matched removed',r_m['b'], 'pct', 100*(np.exp(r_m['b'][2])-1))
OUT['glm']=dict(all=r_all,m=r_m)
# ---------- 4. reconciliation pooled vs dynamic ----------
eb=pd.read_csv(B+'rev47/data/es_full_beta.csv'); eV=pd.read_csv(B+'rev47/data/es_full_sigma.csv').values
hb=eb.hb.values; bb=eb.b.values
S['hy']=(S.q.dt.year-2022)*2+(S.q.dt.quarter>2).astype(int)
wT=S[(S.high==1)&S.hy.between(3,7)].groupby('hy').size(); print('treated sales by half-year',wT.to_dict())
def lc(w): return float(w@bb), float(np.sqrt(w@eV@w))
pre=np.isin(hb,[-6,-5,-4,-3,-2])
REC=[]
w=np.isin(hb,[3,4,5,6,7])/5.; REC.append(('Equal-weight average, 2023H2–2025H2, relative to 2021H2',)+lc(w))
w2=w.copy(); w2[pre]-=1/6; REC.append(('Equal-weight average, relative to mean of 2019H1–2021H2',)+lc(w2))
ww=np.array([wT.get(h,0) for h in hb])*np.isin(hb,[3,4,5,6,7]); ww=ww/ww.sum(); REC.append(('Sales-weighted average, relative to 2021H2',)+lc(ww))
ww2=ww.copy(); ww2[pre]-=1/6; REC.append(('Sales-weighted average, relative to mean of 2019H1–2021H2',)+lc(ww2))
# offer+era pooled from event study: 2023H1-2025H2 sales weighted
REC.append(('Pooled PPML buyback-era coefficient, 2023Q3–2025Q4 (Table 3)',r_all['b'][2],r_all['se'][2]))
REC=pd.DataFrame(REC,columns=['estimand','coef','se']); REC['pct']=100*(np.exp(REC.coef)-1); print(REC.round(3)); OUT['REC']=REC
pickle.dump(OUT,open(B+'rev47/data/yellow_part1.pkl','wb'))
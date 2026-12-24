from scipy.optimize import linprog
S['lga']=S.town.map({'Lismore':'Lismore','Casino':'RV','Woodburn_Coraki':'RV','Ballina':'Ballina'})
NT=UU[UU.high==1].parcels.sum(); NC=UU[UU.high==0].parcels.sum()
pre=S.q<=pd.Period('2021Q4'); era=S.era
QTpre=(pre&(S.high==1)).sum(); QCpre=(pre&(S.high==0)).sum()
QTera=(era&(S.high==1)).sum(); QCera=(era&(S.high==0)).sum()
k=1000/12
rT=lambda G: (QTera-G)/NT*k; rC=lambda G:(QCera-G)/NC*k
th0=(QTera/NT*k-QTpre/NT*k)-(QCera/NC*k-QCpre/NC*k)
print('NT',NT,'NC',NC,'pre rates',QTpre/NT*k,QCpre/NC*k,'era',QTera/NT*k,QCera/NC*k,'theta0',th0)
# eligibility flags
S['afteroffer']=S.cd>=pd.Timestamp('2023-02-16')
S=S.sort_values(['property_id','cd'])
S['later']=S.groupby('property_id').cd.shift(-1).notna()
mp=S[S.cb96&era].price; lo,hi=mp.quantile(0.01),mp.quantile(0.99)
S['pricerange']=S.price.between(lo,hi)
S['nonstrata']=S.strata_lot.isna()|(S.strata_lot.astype(str).str.strip().isin(['','nan']))
print('matched price range',lo,hi, 'matched with later resale',(S.cb96&S.later).sum(), 'matched strata',(S.cb96&~S.nonstrata).sum(),'matched before offer',(S.cb96&era&~S.afteroffer).sum())
alloc={'Lismore':793*119/156,'RV':793*9/156,'Ballina':793*1/156}; tot=sum(alloc.values())
cells=[(l,z) for l in ['Lismore','RV','Ballina'] for z in [1,0]]
def pool(mask):
    E=S[era&mask]; M=S[era&S.cb96]
    up={c:((E.lga==c[0])&(E.high==c[1])).sum() for c in cells}
    lo_={c:((M.lga==c[0])&(M.high==c[1])).sum() for c in cells}
    return up,lo_
def bounds(setname,mask,town=False,prio=False):
    up,lo_=pool(mask); up={c:max(up[c],lo_[c]) for c in cells}
    cT=np.array([-(k/NT) if z==1 else (k/NC) for (l,z) in cells])  # d theta / dG
    A=[np.ones(6)]; b=[tot]
    if town:
        for l in alloc: A.append(np.array([1. if c[0]==l else 0 for c in cells])); b.append(alloc[l])
    if prio:  # P4 share <= 18/96 of all purchases
        s=18/96; A.append(np.array([(1-s) if z==0 else -s for (l,z) in cells])); b.append(0)
    bd=[(lo_[c],up[c]) for c in cells]
    out={}
    for sgn,nm in [(1,'min'),(-1,'max')]:
        r=linprog(sgn*cT,A_ub=np.array(A),b_ub=b,bounds=bd,method='highs')
        G=r.x; out[nm]=dict(theta=th0+cT@G,GT=sum(G[i] for i,c in enumerate(cells) if c[1]==1),GC=sum(G[i] for i,c in enumerate(cells) if c[1]==0))
    out['poolT']=sum(up[c] for c in cells if c[1]==1); out['poolC']=sum(up[c] for c in cells if c[1]==0)
    return out
base=np.ones(len(S),bool)
sets={'A':dict(mask=base),'B':dict(mask=base,town=True),'C':dict(mask=base,town=True,prio=True),
      'D':dict(mask=S.afteroffer.values,town=True,prio=True),
      'E':dict(mask=(S.afteroffer&~S.later&S.pricerange&S.nonstrata).values,town=True,prio=True)}
BND={}
for nm,kw in sets.items():
    BND[nm]=bounds(nm,**kw); o=BND[nm]
    print(nm,'pool T/C',o['poolT'],o['poolC'],'| theta in [%.2f, %.2f]'%(o['min']['theta'],o['max']['theta']),'GT at min',round(o['min']['GT']),'GC',round(o['min']['GC']),'| at max GT',round(o['max']['GT']),'GC',round(o['max']['GC']))
thM=th0-78*k/NT+18*k/NC; print('matched-only theta',thM)
pickle.dump(dict(BND=BND,th0=th0,thM=thM,NT=NT,NC=NC,rates=dict(Tpre=QTpre/NT*k,Cpre=QCpre/NC*k,Tera=QTera/NT*k,Cera=QCera/NC*k)),open(B+'rev47/data/bounds_exact.pkl','wb'))
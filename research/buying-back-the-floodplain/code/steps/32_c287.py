exec(COMMON, globals())
import shapely
from shapely.geometry import Point
from shapely.ops import unary_union, nearest_points
S0['cb96']=S0.cb96&(S0.confirmed_buyback==True)
BD3=pickle.load(open(B+'rev43/data/res_b.pkl','rb'))['BD']; V4b=pickle.load(open(B+'rev43/data/res_v4b.pkl','rb')); BR=V4b['BR']
L,U=np.log(0.90),np.log(1.10)
EQ5={}
for h in [100,250,500]:
    for lab,r in [('base',BD3[f'P_b{h}']),('cov',BR[f'P_b{h}c'])]:
        i=r['xs'].index('hC'); b,se,G=r['b'][i],r['se'][i],r['ncl']; df=G-1; tc=stats.t.ppf(0.95,df)
        p1=stats.t.sf((b-L)/se,df); p2=stats.t.cdf((b-U)/se,df)
        EQ5[f'{h}_{lab}']=dict(b=100*(np.exp(b)-1),lo=100*(np.exp(b-tc*se)-1),hi=100*(np.exp(b+tc*se)-1),p=float(max(p1,p2)))
print({k:{a:round(v,3) for a,v in d.items()} for k,d in EQ5.items()})
MX=pickle.load(open(B+'rev43/data/res_mix.pkl','rb')); print('falsification exact',[(r['dl'],r['pi'],r['lo'],r['hi']) for r in MX['falsification_outside']['rows']])
# sample reconciliation for Table 8 col 4 at 250 m
s,U_,sp=build(P[P.dbound<=250],unit='seg',minp=5); both=U_.groupby('seg').high.nunique(); segs=set(both[both==2].index)
sp=sp[sp.seg.isin(segs)]; sp_la=sp[sp.area>0]
p4=sp_la.cb96&(sp_la.prio==4)
print('250 price base n',len(sp),'with lot area',len(sp_la),'P4 buys in cov sample',int(p4.sum()),'P4 buys in base sample',int((sp.cb96&(sp.prio==4)).sum()))
s_in=s[s.unit.isin(U_[U_.seg.isin(segs)].unit)]; print('P4 buys in 250 turnover sales',int((s_in.cb96&s_in.cadid.isin(P[P.prio==4].cadid)).sum()))
RECON=dict(price_base=len(sp),price_cov=len(sp_la),p4_cov=int(p4.sum()),p4_turn=int((s_in.cb96&s_in.cadid.isin(P[P.prio==4].cadid)).sum()))
pickle.dump(dict(EQ5=EQ5,RECON=RECON,FALS=MX['falsification_outside']['rows']),open(B+'rev43/data/res_v5a.pkl','wb'))
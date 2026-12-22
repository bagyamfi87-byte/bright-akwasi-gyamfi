exec(COMMON, globals())
import shapely
S0['cb96']=S0.cb96&(S0.confirmed_buyback==True)
P['dedge']=np.nan; P['ex']=np.nan; P['ey']=np.nan
for t,d in P.groupby('town'):
    tr=d[d.high==1]
    if len(tr)<5: continue
    surf=shapely.unary_union(shapely.buffer(shapely.points(tr[['E','N']].values),40)).buffer(30).buffer(-30)
    bd=surf.boundary; pts=shapely.points(d[['E','N']].values)
    P.loc[d.index,'dedge']=shapely.distance(pts,bd)
    ln=shapely.shortest_line(pts,bd); c=shapely.get_coordinates(shapely.get_point(ln,1))
    P.loc[d.index,'ex']=c[:,0]; P.loc[d.index,'ey']=c[:,1]
    print(t,len(tr),round(surf.area/1e6,2),'km2')
P['seg']=P.town+'_E_'+(P.ex//500).astype('Int64').astype(str)+'_'+(P.ey//500).astype('Int64').astype(str)
ZE={}
for h in [100,250,500]:
    s,U_,sp=build(P[P.dedge<=h],unit='seg',minp=5)
    dpan=panel(s,U_); both=U_.groupby('seg').high.nunique(); segs=set(both[both==2].index)
    dpan=dpan[dpan.seg.isin(segs)].copy(); sp=sp[sp.seg.isin(segs)].copy()
    pre=dpan[dpan.et<0].groupby('unit').n.sum()/dpan.groupby('unit').parcels.first()/3*1000
    dpan['prer']=dpan.unit.map(pre).fillna(0)
    for p_ in 'FOC': dpan['r'+p_]=dpan.prer*dpan['p'+p_]/100
    ZE[f'T_e{h}'],_,_=ppml(dpan,X3+['rF','rO','rC'],cl='seg')
    sp['la']=np.log(sp.area.where(sp.area>0)); sp=sp.dropna(subset=['la'])
    for p_ in 'FOC': sp['la'+p_]=sp.la*sp['p'+p_]
    ZE[f'P_e{h}']=feols(sp,X3+['la','laF','laO','laC'],fes=('unit','th','segper'),cl='seg')
    ZE[f'segs{h}']=len(segs); ZE[f'parc{h}']=int(U_[U_.seg.isin(segs)].parcels.sum())
    print(h,len(segs),'T',np.round(ZE[f'T_e{h}']['b'][:3],3),np.round(ZE[f'T_e{h}']['p'][:3],3),'P',np.round(ZE[f'P_e{h}']['b'][:3],3),np.round(ZE[f'P_e{h}']['p'][:3],3),ZE[f'T_e{h}']['n'],ZE[f'P_e{h}']['n'])
pickle.dump(ZE,open(B+'rev43/data/res_v5_zoneedge.pkl','wb'))
print('corr dedge vs dbound',np.corrcoef(P.dropna(subset=['dedge','dbound']).dedge,P.dropna(subset=['dedge','dbound']).dbound)[0,1])
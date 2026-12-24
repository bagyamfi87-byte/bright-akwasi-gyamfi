import warnings; warnings.filterwarnings('ignore')
# boundary sample: parcels within 250 m of a parcel of opposite treatment status
Sb,UUb,Spb=build(P[P.dbound<=250]); RES['T_bound']=ppml(panel(Sb,UUb),X3); RES['P_bound']=feols(Spb,X3)
for g in [500,2000]:
    Sg,UUg,Spg=build(P,g); RES[f'T_g{g}']=ppml(panel(Sg,UUg),X3); RES[f'P_g{g}']=feols(Spg,X3)
RES['T_blk']=ppml(d0,X3,cl='blk'); RES['P_blk']=feols(Sp,X3,cl='blk')
RES['P_rs']=feols(Sp,X3,fes=('property_id','th'))
# Lismore elevation x period controls
R=pd.read_csv('rev37/data/au_lismore_sales_with_prefllood_value_ratio.csv',low_memory=False)
el=R[['property_id','sale_counter','elev_m_nsw5m']].dropna().drop_duplicates(['property_id','sale_counter'])
SL=Sp[Sp.town=='Lismore'].merge(el,on=['property_id','sale_counter'],how='inner')
for p_ in ['F','O','C']: SL['el'+p_]=SL.elev_m_nsw5m*SL['p'+p_]
RES['P_lisnoel']=feols(SL,X3); RES['P_lisel']=feols(SL,X3+['elF','elO','elC'])
print({k:(np.round(v['b'][:3],3).tolist(),np.round(v['p'][:3],3).tolist(),v['n'],v['G'],v['Gh'],v['ncl']) for k,v in RES.items() if any(s in k for s in ['bound','g500','g2000','blk','rs','lis'])})
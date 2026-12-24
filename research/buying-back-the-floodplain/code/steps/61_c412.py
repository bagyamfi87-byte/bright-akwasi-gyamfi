import warnings; warnings.filterwarnings('ignore')
exec(COMMON, globals()); S,UU,Sp=build(P)
vg=pd.read_csv(B+'rev7/data/au_nsw_vg_sales_northern_rivers.csv',low_memory=False,usecols=['district','property_id','contract_date'],parse_dates=['contract_date']).dropna().drop_duplicates()
vg=vg.sort_values('contract_date'); vg['next']=vg.groupby(['district','property_id']).contract_date.shift(-1)
c=Sp.merge(vg,on=['district','property_id','contract_date'],how='left')
print('sales',len(c),'properties (property_id)',c.property_id.nunique(),'(district,property_id)',c.groupby(['district','property_id']).ngroups)
c['gap']=(c.next-c.contract_date).dt.days
print('next sale found',c.next.notna().sum(),'gap<=0',(c.gap<=0).sum())
# within-sample consecutive pairs
k=c.sort_values('contract_date').groupby(['district','property_id'])
c['nxt_in']=k.contract_date.shift(-1)
print('within-sample next',c.nxt_in.notna().sum(),'same-day within sample',(c.nxt_in==c.contract_date).sum())
print('next exists in VG but not in sample',(c.next.notna()&c.nxt_in.isna()).sum(),'| in sample but VG next differs',(c.nxt_in.notna()&(c.next!=c.nxt_in)).sum())
print('duplicate (district,property,date) rows in sample',c.duplicated(['district','property_id','contract_date']).sum())
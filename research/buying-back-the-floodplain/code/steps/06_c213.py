S0=pd.read_csv('rev39/data/nr_residential_sales_with_priority_all_towns.csv',low_memory=False,parse_dates=['contract_date'])
w=S0[(S0.contract_date>='2019-01-01')&(S0.contract_date<='2025-12-31')]
print('rev39 sales',len(S0),'2019-25',len(w),'conf in window',(w.confirmed_buyback==True).sum(),'conf all',(S0.confirmed_buyback==True).sum())
print('in sample',len(S),'conf',S.cb.sum(), 'by town conf',S[S.cb].town.value_counts().to_dict())
print('cells',len(U),'>=10',len(UU),'treated',UU.high.sum())
for k in ['Baseline','Excl. confirmed buybacks','By zone']: print(k,TU[k]['n'],TU[k]['G'],TU[k]['Gh'],PRc[k]['n'],PRc[k]['G'],PRc[k]['Gh'],round(PRc[k]['r2w'],3))
for k in ['Drop Lismore','Drop Casino','Drop Woodburn/Coraki','Drop 2020 (COVID)']: print(k,TU[k]['n'],TU[k]['G'],TU[k]['Gh'],PRc[k]['n'],PRc[k]['G'],PRc[k]['Gh'])
cbp=pd.read_csv('rev36/data/au_lismore_confirmed_buyback_purchases.csv',low_memory=False); print(cbp.columns.tolist()[:60]); print(len(cbp))
# by-zone pooled table per period
gz=pd.read_csv('rev39/data/nr_turnover_price_pooled_by_zone_period.csv')
# town-level parcels/cells
print(UU.groupby('town').agg(c=('unit','size'),t=('high','sum')))
print(S.groupby('town').price.median(), S.groupby('town').size())
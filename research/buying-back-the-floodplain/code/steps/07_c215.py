import json
cbp['yr']=pd.to_datetime(cbp.contract_date).dt.year
cbp['pz']=cbp.priority.map({1:'P1',2:'P2',3:'P3',4:'P4'}).fillna('Outside')
CB=pd.crosstab(cbp.yr,cbp.pz,margins=True,margins_name='Total'); print(CB); 
print(cbp.groupby('yr').price.median(), cbp.price.median())
def st(p): return '***' if p<0.01 else '**' if p<0.05 else '*' if p<0.1 else ''
def cell(D,i): return (f"{D['b'][i]:.3f}{st(D['p'][i])}", f"({D['se'][i]:.3f})")
J={}
# Table 3
def colvals(D,keys):
    out={}
    for k in ['hB','hC','h12B','h12C','h3B','h3C']:
        out[k]=cell(D,D['xs'].index(k)) if k in D['xs'] else ('','')
    return out
t3cols=[('Turnover','(1)',TU['Baseline']),('Turnover','(2)',TU['Excl. confirmed buybacks']),('Turnover','(3)',TU['By zone']),
        ('Log price','(4)',PRc['Baseline']),('Log price','(5)',PRc['Excl. confirmed buybacks']),('Log price','(6)',PRc['By zone'])]
J['t3']=[]
for grp_,num,D in t3cols:
    cv=colvals(D,None)
    era=[D['b'][D['xs'].index(k)] for k in ['hC'] if k in D['xs']]
    J['t3'].append(dict(head=grp_,num=num,cells=cv,pct=(f"{100*(np.exp(era[0])-1):.1f}" if era else ''),n=f"{D['n']:,}",G=f"{D['G']} ({D['Gh']})"))
J['t3_pre']={'turn':f"{wt[1]:.3f}",'price':f"{wp[1]:.3f}",'turnW':f"{wt[0]:.2f}",'priceW':f"{wp[0]:.2f}"}
J['t4']={}
for nm,D in [('turn',TU),('price',PRc)]:
    J['t4'][nm]=[]
    for k in ['Drop Lismore','Drop Casino','Drop Woodburn/Coraki','Drop 2020 (COVID)']:
        d_=D[k]; J['t4'][nm].append(dict(spec=k,post=cell(d_,0),era=cell(d_,1),pct=f"{100*(np.exp(d_['b'][1])-1):.1f}",n=f"{d_['n']:,}",G=f"{d_['G']} ({d_['Gh']})"))
J['A']=A.reset_index().to_dict('records'); J['sal']=sal.reset_index().to_dict('records')
J['cells']=UU.groupby('town').agg(c=('unit','size'),t=('high','sum')).reset_index().to_dict('records')
J['gz']=gz.to_dict('records')
J['cb']=CB.reset_index().astype(str).to_dict('records'); J['cbcols']=['yr']+list(CB.columns)
J['cbmed']={str(k):float(v) for k,v in cbp.groupby('yr').price.median().items()}; J['cbmed']['Total']=float(cbp.price.median())
json.dump(J,open('rev41/data/tables.json','w'),default=str,indent=1)
print(json.dumps(J['t3'][0],indent=0)[:400])
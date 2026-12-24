R=pd.read_csv(B+'rev37/data/au_lismore_sales_with_prefllood_value_ratio.csv',low_memory=False,parse_dates=['contract_date'])
R['mb']=(R.confirmed_buyback==True)&(~R.dealing_no.astype(str).isin(WRONG))
print('Lismore matched before/after correction',(R.confirmed_buyback==True).sum(),R.mb.sum())
R['lr']=np.log(R.ratio); inmap=R.in_map==True
grid=np.linspace(-2.5,1.5,400)
def ecdf(x,g): return np.searchsorted(np.sort(x),g,side='right')/len(x)
def est(mx,b,p,dl):
    pp=p+np.log1p(dl); pm=(mx.mean()-pp.mean())/(b.mean()-pp.mean())
    Fm,Fb,Fp=ecdf(mx,grid),ecdf(b,grid),ecdf(pp,grid); pis=np.linspace(0,1,201)
    return pm, pis[int(np.argmin([((Fm-a*Fb-(1-a)*Fp)**2).sum() for a in pis]))]
rng=np.random.default_rng(7)
def run(zone,ref,reps=500,dls=(0,.05,.10,.15,.20,.25)):
    fz=inmap&R.priority.isin(zone)
    mix=R[fz&(R.per=='C')&~R.mb].lr.dropna().values; gb=R[fz&(R.per=='C')&R.mb].lr.dropna().values
    if ref=='post': gp=R[fz&(R.per=='B')&~R.mb].lr.dropna().values
    else: gp=R[fz&(R.contract_date>='2022-03-01')&(R.contract_date<'2023-02-16')&~R.mb].lr.dropna().values
    rows=[]
    for dl in dls:
        pm,pc=est(mix,gb,gp,dl)
        bs=np.array([est(rng.choice(mix,len(mix)),rng.choice(gb,len(gb)),rng.choice(gp,len(gp)),dl) for _ in range(reps)])
        rows.append(dict(dl=dl,pi=pc,lo=float(np.percentile(bs[:,1],2.5)),hi=float(np.percentile(bs[:,1],97.5)),pm=pm,pmlo=float(np.percentile(bs[:,0],2.5)),pmhi=float(np.percentile(bs[:,0],97.5))))
    return dict(rows=rows,n=(len(mix),len(gb),len(gp)),brk=float(np.exp(mix.mean()-gp.mean())-1))
MX={'P1-4, post-flood ref':run([1,2,3,4],'post'),'P1-3, post-flood ref':run([1,2,3],'post'),
    'P1-4, pre-offer ref':run([1,2,3,4],'preoffer'),'P1-3, pre-offer ref':run([1,2,3],'preoffer')}
# falsification: outside zones (no buybacks expected); buyback distribution from flood zones
out=~(inmap&R.priority.isin([1,2,3,4]))
mixo=R[out&(R.per=='C')&~R.mb].lr.dropna().values; gpo=R[out&(R.per=='B')&~R.mb].lr.dropna().values
gb4=R[inmap&R.priority.isin([1,2,3,4])&(R.per=='C')&R.mb].lr.dropna().values
fo=[]
for dl in [0,.05,.10]:
    pc=est(mixo,gb4,gpo,dl)[1]; bs=[est(rng.choice(mixo,len(mixo)),rng.choice(gb4,len(gb4)),rng.choice(gpo,len(gpo)),dl)[1] for _ in range(500)]
    fo.append(dict(dl=dl,pi=pc,lo=float(np.percentile(bs,2.5)),hi=float(np.percentile(bs,97.5))))
MX['falsification_outside']=dict(rows=fo,n=(len(mixo),len(gb4),len(gpo)))
for k,v in MX.items(): print(k,v['n'],[(r['dl'],round(r['pi'],2),round(r['lo'],2),round(r['hi'],2)) for r in v['rows']],v.get('brk'))
pickle.dump(MX,open(B+'rev43/data/res_mix.pkl','wb'))
R.to_pickle(B+'rev43/data/R_lismore.pkl')
d4=d0[d0.prio!=0]; RES['T_p4']=ppml(d4,X3); RES['P_p4']=feols(Sp[Sp.prio!=0],X3)
def eqtest(r,a,b):
    i,j=r['xs'].index(a),r['xs'].index(b); dlt=r['b'][i]-r['b'][j]; v=r['V'][i,i]+r['V'][j,j]-2*r['V'][i,j]; return dlt, 2*stats.norm.sf(abs(dlt/np.sqrt(v)))
EQ={f'{m}_{p_}':eqtest(RES[f'{m}_zone'],f'h12{p_}',f'h3{p_}') for m in 'TP' for p_ in 'FOC'}
print('P4-only comp',{k:(np.round(RES[k]['b'],3).tolist(),np.round(RES[k]['p'],3).tolist()) for k in ['T_p4','P_p4']})
print('equality',{k:(round(a,3),round(b,3)) for k,(a,b) in EQ.items()})
# ---- mixture bounds (Lismore) ----
R['fz']=R.priority.isin([1,2,3,4])&(R.in_map==True); R['lr']=np.log(R.ratio)
mix=R[R.fz&(R.per=='C')&(R.confirmed_buyback!=True)].lr.dropna().values
gb=R[R.fz&(R.per=='C')&(R.confirmed_buyback==True)].lr.dropna().values
gp=R[R.fz&(R.per=='B')&(R.confirmed_buyback!=True)].lr.dropna().values
grid=np.linspace(-2.5,1.5,400)
def ecdf(x,g): return np.searchsorted(np.sort(x),g,side='right')/len(x)
def est(mx,b,p,dl):
    pp=p+np.log1p(dl)
    pm=(mx.mean()-pp.mean())/(b.mean()-pp.mean())
    Fm,Fb,Fp=ecdf(mx,grid),ecdf(b,grid),ecdf(pp,grid)
    pis=np.linspace(0,1,201); loss=[((Fm-pi_*Fb-(1-pi_)*Fp)**2).sum() for pi_ in pis]
    return pm, pis[int(np.argmin(loss))]
rng=np.random.default_rng(42); rows=[]
for dl in [0,0.05,0.10,0.15,0.20,0.25,0.30]:
    pm,pc=est(mix,gb,gp,dl); bs=[]
    for _ in range(1000):
        bs.append(est(rng.choice(mix,len(mix)),rng.choice(gb,len(gb)),rng.choice(gp,len(gp)),dl))
    bs=np.array(bs)
    rows.append([dl,pm,*np.percentile(bs[:,0],[2.5,97.5]),pc,*np.percentile(bs[:,1],[2.5,97.5])])
MIX=pd.DataFrame(rows,columns=['private_recovery','pi_mean','pi_mean_lo','pi_mean_hi','pi_cdf','pi_cdf_lo','pi_cdf_hi'])
brk=np.exp(mix.mean()-gp.mean())-1
print(MIX.round(3).to_string()); print('break-even private recovery',round(brk,3),'n',len(mix),len(gb),len(gp), 'mean lr',mix.mean().round(3),gb.mean().round(3),gp.mean().round(3))
# validation: confirmed buybacks treated as 'unknown' — CDF method should return ~1 when mix=gb
print('validation (mix=confirmed buybacks):',est(gb,gb,gp,0))
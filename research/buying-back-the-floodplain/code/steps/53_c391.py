import warnings, pickle; warnings.filterwarnings('ignore')
exec(COMMON, globals()); S0['cb96']=S0.cb96&(S0.confirmed_buyback==True); S,UU,Sp=build(P)
from scipy import stats
vg=pd.read_csv(B+'rev7/data/au_nsw_vg_sales_northern_rivers.csv',low_memory=False,usecols=['district','property_id','contract_date'],parse_dates=['contract_date']).dropna().drop_duplicates()
vg=vg.sort_values('contract_date'); vg['next']=vg.groupby(['district','property_id']).contract_date.shift(-1)
Sr=Sp.merge(vg,on=['district','property_id','contract_date'],how='left'); Sr['gap']=(Sr.next-Sr.contract_date).dt.days
# common cohort: sales contracted up to Dec 2023 for all windows
CC={}; RT={}
d=Sr[Sr.contract_date<='2023-12-31'].copy()
d['perl']=np.select([d.et<0,d.pF==1,d.pO==1,d.pC==1],['pre','post-flood','offer','era'],'x')
for mo in (12,18,24):
    d['lp']=(d.gap<=mo*30.44).astype(float)*100
    CC[mo]=feols(d,X3); CC[f'{mo}x']=feols(d[~d.cb96],X3); RT[mo]=d.groupby(['high','perl']).lp.mean().unstack(0)
    print(mo,np.round(CC[mo]['b'],2),np.round(CC[mo]['se'],2),np.round(CC[mo]['p'],3),CC[mo]['n'])
print(RT[24].round(2))
# Cox with property-clustered robust SE, combined HR, Schoenfeld tests
from statsmodels.duration.hazard_regression import PHReg
END=pd.Timestamp('2025-12-31'); c=Sr.copy()
c['T']=np.where(c.next.notna(),c.gap,(END-c.contract_date).dt.days).astype(float); c['ev']=c.next.notna().astype(int); c=c[c['T']>0]
for p_ in ['F','O','C']: c['h'+p_]=c.high*c['p'+p_]
cols=['high','pF','pO','pC','hF','hO','hC']; X=c[cols].astype(float)
m=PHReg(c['T'],X,status=c.ev,strata=c.town)
res=m.fit(groups=c.property_id.astype(str).values)
V=res.cov_params(); bb=res.params; se=res.bse
cox=pd.DataFrame({'HR':np.exp(bb),'lo':np.exp(bb-1.96*se),'hi':np.exp(bb+1.96*se),'p':res.pvalues},index=cols)
def comb(a,b_):
    i,j=cols.index(a),cols.index(b_); est=bb[i]+bb[j]; s=np.sqrt(V[i,i]+V[j,j]+2*V[i,j]); return np.exp(est),np.exp(est-1.96*s),np.exp(est+1.96*s),2*(1-stats.norm.cdf(abs(est/s)))
COMB={k_:comb('high',k_) for k_ in ['hF','hO','hC']}
print(cox.round(3)); print({k_:np.round(v,3) for k_,v in COMB.items()})
# Schoenfeld: correlation of scaled residuals with rank of event time (Grambsch-Therneau type, per covariate)
sr=res.schoenfeld_residuals; ok=c.ev.values==1; tt=c['T'].values[ok]; r=sr[ok]
SCH={}
for i,cn in enumerate(cols):
    v=r[:,i]; msk=~np.isnan(v); rho,pv=stats.pearsonr(stats.rankdata(tt[msk]),v[msk]); SCH[cn]=(rho,pv)
gl=stats.chi2.sf(sum(stats.norm.ppf(1-SCH[k_][1]/2)**2 for k_ in cols),len(cols))
print({k_:(round(a,3),round(b_,3)) for k_,(a,b_) in SCH.items()},'global approx p',round(gl,3))
print('properties',c.property_id.nunique(),'sales',len(c),'events',c.ev.sum())
pickle.dump(dict(CC=CC,RT=RT,cox=cox,COMB=COMB,SCH=SCH,glob=gl,n=len(c),ev=int(c.ev.sum()),nprop=c.property_id.nunique(),ncc=len(d)),open(B+'rev47/data/yellow_resale.pkl','wb'))
import warnings, pickle; warnings.filterwarnings('ignore')
exec(COMMON, globals()); S0['cb96']=S0.cb96&(S0.confirmed_buyback==True); S,UU,Sp=build(P)
from scipy import stats
from statsmodels.duration.hazard_regression import PHReg
vg=pd.read_csv(B+'rev7/data/au_nsw_vg_sales_northern_rivers.csv',low_memory=False,usecols=['district','property_id','contract_date'],parse_dates=['contract_date']).dropna().drop_duplicates()
vg=vg.sort_values('contract_date'); vg['next']=vg.groupby(['district','property_id']).contract_date.shift(-1)
c=Sp.merge(vg,on=['district','property_id','contract_date'],how='left'); c['gap']=(c.next-c.contract_date).dt.days
END=pd.Timestamp('2025-12-31'); c['T']=np.where(c.next.notna(),c.gap,(END-c.contract_date).dt.days).astype(float); c['ev']=c.next.notna().astype(int); c=c[c['T']>0].reset_index(drop=True)
for p_ in ['F','O','C']: c['h'+p_]=c.high*c['p'+p_]
def robust_fit(cols,strata):
    X=c[cols].astype(float); res=PHReg(c['T'],X,status=c.ev,strata=strata).fit()
    sc=res.score_residuals; g=pd.DataFrame(sc).groupby(c.property_id.values).sum().values
    Vn=res.cov_params(); Vr=Vn@(g.T@g)@Vn; return res,np.asarray(res.params),Vr
cols=['high','pF','pO','pC','hF','hO','hC']
res,b,V=robust_fit(cols,c.town.values); se=np.sqrt(np.diag(V))
cox=pd.DataFrame({'HR':np.exp(b),'lo':np.exp(b-1.96*se),'hi':np.exp(b+1.96*se),'p':2*stats.norm.sf(abs(b/se))},index=cols)
def comb(j):
    i=0; e=b[i]+b[j]; s=np.sqrt(V[i,i]+V[j,j]+2*V[i,j]); return np.exp(e),np.exp(e-1.96*s),np.exp(e+1.96*s),2*stats.norm.sf(abs(e/s))
COMB={cols[j]:comb(j) for j in [4,5,6]}
print(cox.round(3)); print({k_:np.round(v,3) for k_,v in COMB.items()})
# stratified by town x zone (no PH assumption for the zone main effect)
cols2=['pF','pO','pC','hF','hO','hC']
res2,b2,V2=robust_fit(cols2,(c.town+'_'+c.high.astype(str)).values); se2=np.sqrt(np.diag(V2))
cox2=pd.DataFrame({'HR':np.exp(b2),'lo':np.exp(b2-1.96*se2),'hi':np.exp(b2+1.96*se2),'p':2*stats.norm.sf(abs(b2/se2))},index=cols2); print(cox2.round(3))
sr=res.schoenfeld_residuals; ok=c.ev.values==1; tt=c['T'].values[ok]
SCH={cn:stats.pearsonr(stats.rankdata(tt[~np.isnan(sr[ok][:,i])]),sr[ok][:,i][~np.isnan(sr[ok][:,i])]) for i,cn in enumerate(cols)}
sr2=res2.schoenfeld_residuals
SCH2={cn:stats.pearsonr(stats.rankdata(tt[~np.isnan(sr2[ok][:,i])]),sr2[ok][:,i][~np.isnan(sr2[ok][:,i])]) for i,cn in enumerate(cols2)}
print({k_:(round(v[0],3),round(v[1],3)) for k_,v in SCH.items()}); print({k_:(round(v[0],3),round(v[1],3)) for k_,v in SCH2.items()})
R=pickle.load(open(B+'rev47/data/yellow_resale.pkl','rb'))
R.update(cox=cox,COMB=COMB,cox2=cox2,SCH={k_:(float(v[0]),float(v[1])) for k_,v in SCH.items()},SCH2={k_:(float(v[0]),float(v[1])) for k_,v in SCH2.items()},nprop=c.property_id.nunique())
pickle.dump(R,open(B+'rev47/data/yellow_resale.pkl','wb'))
import warnings; warnings.filterwarnings('ignore')
exec(COMMON, globals()); S0['cb96']=S0.cb96&(S0.confirmed_buyback==True); S,UU,Sp=build(P)
vg=pd.read_csv(B+'rev7/data/au_nsw_vg_sales_northern_rivers.csv',low_memory=False,usecols=['district','property_id','contract_date'],parse_dates=['contract_date']).dropna().drop_duplicates()
vg=vg.sort_values('contract_date'); vg['next']=vg.groupby(['district','property_id']).contract_date.shift(-1)
Sr=Sp.merge(vg,on=['district','property_id','contract_date'],how='left')
END=pd.Timestamp('2025-12-31')
Sr['gap']=(Sr.next-Sr.contract_date).dt.days
RS={}; RATES={}
for mo,last in [(12,'2024-12-31'),(18,'2024-06-30'),(24,'2023-12-31')]:
    d=Sr[Sr.contract_date<=last].copy(); d['lp']=((d.gap<=mo*30.44)).astype(float)*100
    RS[mo]=feols(d,X3); RS[f'{mo}_excl']=feols(d[~d.cb96],X3)
    d['perl']=np.select([d.et<0,d.pF==1,d.pO==1,d.pC==1],['pre','post-flood','offer','era'],'x')
    RATES[mo]=d.groupby(['high','perl']).lp.agg(['mean','size']).round(2)
    print(mo,'m: b',np.round(RS[mo]['b'],2),'se',np.round(RS[mo]['se'],2),'p',np.round(RS[mo]['p'],3),'n',RS[mo]['n'],'| excl matched b',np.round(RS[f'{mo}_excl']['b'],2))
    print(RATES[mo].unstack(0))
# survival: Cox PH, time to resale (days), censored at END; strata town; covariates high x sale-period
from statsmodels.duration.hazard_regression import PHReg
d=Sr.copy(); d['T']=np.where(d.next.notna(),d.gap,(END-d.contract_date).dt.days).astype(float); d['ev']=d.next.notna().astype(int)
d=d[d['T']>0]
for c in ['pF','pO','pC']: d['h'+c[1]]=d.high*d[c]
X=d[['high','pF','pO','pC','hF','hO','hC']].astype(float)
ph=PHReg(d['T'],X,status=d.ev,strata=d.town).fit()
cox=pd.DataFrame({'HR':np.exp(ph.params),'lo':np.exp(ph.params-1.96*ph.bse),'hi':np.exp(ph.params+1.96*ph.bse),'p':ph.pvalues},index=X.columns).round(3)
print(cox); print('n',len(d),'events',d.ev.sum())
pickle.dump(dict(RS=RS,RATES=RATES,cox=cox,ncox=len(d),ev=int(d.ev.sum())),open(B+'rev47/data/resale_ext.pkl','wb'))
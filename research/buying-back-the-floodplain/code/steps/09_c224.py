import re
vg=pd.read_csv('rev7/data/au_nsw_vg_sales_northern_rivers.csv',low_memory=False,parse_dates=['contract_date'])
TY={'STREET','ST','S','AVENUE','AVE','AV','ROAD','RD','PDE','PL','LANE','DR','WAY','CRES','CR','CL','CT','TCE'}
def snorm(x):
    w=str(x).upper().split()
    if w and w[-1] in TY: w=w[:-1]
    return ' '.join(w).replace('ELLIOTTT','ELLIOTT')
vg['key']=vg.house_no.astype(str).str.upper().str.extract(r'^(\d+[A-Z]?)')[0]+'|'+vg.street.map(snorm)
rh=pd.read_csv('rev36/data/rhp_homes_reuse_buyback_addresses_parsed.csv',dtype=str); rh['key']=rh.num+'|'+rh.street
lisb=pd.read_csv('rev36/data/au_lismore_confirmed_buyback_purchases.csv',low_memory=False,parse_dates=['contract_date'])
oth=S0[S0.cb&(S0.town!='Lismore')].copy()
keep=['property_id','sale_counter','dealing_no','house_no','street','locality','postcode','contract_date','settlement_date','price','legal_description','cadid','primary_purpose','area','zoning']
A1=lisb[[c for c in keep if c in lisb]].assign(town='Lismore',priority_map=lisb.priority)
A2=oth[[c for c in keep if c in oth]].assign(priority_map=oth.prio)
A2['town']=oth.town.values
REC=pd.concat([A1,A2],ignore_index=True)
REC['key']=REC.house_no.astype(str).str.upper().str.extract(r'^(\d+[A-Z]?)')[0]+'|'+REC.street.map(snorm)
REC=REC.merge(rh[['key','address','lga']].drop_duplicates('key'),on='key',how='left')
cnt23=vg[vg.contract_date>='2023-01-01'].groupby('key').size(); cntall=vg[vg.contract_date>='2019-01-01'].groupby('key').size()
REC['n_sales_at_address_since_2023']=REC.key.map(cnt23).fillna(0).astype(int)
REC['n_sales_at_address_2019_2025']=REC.key.map(cntall).fillna(0).astype(int)
REC['contract_date']=pd.to_datetime(REC.contract_date)
REC['before_first_offer']=REC.contract_date<'2023-02-16'
REC['settle_lag_days']=(pd.to_datetime(REC.settlement_date.astype('Int64').astype(str),format='%Y%m%d',errors='coerce')-REC.contract_date).dt.days
def conf(r):
    if r.before_first_offer: return 'C: low (contract before first offer, 16 Feb 2023)'
    if r.n_sales_at_address_since_2023>1: return 'B: medium (several sales at address since 2023; latest taken)'
    return 'A: high (single sale at address since 2023, after first offer)'
REC['match_confidence']=REC.apply(conf,axis=1)
REC['in_estimation_sample']=REC.dealing_no.isin(S0[S0.cb].dealing_no)
REC['evidence_of_acquisition']='Address listed on NSW Reconstruction Authority Homes Reuse expression-of-interest register (homes bought under the Resilient Homes Program buyback stream)'
REC['source']='NSW Reconstruction Authority Homes Reuse EOI web page, list read 17 Dec 2026; programme context: https://www.nsw.gov.au/ministerial-releases/finding-a-new-home-for-northern-rivers-buyback-properties'
REC['matching_method']='House number + street name (street type removed) matched to the Homes Reuse list; sale must be residential, price >= $50,000 and contracted on/after 1 Jan 2023; where several qualify, the latest is taken; lot/plan from the sale matched to the cadastre'
REC['buyer_identity_note']='Buyer is not recorded in public NSW Valuer General data; government purchase is inferred, not observed'
print(len(REC), REC.match_confidence.value_counts().to_dict(), REC.in_estimation_sample.sum(), REC.town.value_counts().to_dict())
sim=[]
for true in [0.2,0.4,0.6,0.8]:
    ests=[]
    for _ in range(200):
        k=int(round(true*730)); fake=np.r_[rng.choice(gb,k),rng.choice(gp,730-k)]
        ests.append(est(fake,gb,gp,0)[1])
    sim.append([true,np.mean(ests),*np.percentile(ests,[2.5,97.5])])
SIM=pd.DataFrame(sim,columns=['true_share','mean_est','lo','hi']); print(SIM.round(3))
pickle.dump(dict(RES=RES,EQ=EQ,MIX=MIX,SIM=SIM,brk=brk),open('rev42/data/results.pkl','wb'))
# reconciliation: fix in-sample flag via estimation sample rows
insamp=set(zip(Sp[Sp.cb].property_id,Sp[Sp.cb].sale_counter))
REC['in_estimation_sample']=[(a,b) in insamp for a,b in zip(REC.property_id,REC.sale_counter)]
print(REC.in_estimation_sample.sum(), REC.groupby('match_confidence').in_estimation_sample.sum().to_dict())
cols=['town','address','lga','house_no','street','locality','postcode','cadid','property_id','sale_counter','dealing_no','legal_description','contract_date','settlement_date','settle_lag_days','price','priority_map','n_sales_at_address_since_2023','n_sales_at_address_2019_2025','before_first_offer','match_confidence','in_estimation_sample','evidence_of_acquisition','source','matching_method','buyer_identity_note']
REC[cols].sort_values(['town','contract_date']).to_csv('rev42/data/buyback_reconciliation.csv',index=False)
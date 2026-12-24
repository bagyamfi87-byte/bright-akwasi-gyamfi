ins=set(zip(Sp[Sp.cb].dealing_no.astype(str),Sp[Sp.cb].price,Sp[Sp.cb].town))
REC['in_estimation_sample']=[(str(a),b,t) in ins for a,b,t in zip(REC.dealing_no,REC.price,REC.town)]
print(REC.in_estimation_sample.sum(), REC.groupby('town').in_estimation_sample.sum().to_dict(), REC.groupby('match_confidence').in_estimation_sample.sum().to_dict())
REC[cols].sort_values(['town','contract_date']).to_csv('rev42/data/buyback_reconciliation.csv',index=False)
RC=REC.groupby(['town','match_confidence']).size().unstack(fill_value=0); print(RC)
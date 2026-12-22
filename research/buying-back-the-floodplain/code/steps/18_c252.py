exec(COMMON, globals())
print('unique',len(REC),'in sample',REC.in_estimation_sample.sum(),'wrong town (all)',REC.wrong_town.sum(),'in-sample wrong',(REC.wrong_town&REC.in_estimation_sample).sum())
print('valid in-sample',S0.cb96.sum(),'strict in-sample',S0.cb74.sum())
ins=REC[REC.in_estimation_sample]
print('grade (unique)',REC.grade.value_counts().to_dict(),'grade in-sample',ins.grade.value_counts().to_dict())
print('valid in-sample by priority',ins[ins.valid_match].priority_map.value_counts(dropna=False).to_dict())
print('strict in-sample by priority',ins[ins.strict_match].priority_map.value_counts(dropna=False).to_dict())
print('valid by town (all unique)',REC[REC.valid_match].town.value_counts().to_dict())
S,UU,Sp=build(P); d0=panel(S,UU)
RA={}
RA['T_base'],mT,dT=ppml(d0,X3); RA['P_base']=feols(Sp,X3)
for nm,col in [('96','cb96'),('74','cb74')]:
    RA['T_excl'+nm],_,_=ppml(panel(S[~S[col]],UU),X3); RA['P_excl'+nm]=feols(Sp[~Sp[col]],X3)
# period equality tests on baseline
def ptest(r,a,b):
    i,j=r['xs'].index(a),r['xs'].index(b); dl=r['b'][i]-r['b'][j]; v=r['V'][i,i]+r['V'][j,j]-2*r['V'][i,j]; return float(dl),float(2*stats.norm.sf(abs(dl/np.sqrt(v))))
PEQ={f'{m}_{a}{b}':ptest(RA[f'{m}_base'],'h'+a,'h'+b) for m in 'TP' for a,b in [('O','F'),('C','O'),('C','F')]}
print({k:(round(v[0],3),round(v[1],4)) for k,v in PEQ.items()})
# pre-trend/era tests also for P4-only kept from v2
pickle.dump(dict(RA=RA,PEQ=PEQ),open(B+'rev43/data/res_a.pkl','wb'))
REC.drop(columns=[]).to_csv(B+'rev43/data/buyback_reconciliation_v3.csv',index=False)
print({k:(np.round(v['b'],3).tolist(),np.round(v['p'],3).tolist()) for k,v in RA.items()})
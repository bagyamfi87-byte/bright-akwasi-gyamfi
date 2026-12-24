S0['cb96']=S0.cb96&(S0.confirmed_buyback==True); S0['cb74']=S0.cb74&(S0.confirmed_buyback==True)
S,UU,Sp=build(P); d0=panel(S,UU)
print('valid in-sample',Sp.cb96.sum(),'strict',Sp.cb74.sum(),'orig',(Sp.confirmed_buyback==True).sum())
print('strict by priority',Sp[Sp.cb74].prio.value_counts().to_dict(),'valid by prio',Sp[Sp.cb96].prio.value_counts().to_dict())
for nm,col in [('96','cb96'),('74','cb74')]:
    RA['T_excl'+nm],_,_=ppml(panel(S[~S[col]],UU),X3); RA['P_excl'+nm]=feols(Sp[~Sp[col]],X3)
pickle.dump(dict(RA=RA,PEQ=PEQ,n96=int(Sp.cb96.sum()),n74=int(Sp.cb74.sum())),open(B+'rev43/data/res_a.pkl','wb'))
print({k:(np.round(v['b'],3).tolist(),np.round(v['p'],3).tolist()) for k,v in RA.items() if 'excl' in k})
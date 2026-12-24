import warnings, pickle; warnings.filterwarnings('ignore')
exec(COMMON, globals()); S0['cb96']=S0.cb96&(S0.confirmed_buyback==True)
diag=pd.read_csv(B+'rev39/data/map_georeferencing_diagnostics.csv'); print(diag.to_string())
out={}
for nm,Psub in [('Baseline',P),('Drop parcels within 40 m of opposite status',P[P.dbound>=40]),('Drop parcels within 80 m of opposite status',P[P.dbound>=80])]:
    S,UU,Sp=build(Psub); r,_,_=ppml(panel(S,UU),X3); rp=feols(Sp,X3)
    out[nm]=dict(T=r,P=rp,np=len(Psub)); print(nm,len(Psub),np.round(r['b'],3),np.round(r['se'],3),r['n'],'|',np.round(rp['b'],3),np.round(rp['se'],3),rp['n'])
print('parcels by dbound<40',(P.dbound<40).sum(),'of',len(P))
pickle.dump(dict(out=out,diag=diag),open(B+'rev47/data/appG.pkl','wb'))

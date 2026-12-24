exec(COMMON, globals())
import time
S0['cb96']=S0.cb96&(S0.confirmed_buyback==True)
S,UU,Sp=build(P); d0=panel(S,UU)
os.makedirs(B+'rev47/data',exist_ok=True); os.makedirs(B+'rev47/figs',exist_ok=True)
# event studies for HonestDiD: full and pandemic-excluded
d0['hb']=np.floor(d0.et/2).astype(int)
def es(d):
    bins=[b for b in sorted(d.hb.unique()) if b!=-1]
    dE=d.copy()
    for b in bins: dE[f'e{b+10}']=(dE.high*(dE.hb==b)).astype(int)
    ev=[f'e{b+10}' for b in bins]; r,_,_=ppml(dE,ev); return np.array(bins),r['b'],r['V']
for nm,d in [('full',d0),('nocovid',d0[d0.q.dt.year!=2020])]:
    hb,b,V=es(d)
    pd.DataFrame({'hb':hb,'b':b}).to_csv(B+f'rev47/data/es_{nm}_beta.csv',index=False)
    pd.DataFrame(V).to_csv(B+f'rev47/data/es_{nm}_sigma.csv',index=False)
    print(nm,hb,np.round(b,3))
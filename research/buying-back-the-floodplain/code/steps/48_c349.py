import warnings; warnings.filterwarnings('ignore')
exec(COMMON, globals()); S0['cb96']=S0.cb96&(S0.confirmed_buyback==True); S,UU,Sp=build(P); d0=panel(S,UU)
from scipy.stats import chi2
elev=pd.read_csv('rev8/data/au_lismore_parcels_overlay_with_elevation.csv')
elev['depth']=np.clip(14.40-elev.elev_m_nsw5m,0,None)
Pu,_=mkunits(P); pe=Pu.merge(elev[['cadid','depth']],on='cadid',how='left'); pe=pe[pe.town=='Lismore']
cx=pe.groupby('unit').agg(depth=('depth','mean'),cover=('depth',lambda x:x.notna().mean()))
dl=d0[d0.town=='Lismore'].merge(cx,left_on='unit',right_index=True,how='left'); dl=dl[dl.cover>=0.5].copy()
for p_ in 'FOC': dl['d'+p_]=dl.depth*dl['p'+p_]
bins=[-0.01,0.0001,3,5,99]; bx=[]
def addbins(df):
    df['db']=pd.cut(df.depth,bins,labels=['0','0-3','3-5','5+']).astype(str)
    for b_ in ['0-3','3-5','5+']:
        for p_ in 'FOC':
            c=f'b{b_}{p_}'.replace('-','_').replace('+','p'); df[c]=((df.db==b_)*df['p'+p_]).astype(float)
    return [f'b{b_}{p_}'.replace('-','_').replace('+','p') for b_ in ['0-3','3-5','5+'] for p_ in 'FOC']
bx=addbins(dl)
def wald(r,names,R):
    i=[r['xs'].index(n) for n in names]; b=r['b'][i]; V=r['V'][np.ix_(i,i)]; Rb=R@b; W=float(Rb@np.linalg.solve(R@V@R.T,Rb)); return W,1-chi2.cdf(W,R.shape[0])
TM={}
TM['base'],_,_=ppml(dl,X3); TM['lin'],_,_=ppml(dl,X3+['dF','dO','dC']); TM['bins'],_,_=ppml(dl,X3+bx)
TM['support'],_,_=ppml(dl[(dl.depth>=3.59)&(dl.depth<=5.2)],X3)
TM['expctrl'],_,_=ppml(dl[(dl.high==1)|(dl.depth>=2)],X3+['dF','dO','dC'])
for k,v in TM.items(): print(k,'n',v['n'],'G',v['G'],v['Gh'],dict(zip(v['xs'][:6],np.round(v['b'][:6],3))),np.round(v['p'][:3],3))
R=np.array([[-1,1,0],[-1,0,1.]])
W=dict(T_joint=wald(TM['lin'],['dF','dO','dC'],R),T_O=wald(TM['lin'],['dF','dO','dC'],R[:1]),T_C=wald(TM['lin'],['dF','dO','dC'],R[1:]))
print(W); print('bins',dict(zip(bx,np.round(TM['bins']['b'][3:],3))))
sl=Sp[Sp.town=='Lismore'].merge(elev[['cadid','depth']],on='cadid',how='inner').copy()
for p_ in 'FOC': sl['d'+p_]=sl.depth*sl['p'+p_]
addbins(sl)
PM={}
PM['base']=feols(sl,X3); PM['lin']=feols(sl,X3+['dF','dO','dC']); PM['bins']=feols(sl,X3+bx)
PM['support']=feols(sl[(sl.depth>=3.59)&(sl.depth<=5.2)],X3)
PM['expctrl']=feols(sl[(sl.high==1)|(sl.depth>=2)],X3+['dF','dO','dC'])
for k,v in PM.items(): print('P',k,'n',v['n'],dict(zip(v['xs'][:6],np.round(v['b'][:6],3))),np.round(v['p'][:3],3))
W['P_joint']=wald(PM['lin'],['dF','dO','dC'],R); print(W['P_joint'])
pickle.dump(dict(TM=TM,PM=PM,W=W),open(B+'rev47/data/exposure_models.pkl','wb'))
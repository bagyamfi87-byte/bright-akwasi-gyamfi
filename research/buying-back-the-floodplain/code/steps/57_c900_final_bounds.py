import warnings, pickle; warnings.filterwarnings('ignore')
exec(COMMON, globals()); S0['cb96']=S0.cb96&(S0.confirmed_buyback==True); S0['cb74']=S0.cb74&(S0.confirmed_buyback==True)
bad=REC[REC.address.str.contains('64 ELLIOTT ST|63-65 ALEXANDRA|23 OSTROM S,')]
badk=set(zip(bad.dealing_no.astype(str),bad.price))
S0['cb74x']=S0.cb74&np.array([k not in badk for k in zip(S0.dealing_no.astype(str),S0.price)])
from scipy.optimize import linprog
S,UU,Sp=build(P); S=S.merge(UU[['unit','high']],on='unit',how='left')
k=1000/12; NT=UU[UU.high==1].parcels.sum(); NC=UU[UU.high==0].parcels.sum()
S['era']=S.q>=pd.Period('2023Q1'); pre=S.q<=pd.Period('2021Q4')
QT=lambda m:int((m&(S.high==1)).sum()); QC=lambda m:int((m&(S.high==0)).sum())
th0=(QT(S.era)-QT(pre))/NT*k-(QC(S.era)-QC(pre))/NC*k
nT=QT(S.era); nC=QC(S.era)
# matched counts by zone under each acceptance rule (era sales)
cnt={'96':(QT(S.era&S.cb96),QC(S.era&S.cb96)),'77':(QT(S.era&S.cb74),QC(S.era&S.cb74)),'74':(QT(S.era&S.cb74x),QC(S.era&S.cb74x))}
print('NT',NT,'NC',NC,'theta0',th0,'era sales T/C',nT,nC,'matched',cnt)
def bounds(LT,LC,tot=None,share=None):
    c=np.array([-k/NT,k/NC]); A=[];b=[]
    if tot: A.append([1,1]); b.append(tot)
    if share is not None: A.append([-share,1-share]); b.append(0)
    bd=[(LT,nT),(LC,nC)]; out={}
    for sg,nm in [(1,'min'),(-1,'max')]:
        r=linprog(sg*c,A_ub=np.array(A) if A else None,b_ub=b if b else None,bounds=bd,method='highs'); out[nm]=(th0+c@r.x,r.x)
    # break-even range on the frontier
    fr={}
    for sg,nm in [(1,'min'),(-1,'max')]:
        r=linprog([sg,0],A_ub=np.array(A) if A else None,b_ub=b if b else None,A_eq=c.reshape(1,-1),b_eq=[-th0],bounds=bd,method='highs')
        fr[nm]=r.x if r.status==0 else None
    return out,fr
SC={'M0. No match assumed certain':(0,0),'M1. 74 extended-screen matches':cnt['74'],'M2. 77 strict matches':cnt.get('77',(None,None)),
    'M3. 96 locality-validated matches':cnt['96'],'M4. 96 matches, 5% false positives':(int(np.floor(0.95*cnt['96'][0])),int(np.floor(0.95*cnt['96'][1]))),
    'M5. 96 matches, 10% false positives':(int(np.floor(0.90*cnt['96'][0])),int(np.floor(0.90*cnt['96'][1])))}
RES={}
for nm,(LT,LC) in SC.items():
    if LT is None: continue
    for setn,kw in [('U',{}),('A0',dict(tot=793)),('A1',dict(tot=793*129/156)),('C',dict(tot=793*129/156,share=18/96))]:
        o,fr=bounds(LT,LC,**kw); RES[(nm,setn)]=dict(lo=o['min'][0],hi=o['max'][0],loG=o['min'][1],hiG=o['max'][1],frmin=fr['min'],frmax=fr['max'],LT=LT,LC=LC)
    print(nm,(LT,LC),{s:f"[{RES[(nm,s)]['lo']:.2f}, {RES[(nm,s)]['hi']:.2f}] be {RES[(nm,s)]['frmin'][0] if RES[(nm,s)]['frmin'] is not None else None:.0f}" for s in ['U','A0','A1','C']})
# cell-block bootstrap of theta0 and the break-even intercept
u=S.groupby('unit').agg(pre=('q',lambda x:(x<=pd.Period('2021Q4')).sum()),era=('q',lambda x:(x>=pd.Period('2023Q1')).sum())).reindex(UU.unit,fill_value=0).join(UU.set_index('unit')[['parcels','high','blk']])
rng=np.random.default_rng(20261218); B_=1999; th=[];be=[]
uT=u[u.high==1]; uC=u[u.high==0]
for _ in range(B_):
    a=uT.sample(len(uT),replace=True,random_state=rng.integers(1e9)); c_=uC.sample(len(uC),replace=True,random_state=rng.integers(1e9))
    t=(a.era.sum()-a.pre.sum())/a.parcels.sum()*k-(c_.era.sum()-c_.pre.sum())/c_.parcels.sum()*k
    th.append(t); be.append((t+18*k/c_.parcels.sum())*a.parcels.sum()/k)
th=np.array(th); be=np.array(be)
BOOT=dict(se=th.std(ddof=1),ci=np.percentile(th,[2.5,97.5]),be_ci=np.percentile(be,[2.5,97.5]),be_med=np.median(be),B=B_)
print('theta0',th0,'boot se',BOOT['se'],'ci',BOOT['ci'],'break-even (GC=18) 95% band',BOOT['be_ci'])
pickle.dump(dict(RES=RES,SC=SC,cnt=cnt,th0=th0,NT=NT,NC=NC,nT=nT,nC=nC,BOOT=BOOT),open(B+'rev47/data/final_bounds.pkl','wb'))

def drop_town(t):
    s=S[S.town!=t]; return ppml(panel(s,UU[UU.town!=t]),X3), feols(Sp[Sp.town!=t],X3)
for t,k in [('Lismore','Lis'),('Casino','Cas'),('Woodburn_Coraki','Woo')]:
    RES['T_drop'+k],RES['P_drop'+k]=drop_town(t)
d20=d0[d0.q.dt.year!=2020]; RES['T_no2020']=ppml(d20,X3); RES['P_no2020']=feols(Sp[Sp.contract_date.dt.year!=2020],X3)
# placebo date: pre-flood only, fake treatment from 2021Q1
dpre=d0[d0.et<0].copy(); dpre['hFake']=dpre.high*(dpre.et>=-4).astype(int)
spre=Sp[Sp.et<0].copy(); spre['hFake']=spre.high*(spre.et>=-4).astype(int)
RES['T_plcdate']=ppml(dpre,['hFake']); RES['P_plcdate']=feols(spre,['hFake'])
# placebo zone: P4 vs outside, buyback cells dropped
def plz(d):
    d=d[d.prio.isin([0,4])].copy(); d['high']=(d.prio==4).astype(int)
    for p_ in ['F','O','C']: d['h'+p_]=d.high*d['p'+p_]
    return d
RES['T_plczone']=ppml(plz(d0),X3); RES['P_plczone']=feols(plz(Sp),X3)
print({k:(np.round(v['b'],3).tolist(),np.round(v['p'],3).tolist()) for k,v in RES.items() if 'drop' in k or 'plc' in k or '2020' in k})
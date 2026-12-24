era=S.era.values
def pool(mask):
    E=S[era&mask]; M=S[era&S.cb96.values]
    up={c:((E.lga==c[0])&(E.high==c[1])).sum() for c in cells}
    lo_={c:((M.lga==c[0])&(M.high==c[1])).sum() for c in cells}
    return up,lo_
sets={'A':dict(mask=np.ones(len(S),bool)),'B':dict(mask=np.ones(len(S),bool),town=True),'C':dict(mask=np.ones(len(S),bool),town=True,prio=True),
      'D':dict(mask=S.afteroffer.values,town=True,prio=True),
      'E':dict(mask=(S.afteroffer&~S.later&S.pricerange&S.nonstrata).values,town=True,prio=True)}
BND={}
for nm,kw in sets.items():
    BND[nm]=bounds(nm,**kw); o=BND[nm]
    print(nm,'pool T/C',o['poolT'],o['poolC'],'| theta in [%.2f, %.2f]'%(o['min']['theta'],o['max']['theta']),'GT at min',round(o['min']['GT']),'GC',round(o['min']['GC']),'| at max GT',round(o['max']['GT']),'GC',round(o['max']['GC']))
# break-even purchases in treated zone with GC=18
Gbe=(thM+78*k/NT)*NT/k; print('break-even G_T (G_C=18):',Gbe, 'share of treated era sales', Gbe/669)
pickle.dump(dict(BND=BND,th0=th0,thM=thM,Gbe=Gbe,NT=NT,NC=NC,rates=dict(Tpre=QTpre/NT*k,Cpre=QCpre/NC*k,Tera=QTera/NT*k,Cera=QCera/NC*k)),open(B+'rev47/data/bounds_exact.pkl','wb'))
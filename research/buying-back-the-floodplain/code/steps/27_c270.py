ra=pickle.load(open(B+'rev43/data/res_a.pkl','rb')); rb=pickle.load(open(B+'rev43/data/res_b.pkl','rb'))
def st(p): return '***' if p<0.01 else '**' if p<0.05 else '*' if p<0.1 else ''
def col(r):
    out={}
    for k in X3:
        i=r['xs'].index(k); out[k]=[f"{r['b'][i]:.3f}{st(r['p'][i])}",f"({r['se'][i]:.3f})"]
    out['pct']=f"{100*(np.exp(r['b'][2])-1):.1f}"; out['n']=f"{r['n']:,}"; out['ncl']=str(r['ncl']); out['G']=f"{r['G']} ({r['Gh']})"
    return out
K3={k:col(v) for k,v in ra['RA'].items()}
K3.update({k:col(v) for k,v in rb['BD'].items()})
K3['PEQ']={k:f"{v[1]:.3f}" for k,v in ra['PEQ'].items()}; K3['PEQd']={k:f"{v[0]:.3f}" for k,v in ra['PEQ'].items()}
K3['WB']={k:f"{v[1]:.3f}" for k,v in rb['WB'].items()}
K3['BAL']={str(h):{k:(v if not isinstance(v,tuple) else [f"{v[0]:.3f}{st(v[2])}",f"({v[1]:.3f})",v[3]]) for k,v in d.items()} for h,d in rb['BAL'].items()}
K3['MX']={k:v for k,v in MX.items()}
REC3=pd.read_csv(B+'rev43/data/buyback_reconciliation_v3.csv')
ins=REC3[REC3.in_estimation_sample]
K3['rec']=dict(unique=len(REC3),gradeA=int((REC3.grade=='A').sum()),gradeB=int((REC3.grade=='B').sum()),wrong_all=int(REC3.wrong_town.sum()),
   valid_all=int(REC3.valid_match.sum()),insample=int(len(ins)),wrong_in=int(ins.wrong_town.sum()),valid_in=int(ra['n96']),strict_in=int(ra['n74']),
   variant_in=int((ins.locality_variant_only).sum()),exact_in=int(ins.locality_exact.sum()),
   by_town_valid=REC3[REC3.valid_match].town.value_counts().to_dict(),by_town_in=ins[ins.valid_match].town.value_counts().to_dict())
K3['prio_valid']={'P1–2':38,'P3':40,'P4':18}; K3['prio_strict']={'P1–2':34,'P3':30,'P4':13}
K3['grp']=dict(n=[424,232,730,82,621],med=[0.743,0.538,0.688,0.727,1.033])
json.dump(K3,open(B+'rev43/data/tables_v3.json','w'),indent=1,default=str)
print(K3['rec']); print(K3['BAL']); print(K3['WB'],K3['PEQ'])
out=REC3.copy(); out['audit_flag']=np.select([out.wrong_town,out.locality_variant_only,out.strict_match],['EXCLUDE: register locality is a different town','KEEP: suburb variant of the same town','KEEP: strict match (exact locality, grade A)'],'KEEP: valid match (grade B or other)')
out['p4_flag']=np.where(out.priority_map==4,'Matched buyback in priority 4 (indicative raise/retrofit zone) - check exception or mapping','')
out.to_excel('Buyback_reconciliation_file_v3.xlsx',index=False)
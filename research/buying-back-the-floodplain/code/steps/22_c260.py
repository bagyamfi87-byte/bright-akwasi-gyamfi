if 'BD' not in globals():
    exec(COMMON, globals()); BD=pickle.load(open(B+'rev43/data/res_b.pkl','rb'))['BD']
for h in [100,250,500]:
    s,U_,sp=build(P[P.dbound<=h],unit='seg',minp=5)
    dpan=panel(s,U_); both=U_.groupby('seg').high.nunique(); segs=set(both[both==2].index); dpan=dpan[dpan.seg.isin(segs)]
    try:
        BD[f'T_b{h}'],_,_=ppml(dpan,X3,cl='seg')
        print(h,np.round(BD[f'T_b{h}']['b'],3),np.round(BD[f'T_b{h}']['p'],3),BD[f'T_b{h}']['n'],BD[f'T_b{h}']['G'],BD[f'T_b{h}']['ncl'])
    except Exception as e: print(h,e)
rb=pickle.load(open(B+'rev43/data/res_b.pkl','rb')); rb['BD']=BD; pickle.dump(rb,open(B+'rev43/data/res_b.pkl','wb'))
for h in [100,250,500]: print(h,BD[f'P_b{h}']['n'],BD[f'P_b{h}']['ncl'],np.round(BD[f'P_b{h}']['se'],3))
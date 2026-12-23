from common import *
a=pd.read_csv(out/'strategy.csv')
a['se']=(a.upper-a.lower)/3.92
a['upper90bp']=(a['diff']+norm.ppf(.95)*a.se)*100
a['lower90bp']=(a['diff']-norm.ppf(.95)*a.se)*100
a['breakeven_bp']=a.apply(lambda r:100*(r.ret1-r.ret0)/(r.turn1-r.turn0) if r.bps==0 and r.turn1>r.turn0 and r.ret1>r.ret0 else np.nan,axis=1)
for value in [5,10,25]:
 a[f'equiv{value}']=np.maximum(norm.sf((a['diff']+value/100)/a.se),norm.cdf((a['diff']-value/100)/a.se))
a.to_csv(out/'tolerance.csv',index=False)

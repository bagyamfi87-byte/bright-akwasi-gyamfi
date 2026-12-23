from common import *
from refit import mat
rows=[]
for k in keys[1:]:
 g=panel('GB');c=panel(k);idx=g.index.intersection(c.index)
 for h in [0,4]:
  x=mat(c.loc[idx],h);b=mat(g.loc[idx],h)
  X=np.block([[x,np.zeros_like(x)],[b,b]])
  X=np.delete(X,x.shape[1]+3,axis=1);y=np.r_[c.loc[idx].z,g.loc[idx].z]
  for t in tau:
   beta,score,loss=lp(X,y,t,score=True)
   old=ar('Table3D_green');old=old[(old.Comparison=='Green bond vs '+k)&(old['quantile']==t)].iloc[int(h==4)]
   rows.append([k,h,t,old['CPU x green'],beta[x.shape[1]+1]])
pd.DataFrame(rows,columns='key spec tau archived restricted'.split()).to_csv(out/'restricted.csv',index=False)

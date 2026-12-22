import time
t=time.time(); dd=panel(S,UU); r,_,_=ppml(dd,X3); print(time.time()-t, dict(zip(X3,np.round(r['b'],3))))
Sm=S[~S.cb96.values]; dd=panel(Sm,UU); r,_,_=ppml(dd,X3); print('matched removed',dict(zip(X3,np.round(r['b'],3))))
print(r.keys())
from common import *
from multiprocessing import Pool
def job(k):
 d=panel(k).dropna(subset=['alt']);n=len(d);y=d.y.values;lst=[]
 assert np.isfinite(d.values).all()
 for t in tau:
  def score(extra):
   X=d[['one','lag','vix']+list(C)+extra].values;pred=np.zeros(n)
   for j in range(1000,n,20):
    b=lp(X[j-1000:j],y[j-1000:j],t)
    pred[j:j+20]=X[j:j+20]@b
   u=y[1000:]-pred[1000:];return u*(t-(u<0))
  base=score([])
  for var in ['cpu','delay','broad','alt']:
   aug=score([var]);v,se,stat,p=test(aug-base)
   lst.append([k,t,var,len(aug),str(d.index[-1].date()),base.mean(),aug.mean(),v/base.mean()*100,stat,p])
 return lst
if __name__=='__main__':
 with Pool(4) as pool: rows=sum(pool.map(job,keys),[])
 a=pd.DataFrame(rows,columns='key tau variable N end benchmark augmented pct t p'.split())
 a['holm']=holm(a.p);a.to_csv(out/'timing.csv',index=False)

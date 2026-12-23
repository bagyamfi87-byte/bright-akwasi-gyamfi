from common import *
from multiprocessing import Pool
D={k:panel(k) for k in keys}
controls=[[],['rate10','slope','ratevol'],['credit'],['usd','eur'],list(C),list(C)+['news']]
def mat(d,h):return d[['one','cpu','vix','lag']+controls[h]].to_numpy()
def fit(d,h,t):
 X=mat(d,h);y=d.z.values;b,s,l=lp(X,y,t,score=True);u=y-X@b;n=len(u)
 hq=n**(-1/3)*norm.ppf(.975)**(2/3)*(1.5*norm.pdf(norm.ppf(t))**2/(2*norm.ppf(t)**2+1))**(1/3)
 hw=(norm.ppf(min(t+hq,.999))-norm.ppf(max(t-hq,.0001)))*min(u.std(),np.diff(np.quantile(u,[.25,.75]))[0]/1.34)
 A=(X*(abs(u)<=hw)[:,None]).T@X/(2*n*hw)
 sc=pd.Series(s*(X@np.linalg.inv(A)[:,1])/n,index=d.index).groupby(d.index.to_period('M')).sum()
 return b[1],sc,l
def calc(k):
 d=D[k];groups=pd.factorize(d.index.to_period('M'))[0];m=groups.max()+1
 rng=np.random.default_rng(2026+keys.index(k));w=[]
 for i in range(499):
  jj=(rng.integers(0,m,(int(np.ceil(m/3)),1))+np.arange(3))%m
  w.append(np.bincount(jj.ravel()[:m],minlength=m)[groups])
 return np.array(w)
W={k:calc(k) for k in keys}
def boot(task):
 k,t,h=task;d=D[k];X=mat(d,h);y=d.z.values;v=[]
 for w in W[k]:
  ix=w>0;v.append(lp(X[ix],y[ix],t,w[ix])[1])
 return (task,v)
def main():
 a=[];b=[];e={};delta=[]
 for k in keys:
  for t in tau:
   for h in range(6):
    v,s,l=fit(D[k],h,t);se=np.linalg.norm(s);a.append([k,t,h,v,se,2*norm.sf(abs(v/se)),l]);e[k,t,h]=v
   if k!='GB':
    idx=D['GB'].index.intersection(D[k].index)
    for h in [0,4]:
     g,gs,_=fit(D['GB'].loc[idx],h,t);c,cs,_=fit(D[k].loc[idx],h,t)
     v=g-c;se=np.linalg.norm(gs-cs);b.append([k,t,h,len(idx),v,se,2*norm.sf(abs(v/se)),v-1.644853627*se,v+1.644853627*se])
 pd.DataFrame(a,columns='key tau spec beta se p loss'.split()).to_csv(out/'slopes.csv',index=False)
 pd.DataFrame(b,columns='key tau spec n beta se p low high'.split()).to_csv(out/'contrasts.csv',index=False)
 jobs=[(k,t,h) for k in keys for t in tau for h in [0,1,2,4]]
 with Pool(6) as pool:
  v={}
  for job,vec in pool.imap_unordered(boot,jobs):v[job]=np.array(vec);print(job,flush=True)
 for k,t,h in jobs:
  if not h:continue
  z=v[k,t,0]-v[k,t,h];lo,hi=np.quantile(z,[.025,.975]);p=min(1,2*(min((z<=0).sum(),(z>=0).sum())+1)/500)
  delta.append([k,t,h,e[k,t,0],e[k,t,h],e[k,t,0]-e[k,t,h],lo,hi,p])
 pd.DataFrame(delta,columns='key tau spec base controlled change low high p'.split()).to_csv(out/'paired.csv',index=False)
 np.savez_compressed(out/'paired_draws.npz',**{'_'.join(map(str,k)):x for k,x in v.items()})
if __name__=='__main__':main()

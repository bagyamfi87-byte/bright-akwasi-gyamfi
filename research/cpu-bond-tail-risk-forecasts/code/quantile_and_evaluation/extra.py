from common import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
A=[];G=[];E=[];R=[];H=[];S=[]
rng=np.random.default_rng(7441)
def weight(x,idx):
 return x[idx].mean()
def band(x,block):
 n=len(x);N=4999;v=np.r_[0.,np.cumsum(np.r_[x,x[:block]])];m=n//block;rem=n%block
 st=rng.integers(0,n,(N,m+1))
 b=((v[st[:,:m]+block]-v[st[:,:m]]).sum(1)+(v[st[:,-1]+rem]-v[st[:,-1]]))/n
 return np.quantile(b,[.025,.975])
for j,k in enumerate(keys):
 obj=pd.read_pickle(base/'cache/oos'/f'{k}_RV3.pkl');dates=obj['dates'][1000:];y=obj['r'][1000:];n=len(y)
 assert np.allclose(y,r.loc[dates,k])
 rv=C.ratevol;pm=dates.to_period('M');hi=(rv>rv.expanding(36).median().shift()).reindex(pm-1).to_numpy().astype(bool)
 assert np.isfinite(rv.expanding(36).median().shift().reindex(pm-1)).all()
 def get(m,a):return np.array(obj['out'][m,a])[:,1000:]
 for a in tau:
  v,e=get('GM-RV-CREDIT',a);w,f=get('GM-RV-CREDIT-CPU',a)
  assert (e<0).all() and (f<0).all()
  def score(q,s):return -(y<=q).astype(float)*(q-y)/(a*s)+q/s+np.log(-s)-1
  gain=score(v,e)-score(w,f);m,se,t,p=test(gain)
  rec=ar('Table5F_dm');rec=rec[(rec.Asset==names[j])&(rec.Model=='GM-RV-CREDIT-CPU')&(rec.alpha==a)].iloc[0]
  assert abs(m+rec['Mean loss diff'])<1e-8 and abs(t+rec['DM t'])<1e-7
  a1,a2=band(gain,20);b1,b2=band(gain,60)
  A.append([k,a,n,m,se,t,p,m-1.96*se,m+1.96*se,a1,a2,b1,b2])
  x=gain[:,None]*np.stack((~hi,hi),axis=1)
  v0=hac(x);mn=x.mean(0);wald=mn@np.linalg.solve(v0,mn)
  u=np.array([-1/(~hi).mean(),1/hi.mean()]);influence=np.where(hi,(gain-gain[hi].mean())/hi.mean(),-(gain-gain[~hi].mean())/(~hi).mean());dt=u@mn/np.sqrt(hac(influence)[0,0])
  G.append([k,a,(~hi).sum(),hi.sum(),gain[~hi].mean(),gain[hi].mean(),wald,chi2.sf(wald,2),dt,2*norm.sf(abs(dt))])
  def direction(v,e,w,f):
   hit=(y<=v).astype(float)
   deriv=(1-hit/a)*(w-v)/e+((hit*(v-y)/a-v)/e**2+1/e)*(f-e)
   avg,sd,t,_=test(deriv);return avg,t,norm.cdf(t)
  mix=score(.5*(v+w),.5*(e+f));E.append([k,a,*direction(v,e,w,f),*direction(w,f,v,e),np.mean(score(v,e)-mix)])
  def cost(z):
   u=y-z
   return np.where(u>=0,u,-u*(1-a)/a)*10000
  c=cost(v);d=cost(w);dm,ds,ts,ps=test(c-d)
  S.append([k,a,c.mean(),d.mean(),dm,dm-1.96*ds,dm+1.96*ds,ps,(y<v).mean(),(y<w).mean()])
  for loss_cap in [.5,1.0]:
   for bps in [0,5,10]:
    def strat(es):
     weight=np.minimum(1,loss_cap/(-es))
     ret=np.expm1(y/100); gross=weight*ret
     old=weight*(1+ret)/(1+gross)
     turnover=np.abs(weight-np.r_[0.,old[:-1]])
     net=gross-bps*1e-4*turnover
     return [weight.mean(),252*turnover.mean(),net.mean()*252*100,net.std(ddof=1)*np.sqrt(252)*100,(net< -loss_cap/100).mean()*100,net]
    b=strat(e);c1=strat(f);ret=c1[-1]-b[-1]
    m1,s1,_,p1=test(ret*252*100)
    R.append([k,a,loss_cap,bps,*b[:-1],*c1[:-1],m1,m1-1.96*s1,m1+1.96*s1,p1])
  for tag,V,F in [('base',v,e),('cpu',w,f)]:
   hit=(y<=V).astype(float);u=hit-a;res=F-V+(V-y)*hit/a
   av,ss,tt,pp=test(res);th,sd,_,pv=test(u)
   H.append([k,a,tag,hit.sum(),hit.mean(),pv,av,pp])
def write(rows,cols,name,tests):
 df=pd.DataFrame(rows,columns=cols.split())
 for col in tests:df[col+'_holm']=holm(df[col])
 df.to_csv(out/(name+'.csv'),index=False);return df
g=write(A,'key tau n gain se t p lower upper lo20 hi20 lo60 hi60','gains',['p'])
reg=write(G,'key tau loN hiN low high wald p diffT diffP','state',['p','diffP'])
enc=write(E,'key tau dBase tBase pBase dCPU tCPU pCPU blend','encompass',['pBase','pCPU'])
write(S,'key tau cost0 cost1 saved lower upper p ex0 ex1','cost',['p'])
write(H,'key tau model hits rate hitP residual esP','calibration',['hitP','esP'])
write(R,'key tau cap bps w0 turn0 ret0 sd0 breach0 w1 turn1 ret1 sd1 breach1 diff lower upper p','strategy',[])
fig,axs=plt.subplots(1,3,figsize=(12,4.4),sharey=True,sharex=True)
for ax,a in zip(axs,tau):
 x=g[g.tau==a];ax.axvline(0,ls='--',lw=1,c='#454957')
 for i,row in enumerate(x.itertuples()):
  ax.plot([row.lo60,row.hi60],[3-i+.10]*2,lw=1.7,color='#b05a22')
  ax.plot([row.lo20,row.hi20],[3-i-.10]*2,lw=1.7,color='#254f84')
  ax.plot(row.gain,3-i,'o',color='#007365',ms=6)
 ax.set_title(f'{100*a:g}% tail',weight='bold');ax.set_yticks(range(4),['AGG','BNDX','BWX','Green index']);ax.grid(axis='y',color='#e3e7ec');ax.set_ylim(-.5,3.5);ax.spines[:].set_visible(False);ax.tick_params(length=0);ax.set_axisbelow(True)
from matplotlib.lines import Line2D
fig.legend(handles=[Line2D([],[],marker='o',color='#007365',ls='',label='Mean gain'),Line2D([],[],color='#254f84',label='20-day blocks'),Line2D([],[],color='#b05a22',label='60-day blocks')],ncol=3,loc='lower center',frameon=False)
fig.subplots_adjust(bottom=.24);fig.text(.5,.145,'Mean FZ0 loss saved by adding CPU',ha='center');fig.savefig('gain.png',dpi=300,bbox_inches='tight')

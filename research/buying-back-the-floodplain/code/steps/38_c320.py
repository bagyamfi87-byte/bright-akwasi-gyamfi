import numpy as np, pandas as pd, pickle, json
from scipy import stats
B=''
def load(nm):
    b=pd.read_csv(B+f'rev47/data/es_{nm}_beta.csv'); V=pd.read_csv(B+f'rev47/data/es_{nm}_sigma.csv').values
    return b.hb.values,b.b.values,V
alpha=0.05
def intervals(hb,beta,V,w_post,Mgrid,kind):
    post=hb>=0; prei=np.where(hb<0)[0]; hp=hb[post]; t=hp+1
    k=len(beta); W=np.zeros(k); W[np.where(post)[0]]=w_post
    th=W@beta; se=np.sqrt(W@V@W); out=[]
    if kind=='RM':
        # consecutive differences among pre coefficients plus reference (0 at hb=-1)
        order=list(prei)  # ascending hb
        A=[]
        for a,b_ in zip(order[:-1],order[1:]):
            if hb[b_]-hb[a]==1: v=np.zeros(k); v[b_]=1; v[a]=-1; A.append(v)
        last=order[-1]
        if hb[last]==-2: v=np.zeros(k); v[last]=-1; A.append(v)   # 0 - beta_{-2}
        A=np.array(A); D=A@beta; seD=np.sqrt(np.einsum('ij,jk,ik->i',A,V,A))
        zD=stats.norm.ppf(1-alpha/(2*2*len(D))); Dup=np.max(np.abs(D)+zD*seD); Dhat=np.max(np.abs(D))
        zt=stats.norm.ppf(1-alpha/4)
        for M in Mgrid:
            bias=M*Dup*(w_post@t); biashat=M*Dhat*(w_post@t)
            out.append(dict(M=M,set_lo=th-biashat,set_hi=th+biashat,ci_lo=th-bias-zt*se,ci_hi=th+bias+zt*se))
        return th,se,out,dict(Dhat=Dhat,Dup=Dup,nD=len(D))
    else:
        i2=np.where(hb==-2)[0][0]
        W2=W.copy(); W2[i2]+= (w_post@t)        # theta_adj = w'beta_post + beta_{-2} * sum w t
        tha=W2@beta; sea=np.sqrt(W2@V@W2); z=stats.norm.ppf(1-alpha/2)
        for M in Mgrid:
            bias=M*(w_post@(t*(t+1)/2))
            out.append(dict(M=M,set_lo=tha-bias,set_hi=tha+bias,ci_lo=tha-bias-z*sea,ci_hi=tha+bias+z*sea))
        return tha,sea,out,{}
RES={}
for nm in ['full','nocovid']:
    hb,beta,V=load(nm); hp=hb[hb>=0]
    targets={'avg':np.isin(hp,[3,4,5,6,7]).astype(float)/5,'peak':(hp==3).astype(float),'avg_all':(hp>=2).astype(float)/np.sum(hp>=2)}
    for tn,w in targets.items():
        for kind,Mg in [('RM',[0,0.1,0.25,0.5,0.75,1,1.5,2]),('SD',[0,0.01,0.02,0.05,0.1])]:
            th,se,out,info=intervals(hb,beta,V,w,Mg,kind)
            # breakdown
            fine=np.round(np.arange(0,2.001,0.005),3) if kind=='RM' else np.round(np.arange(0,0.3,0.0005),4)
            _,_,o2,_=intervals(hb,beta,V,w,fine,kind)
            brk=next((r['M'] for r in o2 if r['ci_lo']<=0),None)
            RES[(nm,tn,kind)]=dict(th=th,se=se,rows=out,brk=brk,info=info)
            print(nm,tn,kind,'theta',round(th,3),'se',round(se,3),'breakdown',brk,info)
pickle.dump(RES,open(B+'rev47/data/honest_valid.pkl','wb'))
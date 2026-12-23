"""Recompute the paired H2 contrast from the public daily losses and compare it with the reported results.
Covers BWX, BNDX and AGG. Holm adjustments use the reported p-values of all twelve portfolio-tail comparisons."""
import numpy as np,pandas as pd
from pathlib import Path
from scipy.stats import norm
H=Path(__file__).resolve().parent
def hac(x):
    n=len(x);m=x.mean();u=x-m;L=int(4*(n/100)**(2/9));v=u@u+sum(2*(1-j/(L+1))*(u[j:]@u[:-j]) for j in range(1,L+1));se=np.sqrt(v)/n;return m,se,2*norm.sf(abs(m/se))
def holm(p):
    p=np.asarray(p);o=p.argsort();r=np.empty(len(p));c=0
    for j,i in enumerate(o): c=max(c,min(1,(len(p)-j)*p[i]));r[i]=c
    return r
a=pd.read_csv(H/'results/principal/h2_principal.csv');REP={'principal':a[a['sample']=='full'],'refit':pd.read_csv(H/'results/refit/refit_level.csv'),'penalized':pd.read_csv(H/'results/penalized/penalized_main.csv')}
for name,rep in REP.items():
    d=pd.read_csv(H/f'data/daily_losses_etf_{name}.csv.gz');assert len(rep)==12;assert np.allclose(holm(rep.p),rep.p_H,atol=1e-10)
    print('\n'+name)
    for (k,t),g in d.groupby(['portfolio','alpha']):
        g=g.sort_values('date');m,se,p=hac(((g.credit-g.credit_cpu)-(g.rates_credit-g.rates_credit_cpu)).to_numpy());r=rep[(rep.portfolio==k)&np.isclose(rep.alpha,t)].iloc[0]
        assert np.allclose([m,se,p],[r['mean'],r.se,r.p],atol=1e-6),(name,k,t)
        print(f'{k:5s}{100*t:4.1f}%  contrast {m: .4f}  SE {se:.4f}  HAC p {p:.3f}  Holm p {r.p_H:.3f}')
print('\nAll public contrasts match the reported results.')

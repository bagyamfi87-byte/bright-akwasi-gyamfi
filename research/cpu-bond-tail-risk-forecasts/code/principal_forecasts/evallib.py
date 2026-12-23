
import os
exec(open(os.environ['CS_WORKDIR']+'/.cache/lib.py').read())
from scipy.stats import chi2, norm
from arch.bootstrap import MCS
import statsmodels.api as sm
CACHE = os.environ['CS_WORKDIR']+'/.cache/oos'
ALPHAS = [0.01, 0.025, 0.05]
MODELS = ['GARCH','GJR','GM-CPU','GM-NEWS','GM-BROAD','FHS','FZ1F','FZ1F-CPU','FZ1F-NEWS']
def kupiec(h, a):
    n = len(h); x = h.sum(); p = x/n
    if x in (0, n): return np.nan
    lr = -2*((n-x)*np.log(1-a) + x*np.log(a) - (n-x)*np.log(1-p) - x*np.log(p)); return chi2.sf(lr, 1)
def christoffersen(h, a):
    h = h.astype(int); n00=n01=n10=n11=0
    for i in range(1,len(h)):
        if h[i-1]==0 and h[i]==0: n00+=1
        elif h[i-1]==0 and h[i]==1: n01+=1
        elif h[i-1]==1 and h[i]==0: n10+=1
        else: n11+=1
    p01 = n01/max(n00+n01,1); p11 = n11/max(n10+n11,1); p = (n01+n11)/max(n00+n01+n10+n11,1)
    def ll(p_, a_, b_): return (a_*np.log(1-p_) if a_ else 0) + (b_*np.log(p_) if b_ else 0)
    if p in (0,1): return np.nan
    lr_ind = -2*(ll(p, n00+n10, n01+n11) - ll(p01, n00, n01) - ll(p11, n10, n11))
    x = h.sum(); n=len(h); ph = x/n
    lr_uc = -2*((n-x)*np.log(1-a) + x*np.log(a) - (n-x)*np.log(1-ph) - x*np.log(ph))
    return chi2.sf(lr_uc + lr_ind, 2)
def dq_test(h, v, a, lags=4):
    hs = h.astype(float) - a; y = hs[lags:]
    X = np.column_stack([np.ones(len(y))] + [hs[lags-j:-j] for j in range(1,lags+1)] + [v[lags:]])
    b = np.linalg.lstsq(X, y, rcond=None)[0]
    stat = b @ X.T @ X @ b / (a*(1-a)); return chi2.sf(stat, X.shape[1])
def mcneil_frey(y, v, e, sig, reps=2000, seed=1):
    h = y <= v
    if h.sum() < 5: return np.nan
    z = ((y - e)/sig)[h]   # standardized exceedance residuals; mean 0 if ES is correct
    t0 = z.mean()/ (z.std(ddof=1)/np.sqrt(len(z)))
    rng = np.random.default_rng(seed); zc = z - z.mean(); cnt = 0
    for _ in range(reps):
        b = rng.choice(zc, len(zc)); tb = b.mean()/(b.std(ddof=1)/np.sqrt(len(b)) + 1e-12)
        cnt += tb <= t0
    return cnt/reps   # one-sided: small p means losses beyond VaR are larger than ES predicts
def dm(l1, l2, lag=None):
    d = l1 - l2; n = len(d); lag = lag or int(np.floor(4*(n/100)**(2/9)))
    X = np.ones((n,1)); m = sm.OLS(d, X).fit(cov_type='HAC', cov_kwds={'maxlags':lag})
    return float(m.params[0]), float(m.tvalues[0]), float(m.pvalues[0])
def load(k, tag=''):
    return pickle.load(open(f'{CACHE}/{k}{tag}.pkl','rb'))
def common_mask(res, a, models=MODELS):
    m = np.ones(len(res['r']), bool); m[:res['start']] = False
    for mo in models: m &= ~np.isnan(res['out'][(mo,a)][0])
    return m

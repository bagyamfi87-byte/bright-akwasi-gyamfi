
import pandas as pd, numpy as np, warnings, time, os, pickle
warnings.filterwarnings('ignore')
from scipy.optimize import minimize
from scipy.signal import lfilter
from arch.univariate import SkewStudent
from arch import arch_model
import numba
SK = SkewStudent()
K = 12
R = pd.read_csv('returns.csv', index_col=0, parse_dates=True)
cpu = pd.read_csv('cpu_monthly.csv', index_col=0); cpu.index = pd.PeriodIndex(cpu.index, freq='M')
core = ['GB','ICLN','QCLN','TAN','LIT','CARBON','BNDX','AGG','BWX']
names = {'GB':'MSCI Global Green Bond','ICLN':'Global Clean Energy (ICLN)','QCLN':'Clean Edge Green Energy (QCLN)','TAN':'Solar (TAN)',
         'LIT':'Lithium & Battery (LIT)','CARBON':'ICE Global Carbon Futures','BNDX':'Intl Aggregate Bond (BNDX)','AGG':'US Aggregate Bond (AGG)','BWX':'Intl Treasury Bond (BWX)',
         'KARS':'Electric Vehicles (KARS)','TTF':'Dutch TTF Gas'}
cpu_z = {}
for col in ['cpu_index_narrow','cpu_index_broad','cpnews_index_narrow']:
    x = np.log(cpu[col].loc['2012-01':'2026-04']); cpu_z[col] = (x - x.mean())/x.std()
def beta_w(w2, K=K):
    k = np.arange(1, K+1)/(K+1); x = (1-k)**(w2-1); return x/x.sum()
def month_lags(dates, X, K=K):
    pm = dates.to_period('M'); Xm = dict(X.items())
    L = np.full((len(dates), K), np.nan)
    for j in range(K): L[:, j] = [Xm.get(p - (j+1), np.nan) for p in pm]
    return L
def month_lag1(dates, X):
    pm = dates.to_period('M'); Xm = dict(X.items()); return np.array([Xm.get(p-1, np.nan) for p in pm])
def gm_filter(p, r, L):
    mu, _, a, b, m, th, w2, eta, lam = p
    tau = np.exp(m + th * (L @ beta_w(w2))) if L is not None else np.full(len(r), np.exp(m))
    x = (r - mu)**2 / tau
    u = np.empty(len(r)); u[0] = 1.0; u[1:] = (1 - a - b) + a * x[:-1]
    return tau * lfilter([1.0], [1.0, -b], u)
def gm_nll(p, r, L):
    s2 = gm_filter(p, r, L)
    if not np.all(np.isfinite(s2)) or np.any(s2 <= 0): return 1e10
    ll = SK.loglikelihood([p[7], p[8]], r - p[0], s2, individual=False)
    return -ll if np.isfinite(ll) else 1e10
def fit_gm(r, L=None, x0=None):
    v = np.log(r.var())
    x0 = x0 if x0 is not None else [r.mean(), 0, 0.06, 0.92, v, 0.0, 3.0, 6.0, -0.05]
    bnds = [(-1,1),(0,0),(1e-4,0.5),(0.3,0.999),(v-5,v+5),(-5,5) if L is not None else (0,0),(1.0001,50) if L is not None else (3,3),(2.1,100),(-0.9,0.9)]
    return minimize(gm_nll, x0, args=(r, L), method='SLSQP', bounds=bnds,
                    constraints=[{'type':'ineq','fun':lambda p: 0.9999-p[2]-p[3]}], options={'maxiter':500,'ftol':1e-9})
def skt_q_es(eta, lam, alphas):
    out = {}
    for a in alphas:
        u = (np.arange(400)+0.5)/400*a
        out[a] = (float(SK.ppf(a, [eta, lam])), float(np.mean(SK.ppf(u, [eta, lam]))))
    return out
@numba.njit(error_model='numpy')
def fz1f_path(y, a, b, beta, gamma, alpha, k0, x, delta):
    T = len(y); v = np.empty(T); e = np.empty(T); k = k0
    for t in range(T):
        if t > 0:
            hit = 1.0 if y[t-1] <= v[t-1] else 0.0
            H = (1.0/e[t-1]) * (hit*y[t-1]/alpha - e[t-1])
            k = beta*k + gamma*H
        s = np.exp(k + delta*x[t])
        v[t] = a*s; e[t] = b*s
    return v, e
@numba.njit(error_model='numpy')
def fz0_mean(y, v, e, alpha):
    T = len(y); tot = 0.0
    for t in range(T):
        hit = 1.0 if y[t] <= v[t] else 0.0
        tot += -hit*(v[t]-y[t])/(alpha*e[t]) + v[t]/e[t] + np.log(-e[t]) - 1.0
    return tot/T
def fz1f_obj(p, y, alpha, x, use_x):
    a, b, beta, gamma = p[0], p[1], p[2], p[3]; delta = p[4] if use_x else 0.0
    if not (b < a < 0) or not (0 < beta < 0.9999) or abs(delta) > 3: return 1e6
    v, e = fz1f_path(y, a, b, beta, gamma, alpha, 0.0, x, delta)
    if not np.all(np.isfinite(e)) or np.any(e >= 0): return 1e6
    return fz0_mean(y, v, e, alpha)
def fit_fz1f(y, alpha, x, use_x, starts):
    best = None
    for s in starts:
        res = minimize(fz1f_obj, s, args=(y, alpha, x, use_x), method='Nelder-Mead', options={'maxiter':3000,'xatol':1e-6,'fatol':1e-8})
        if best is None or res.fun < best.fun: best = res
    return best
def fz0_loss(y, v, e, alpha):
    hit = (y <= v).astype(float)
    return -hit*(v-y)/(alpha*e) + v/e + np.log(-e) - 1.0

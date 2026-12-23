import os
exec(open(os.environ['CS_WORKDIR']+'/.cache/lib.py').read())
# ---- monthly US rate-volatility driver: log s.d. of daily changes in the 10y yield, z-scored
_up = os.environ['CS_WORKDIR']+'/.cache/fred/'
_f = {'DGS10': 'b83dfd03-DGS10.csv', 'DGS2': '23a86af9-DGS2.csv', 'BAA10Y': '4781d242-BAA10Y.csv'}
FR = pd.concat([pd.to_numeric(pd.read_csv(_up+f, parse_dates=['observation_date']).set_index('observation_date')[k], errors='coerce')
                for k, f in _f.items()], axis=1).loc['2013-01-01':'2026-05-08']
_g = FR['DGS10'].diff().groupby(FR.index.to_period('M'))
_rv = np.log(_g.std()).loc['2013-01':'2026-04']
rv_z = (_rv - _rv.mean())/_rv.std()
_cr = FR['BAA10Y'].groupby(FR.index.to_period('M')).mean().loc['2013-01':'2026-04']
cr_z = (_cr - _cr.mean())/_cr.std()

# ---- two-driver GARCH-MIDAS: log tau = m + th1 * L1 w(w1) + th2 * L2 w(w2)
def gm2_filter(p, r, L1, L2):
    mu, _, a, b, m, th1, w1, eta, lam, th2, w2 = p
    tau = np.exp(m + th1*(L1 @ beta_w(w1)) + th2*(L2 @ beta_w(w2)))
    x = (r - mu)**2/tau
    u = np.empty(len(r)); u[0] = 1.0; u[1:] = (1-a-b) + a*x[:-1]
    return tau*lfilter([1.0], [1.0, -b], u)
def gm2_nll(p, r, L1, L2):
    s2 = gm2_filter(p, r, L1, L2)
    if not np.all(np.isfinite(s2)) or np.any(s2 <= 0): return 1e10
    ll = SK.loglikelihood([p[7], p[8]], r-p[0], s2, individual=False)
    return -ll if np.isfinite(ll) else 1e10
def fit_gm2(r, L1, L2, x0):
    v = np.log(r.var())
    bnds = [(-1,1),(0,0),(1e-4,0.5),(0.3,0.999),(v-5,v+5),(-5,5),(1.0001,50),(2.1,100),(-0.9,0.9),(-5,5),(1.0001,50)]
    return minimize(gm2_nll, x0, args=(r, L1, L2), method='SLSQP', bounds=bnds,
                    constraints=[{'type':'ineq','fun':lambda p: 0.9999-p[2]-p[3]}], options={'maxiter':800,'ftol':1e-9})
def best_gm(r, L, starts):
    best = None
    for x0 in starts:
        f = fit_gm(r, L, x0=x0)
        if best is None or f.fun < best.fun: best = f
    return best
def best_gm2(r, L1, L2, starts):
    best = None
    for x0 in starts:
        f = fit_gm2(r, L1, L2, x0)
        if best is None or f.fun < best.fun: best = f
    return best

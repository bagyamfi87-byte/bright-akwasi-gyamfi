import os
exec(open(os.environ['CS_WORKDIR']+'/.cache/rv_lib.py').read())
# ---- GARCH-MIDAS with k long-run drivers: p = [mu, 0, a, b, m, eta, lam, th_1, w_1, ..., th_k, w_k]
def gmk_filter(p, r, Ls):
    mu, _, a, b, m, eta, lam = p[:7]
    lt = m + sum(p[7+2*i]*(L @ beta_w(p[8+2*i])) for i, L in enumerate(Ls))
    tau = np.exp(lt); x = (r-mu)**2/tau
    u = np.empty(len(r)); u[0] = 1.0; u[1:] = (1-a-b) + a*x[:-1]
    return tau*lfilter([1.0], [1.0, -b], u)
def gmk_nll(p, r, Ls):
    s2 = gmk_filter(p, r, Ls)
    if not np.all(np.isfinite(s2)) or np.any(s2 <= 0): return 1e10
    ll = SK.loglikelihood([p[5], p[6]], r-p[0], s2, individual=False)
    return -ll if np.isfinite(ll) else 1e10
def fit_gmk(r, Ls, x0):
    v = np.log(r.var())
    bnds = [(-1,1),(0,0),(1e-4,0.5),(0.3,0.999),(v-5,v+5),(2.1,100),(-0.9,0.9)] + [(-5,5),(1.0001,50)]*len(Ls)
    return minimize(gmk_nll, x0, args=(r, Ls), method='SLSQP', bounds=bnds,
                    constraints=[{'type':'ineq','fun':lambda p: 0.9999-p[2]-p[3]}], options={'maxiter':800,'ftol':1e-9})
def from_gm(x):      # one-driver fit_gm params -> gmk params with one driver
    return [x[0],0,x[2],x[3],x[4],x[7],x[8],x[5],x[6]]
def extend(p, th=0.0, w=3.0): return list(p)+[th, w]
def best_gmk(r, Ls, starts):
    best = None
    for x0 in starts:
        f = fit_gmk(r, Ls, x0)
        if best is None or f.fun < best.fun: best = f
    return best

import os, time, json
exec(open(os.environ['CS_WORKDIR']+'/.cache/gmk_lib.py').read())
OUTD = os.environ['CS_WORKDIR']+'/.cache/boot'; os.makedirs(OUTD, exist_ok=True)
def sim_gmk(p, Ls, T, rng):
    mu, _, a, b, m, eta, lam = p[:7]
    tau = np.exp(m + sum(p[7+2*i]*(L @ beta_w(p[8+2*i])) for i, L in enumerate(Ls))) if Ls else np.full(T, np.exp(m))
    z = SK.ppf(rng.uniform(1e-6, 1-1e-6, T), [eta, lam]); r = np.empty(T); g = 1.0
    for t in range(T):
        r[t] = mu + np.sqrt(tau[t]*g)*z[t]
        g = (1-a-b) + a*(r[t]-mu)**2/tau[t] + b*g
    return r
def fit_restricted(r, Lbase, x0s):
    return best_gmk(r, Lbase, x0s)
def fit_pair(r, Lbase, Lcpu, x0s):
    fr = fit_restricted(r, Lbase, x0s)
    st = [extend(list(fr.x), th, 3.0) for th in (0.0, 0.3, -0.3)]
    fu = best_gmk(r, Lbase+[Lcpu], st)
    return fr, fu, max(0.0, 2*(fr.fun - fu.fun))
def data_for(k):
    s = R[k].dropna(); r = s.values; d = s.index
    Lc = month_lags(d, cpu_z['cpu_index_narrow']); Lr = month_lags(d, rv_z); Lk = month_lags(d, cr_z)
    ok = ~np.isnan(Lc).any(1) & ~np.isnan(Lr).any(1) & ~np.isnan(Lk).any(1)
    return r[ok], Lc[ok], Lr[ok], Lk[ok]
def run_boot(k, B=499, seed=2026):
    t0 = time.time()
    r, Lc, Lr, Lk = data_for(k); T = len(r)
    g = fit_gm(r, None); x0 = from_gm(list(g.x))[:7]
    res = {}
    for name, Lbase in [('CPU vs GARCH', []), ('CPU | RateVol', [Lr]), ('CPU | Credit', [Lk])]:
        starts = [x0] if not Lbase else [extend(x0, th, 3.0) for th in (0.0, 0.3, -0.3)]
        fr, fu, LR = fit_pair(r, Lbase, Lc, starts)
        rng = np.random.default_rng(seed + hash(name) % 1000)
        LRb = []
        for b in range(B):
            rs = sim_gmk(list(fr.x), Lbase, T, rng)
            try:
                LRb.append(fit_pair(rs, Lbase, Lc, [list(fr.x)])[2])
            except Exception:
                continue
        LRb = np.array(LRb)
        res[name] = {'LR': LR, 'theta_cpu': float(fu.x[-2]), 'B': int(len(LRb)), 'p_boot': float((1 + (LRb >= LR).sum())/(len(LRb)+1)),
                     'p_chi2_2': float(chi2.sf(LR, 2)), 'p_chi2_1': float(chi2.sf(LR, 1)), 'boot_q90': float(np.quantile(LRb, .90)),
                     'boot_q95': float(np.quantile(LRb, .95)), 'boot_q99': float(np.quantile(LRb, .99))}
    json.dump(res, open(f'{OUTD}/{k}.json', 'w'))
    return k, round(time.time()-t0, 1), {n: (round(v['LR'], 2), round(v['p_boot'], 3)) for n, v in res.items()}
from scipy.stats import chi2
def run_boot_alone(k, B=499, seed=7):
    t0 = time.time()
    r, Lc, Lr, Lk = data_for(k); T = len(r)
    g = fit_gm(r, None); x0 = from_gm(list(g.x))[:7]
    res = {}
    for name, Ladd in [('RateVol vs GARCH', Lr), ('Credit vs GARCH', Lk)]:
        fr, fu, LR = fit_pair(r, [], Ladd, [x0])
        rng = np.random.default_rng(seed + hash(name) % 1000); LRb = []
        for b in range(B):
            rs = sim_gmk(list(fr.x), [], T, rng)
            try: LRb.append(fit_pair(rs, [], Ladd, [list(fr.x)])[2])
            except Exception: continue
        LRb = np.array(LRb)
        res[name] = {'LR': LR, 'theta': float(fu.x[-2]), 'B': int(len(LRb)), 'p_boot': float((1 + (LRb >= LR).sum())/(len(LRb)+1)),
                     'p_chi2_2': float(chi2.sf(LR, 2)), 'p_chi2_1': float(chi2.sf(LR, 1))}
    json.dump(res, open(f'{OUTD}/{k}_alone.json', 'w'))
    return k, round(time.time()-t0, 1), {n: (round(v['LR'], 2), round(v['p_boot'], 3)) for n, v in res.items()}


import os, sys
exec(open(os.environ['CS_WORKDIR']+'/.cache/lib.py').read())
from multiprocessing import Pool
ALPHAS = [0.01, 0.025, 0.05]
W, STEP = 1000, 20
CACHE = os.environ['CS_WORKDIR']+'/.cache/oos'
os.makedirs(CACHE, exist_ok=True)
def run_asset(k, W=W, STEP=STEP, tag=''):
    t0 = time.time()
    s_all = R[k].dropna(); r = s_all.values; d = s_all.index; T = len(r)
    Ls = {c: month_lags(d, cpu_z[c]) for c in ['cpu_index_narrow','cpnews_index_narrow','cpu_index_broad']}
    Xs = {c: month_lag1(d, cpu_z[c]) for c in ['cpu_index_narrow','cpnews_index_narrow']}
    start = max(W, int(np.argmax(~np.isnan(Ls['cpu_index_narrow']).any(1))) + W)
    out = {}  # (model, alpha) -> arrays VaR, ES
    models = ['GARCH','GJR','GM-CPU','GM-NEWS','GM-BROAD','FHS','FZ1F','FZ1F-CPU','FZ1F-NEWS']
    for m_ in models:
        for a in ALPHAS: out[(m_, a)] = [np.full(T, np.nan), np.full(T, np.nan)]
    params_log = []
    warm = {}
    for s in range(start, T, STEP):
        e_ = min(s+STEP, T); w = slice(s-W, s); wx = slice(s-W, e_)
        rw = r[w]
        # GARCH skew-t (GARCH-MIDAS with constant tau)
        g = fit_gm(rw, None, x0=warm.get('G')); warm['G'] = g.x
        s2 = gm_filter(g.x, r[wx], None); sig = np.sqrt(s2[W:]); mu = g.x[0]
        qe = skt_q_es(g.x[7], g.x[8], ALPHAS)
        for a in ALPHAS:
            out[('GARCH',a)][0][s:e_] = mu + sig*qe[a][0]; out[('GARCH',a)][1][s:e_] = mu + sig*qe[a][1]
        # FHS from GARCH standardized residuals
        z = (rw - mu)/np.sqrt(s2[:W])
        for a in ALPHAS:
            qz = np.quantile(z, a); ez = z[z<=qz].mean()
            out[('FHS',a)][0][s:e_] = mu + sig*qz; out[('FHS',a)][1][s:e_] = mu + sig*ez
        # GARCH-MIDAS variants
        for nm, c in [('GM-CPU','cpu_index_narrow'),('GM-NEWS','cpnews_index_narrow'),('GM-BROAD','cpu_index_broad')]:
            L = Ls[c]
            x0 = warm.get(nm)
            if x0 is None:
                x0 = list(g.x); x0[5] = 0.1; x0[6] = 3.0
            gm = fit_gm(rw, L[w], x0=x0)
            if gm.fun > g.fun + 1e-6:   # never worse than nested GARCH
                x0b = list(g.x); x0b[5]=0.0; x0b[6]=3.0; gm2 = fit_gm(rw, L[w], x0=x0b)
                if gm2.fun < gm.fun: gm = gm2
            warm[nm] = gm.x
            s2m = gm_filter(gm.x, r[wx], L[wx]); sg = np.sqrt(s2m[W:])
            qm = skt_q_es(gm.x[7], gm.x[8], ALPHAS)
            for a in ALPHAS:
                out[(nm,a)][0][s:e_] = gm.x[0] + sg*qm[a][0]; out[(nm,a)][1][s:e_] = gm.x[0] + sg*qm[a][1]
            params_log.append((k, s, nm, *gm.x))
        # GJR skew-t via arch
        try:
            am = arch_model(rw, mean='Constant', vol='GARCH', p=1, o=1, q=1, dist='skewt', rescale=False)
            rs = am.fit(disp='off', show_warning=False)
            fx = arch_model(r[wx], mean='Constant', vol='GARCH', p=1, o=1, q=1, dist='skewt', rescale=False).fix(rs.params)
            sgj = np.asarray(fx.conditional_volatility)[W:]
            qj = skt_q_es(rs.params['eta'], rs.params['lambda'], ALPHAS)
            for a in ALPHAS:
                out[('GJR',a)][0][s:e_] = rs.params['mu'] + sgj*qj[a][0]; out[('GJR',a)][1][s:e_] = rs.params['mu'] + sgj*qj[a][1]
        except Exception as ex:
            pass
        # Patton-Ziegel-Chen one-factor model, with and without climate variable
        for a in ALPHAS:
            qa = np.quantile(rw, a); ea = rw[rw<=qa].mean()
            for nm, c in [('FZ1F',None),('FZ1F-CPU','cpu_index_narrow'),('FZ1F-NEWS','cpnews_index_narrow')]:
                xx = Xs[c] if c else np.zeros(T)
                use = c is not None
                key = (nm, a)
                starts = [warm[key]] if key in warm else []
                base = warm.get(('FZ1F',a))
                if use and base is not None: starts.append(list(base)+[0.0])
                if not starts: starts = [[qa, ea, 0.95, 0.01] + ([0.0] if use else [])]
                f = fit_fz1f(rw, a, xx[w], use, starts)
                warm[key] = list(f.x)
                v, e = fz1f_path(r[wx], f.x[0], f.x[1], f.x[2], f.x[3], a, 0.0, xx[wx], f.x[4] if use else 0.0)
                out[key][0][s:e_] = v[W:]; out[key][1][s:e_] = e[W:]
                if use: params_log.append((k, s, nm+'_%g'%a, *f.x))
    res = {'k':k, 'dates':d, 'r':r, 'start':start, 'out':out, 'params':params_log}
    pickle.dump(res, open(f'{CACHE}/{k}{tag}.pkl','wb'))
    return k, T-start, round(time.time()-t0,1)
if __name__ == '__main__' or True:
    assets = sys.argv[1:] if len(sys.argv) > 1 else core

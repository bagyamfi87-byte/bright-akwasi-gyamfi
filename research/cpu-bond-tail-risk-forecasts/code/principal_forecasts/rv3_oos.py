import os, sys
exec(open(os.environ['CS_WORKDIR']+'/.cache/gmk_lib.py').read())
ALPHAS = [0.01, 0.025, 0.05]; W, STEP = 1000, 20
CACHE = os.environ['CS_WORKDIR']+'/.cache/oos'
def run_rv3(k):
    t0 = time.time()
    s_all = R[k].dropna(); r = s_all.values; d = s_all.index; T = len(r)
    Lc = month_lags(d, cpu_z['cpu_index_narrow']); Lr = month_lags(d, rv_z); Lk = month_lags(d, cr_z)
    ok = ~np.isnan(Lc).any(1) & ~np.isnan(Lr).any(1)
    start = max(W, int(np.argmax(ok)) + W)
    models = ['GM-RV-CREDIT', 'GM-RV-CREDIT-CPU']
    out = {(m, a): [np.full(T, np.nan), np.full(T, np.nan)] for m in models for a in ALPHAS}
    warm = {}
    for s in range(start, T, STEP):
        e_ = min(s+STEP, T); w = slice(s-W, s); wx = slice(s-W, e_); rw = r[w]
        g = fit_gm(rw, None, x0=warm.get('G')); warm['G'] = list(g.x)
        base = from_gm(list(g.x)); base[7] = 0.0; base[8] = 3.0
        st = [warm['2']] if '2' in warm else []
        st.append(extend(base))
        f2 = best_gmk(rw, [Lr[w], Lk[w]], st); warm['2'] = list(f2.x)
        st = [warm['3']] if '3' in warm else []
        st.append(extend(list(f2.x)))
        f3 = best_gmk(rw, [Lr[w], Lk[w], Lc[w]], st)
        x3 = list(f3.x) if f3.fun <= f2.fun + 1e-6 else extend(list(f2.x))   # never worse than nested
        warm['3'] = x3
        for nm, x, Ls in [('GM-RV-CREDIT', list(f2.x), [Lr, Lk]), ('GM-RV-CREDIT-CPU', x3, [Lr, Lk, Lc])]:
            s2 = gmk_filter(x, r[wx], [L[wx] for L in Ls]); sg = np.sqrt(s2[W:]); q = skt_q_es(x[5], x[6], ALPHAS)
            for a in ALPHAS:
                out[(nm, a)][0][s:e_] = x[0]+sg*q[a][0]; out[(nm, a)][1][s:e_] = x[0]+sg*q[a][1]
    pickle.dump({'k': k, 'dates': d, 'r': r, 'start': start, 'out': out}, open(f'{CACHE}/{k}_RV3.pkl', 'wb'))
    return k, T-start, round(time.time()-t0, 1)

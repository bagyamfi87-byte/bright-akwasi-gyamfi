import os, sys
exec(open(os.environ['CS_WORKDIR']+'/.cache/rv_lib.py').read())
ALPHAS = [0.01, 0.025, 0.05]; W, STEP = 1000, 20
CACHE = os.environ['CS_WORKDIR']+'/.cache/oos'
def run_rv(k):
    t0 = time.time()
    s_all = R[k].dropna(); r = s_all.values; d = s_all.index; T = len(r)
    Lc = month_lags(d, cpu_z['cpu_index_narrow']); Lr = month_lags(d, rv_z); Lk = month_lags(d, cr_z)
    ok = ~np.isnan(Lc).any(1) & ~np.isnan(Lr).any(1)
    start = max(W, int(np.argmax(ok)) + W)
    models = ['GM-RV', 'GM-RV-CPU', 'GM-CREDIT', 'GM-CREDIT-CPU']
    out = {(m, a): [np.full(T, np.nan), np.full(T, np.nan)] for m in models for a in ALPHAS}
    warm = {}
    for s in range(start, T, STEP):
        e_ = min(s+STEP, T); w = slice(s-W, s); wx = slice(s-W, e_); rw = r[w]
        g = fit_gm(rw, None, x0=warm.get('G')); warm['G'] = list(g.x)
        for nm, L2 in [('RV', Lr), ('CREDIT', Lk)]:
            # one-driver: macro only
            st = [warm[nm]] if nm in warm else []
            b0 = list(g.x); b0[5] = 0.0; b0[6] = 3.0; st.append(b0)
            gm = best_gm(rw, L2[w], st); warm[nm] = list(gm.x)
            s2 = gm_filter(gm.x, r[wx], L2[wx]); sg = np.sqrt(s2[W:]); q = skt_q_es(gm.x[7], gm.x[8], ALPHAS)
            for a in ALPHAS:
                out[('GM-'+nm, a)][0][s:e_] = gm.x[0]+sg*q[a][0]; out[('GM-'+nm, a)][1][s:e_] = gm.x[0]+sg*q[a][1]
            # two-driver: macro + CPU (macro is driver 2 so the nested start sets CPU to 0)
            key = nm+'-CPU'
            st = [warm[key]] if key in warm else []
            x = list(gm.x); st.append([x[0], 0, x[2], x[3], x[4], 0.0, 3.0, x[7], x[8], x[5], x[6]])
            g2 = best_gm2(rw, Lc[w], L2[w], st)
            if g2.fun > gm.fun + 1e-6:   # never worse than the nested one-driver model
                g2x = [x[0], 0, x[2], x[3], x[4], 0.0, 3.0, x[7], x[8], x[5], x[6]]
            else:
                g2x = list(g2.x)
            warm[key] = g2x
            s2 = gm2_filter(g2x, r[wx], Lc[wx], L2[wx]); sg = np.sqrt(s2[W:]); q = skt_q_es(g2x[7], g2x[8], ALPHAS)
            for a in ALPHAS:
                out[('GM-'+key, a)][0][s:e_] = g2x[0]+sg*q[a][0]; out[('GM-'+key, a)][1][s:e_] = g2x[0]+sg*q[a][1]
    pickle.dump({'k': k, 'dates': d, 'r': r, 'start': start, 'out': out}, open(f'{CACHE}/{k}_RV.pkl', 'wb'))
    return k, T-start, round(time.time()-t0, 1)

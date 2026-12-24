import pandas as pd, numpy as np, statsmodels.api as sm, statsmodels.formula.api as smf, os, json, pickle, warnings
from scipy import stats
from scipy.spatial import cKDTree
warnings.filterwarnings('ignore')
B = ''
os.makedirs(B + 'rev43/data', exist_ok=True); os.makedirs(B + 'rev43/figs', exist_ok=True)
P = pd.read_csv(B + 'rev39/data/nr_parcels_final_priority_all_maps.csv'); P = P[P.prio >= 0].copy()
P['high'] = P.prio.isin([1, 2, 3]).astype(int); P['zc'] = P.prio.map({1: 'H12', 2: 'H12', 3: 'H3', 4: 'L4', 0: 'L0'})
S0 = pd.read_csv(B + 'rev39/data/nr_residential_sales_with_priority_all_towns.csv', low_memory=False, parse_dates=['contract_date'])
S0 = S0.drop(columns=[c for c in ['unit'] if c in S0])
S0 = S0[(S0.contract_date >= '2019-01-01') & (S0.contract_date <= '2025-12-31')].copy()
S0['q'] = S0.contract_date.dt.to_period('Q')
# ---------- corrected reconciliation ----------
REC = pd.read_csv(B + 'rev42/data/buyback_reconciliation.csv')
REC['reg_loc'] = REC.address.str.split(',').str[-1].str.strip().str.upper()
REC['sale_loc'] = REC.locality.str.upper().str.strip()
def _base(s):
    for w in ['NORTH ', 'SOUTH ', 'EAST ', 'WEST ']: s = s.replace(w, '')
    return s
REC['locality_exact'] = REC.reg_loc == REC.sale_loc
REC['locality_variant_only'] = (~REC.locality_exact) & (REC.reg_loc.map(_base) == REC.sale_loc.map(_base))
REC['wrong_town'] = ~(REC.locality_exact | REC.locality_variant_only)
REC = REC.sort_values('in_estimation_sample', ascending=False).drop_duplicates('dealing_no').copy()
REC['grade'] = REC.match_confidence.str[0]
REC['valid_match'] = ~REC.wrong_town
REC['strict_match'] = REC.valid_match & REC.locality_exact & (REC.grade == 'A')
key = lambda d: list(zip(d.dealing_no.astype(str), d.price))
v96 = set(key(REC[REC.valid_match & REC.in_estimation_sample]))
v74 = set(key(REC[REC.strict_match & REC.in_estimation_sample]))
S0['cb96'] = [k in v96 for k in key(S0)]; S0['cb74'] = [k in v74 for k in key(S0)]
WRONG = set(REC[REC.wrong_town].dealing_no.astype(str))
# ---------- distance to opposite-status parcel and boundary segments ----------
P['dbound'] = np.nan; P['segx'] = np.nan; P['segy'] = np.nan
for t, d in P.groupby('town'):
    for h in [0, 1]:
        a = d[d.high == h]; b = d[d.high != h]
        if len(b) == 0: continue
        dist, idx = cKDTree(b[['E', 'N']].values).query(a[['E', 'N']].values)
        mid = (a[['E', 'N']].values + b[['E', 'N']].values[idx]) / 2
        P.loc[a.index, 'dbound'] = dist; P.loc[a.index, 'segx'] = mid[:, 0]; P.loc[a.index, 'segy'] = mid[:, 1]
P['seg'] = P.town + '_' + (P.segx // 500).astype('Int64').astype(str) + '_' + (P.segy // 500).astype('Int64').astype(str)
qs = pd.period_range('2019Q1', '2025Q4', freq='Q'); Q0 = pd.Period('2022Q1', 'Q')
def periods(d):
    d['pF'] = ((d.et >= 0) & (d.et <= 3)).astype(int); d['pO'] = ((d.et >= 4) & (d.et <= 5)).astype(int); d['pC'] = (d.et >= 6).astype(int)
    d['per'] = np.select([d.pF == 1, d.pO == 1, d.pC == 1], ['F', 'O', 'C'], 'pre')
    d['h12'] = d.prio.isin([1, 2]).astype(int); d['h3'] = (d.prio == 3).astype(int)
    for p_ in ['F', 'O', 'C']:
        d['h' + p_] = d.high * d['p' + p_]; d['h12' + p_] = d.h12 * d['p' + p_]; d['h3' + p_] = d.h3 * d['p' + p_]
    return d
def mkunits(Psub, g=1000, unit='grid', minp=10):
    Psub = Psub.copy()
    if unit == 'grid':
        Psub['unit'] = Psub.town + '_' + Psub.zc + '_' + (Psub.E // g).astype(int).astype(str) + '_' + (Psub.N // g).astype(int).astype(str)
    else:  # boundary segment x side
        Psub['unit'] = Psub.seg + '_' + Psub.high.astype(str)
    Psub['blk'] = Psub.town + '_' + (Psub.E // 5000).astype(int).astype(str) + '_' + (Psub.N // 5000).astype(int).astype(str)
    U = Psub.groupby('unit').agg(parcels=('cadid', 'size'), town=('town', 'first'), high=('high', 'first'), prio=('prio', 'max'), blk=('blk', 'first'), seg=('seg', 'first')).reset_index()
    return Psub, U[U.parcels >= minp].copy()
def panel(sales, UU):
    c = sales.groupby(['unit', 'q']).size().rename('n')
    idx = pd.MultiIndex.from_product([UU.unit, qs], names=['unit', 'q'])
    d = c.reindex(idx, fill_value=0).reset_index().merge(UU, on='unit')
    d['tq'] = d.town + '_' + d.q.astype(str); d['et'] = [(x - Q0).n for x in d.q]
    d = periods(d); d['segper'] = d.seg + '_' + d.per
    return d
def build(Psub, g=1000, unit='grid', minp=10, sales=None):
    Pu, UU = mkunits(Psub, g, unit, minp)
    s = (S0 if sales is None else sales).merge(Pu[['cadid', 'unit']], on='cadid')
    sp = s.merge(UU[['unit', 'high', 'prio', 'parcels', 'blk', 'seg']].rename(columns={'prio': 'uprio'}), on='unit').copy()
    sp['lp'] = np.log(sp.price); sp['half'] = sp.contract_date.dt.year.astype(str) + 'H' + np.where(sp.contract_date.dt.month <= 6, '1', '2')
    sp['th'] = sp.town + '_' + sp.half; sp['et'] = [(x - Q0).n for x in sp.q]; sp['prio'] = sp.uprio
    sp = periods(sp); sp['segper'] = sp.seg + '_' + sp.per
    return s, UU, sp
def ppml(d, xs, cl='unit', extra=''):
    d = d[d.groupby('unit').n.transform('sum') > 0]; d = d[d.groupby('tq').n.transform('sum') > 0]
    m = smf.glm('n~' + '+'.join(xs) + '+C(unit)+C(tq)' + extra, d, family=sm.families.Poisson(), offset=np.log(d.parcels)).fit(cov_type='cluster', cov_kwds={'groups': pd.factorize(d[cl])[0]})
    V = m.cov_params().loc[xs, xs].values
    return dict(b=m.params[xs].values, se=m.bse[xs].values, p=m.pvalues[xs].values, n=int(m.nobs), G=d.unit.nunique(), Gh=d[d.high == 1].unit.nunique(), xs=xs, V=V, ncl=d[cl].nunique()), m, d
def demean(df, cols, fes, it=1000, tol=1e-10):
    X = df[cols].astype(float).values.copy(); g = [pd.factorize(df[f])[0] for f in fes]
    for _ in range(it):
        old = X.copy()
        for gi in g:
            s = np.zeros((gi.max() + 1, X.shape[1])); np.add.at(s, gi, X); X -= (s / np.bincount(gi)[:, None])[gi]
        if np.abs(X - old).max() < tol: break
    return X
def feols(df, xs, fes=('unit', 'th'), cl='unit', y='lp', ret=False):
    df = df.copy()
    if 'property_id' in fes: df = df[df.groupby('property_id')[y].transform('size') > 1]
    Z = demean(df, [y] + xs, list(fes)); yv, X = Z[:, 0], Z[:, 1:]
    XtX = np.linalg.inv(X.T @ X); b = XtX @ X.T @ yv; e = yv - X @ b
    gi = pd.factorize(df[cl])[0]; G = gi.max() + 1; n = len(df); k = len(xs) + sum(df[f].nunique() for f in fes)
    sc = np.zeros((G, len(xs))); np.add.at(sc, gi, X * e[:, None]); V = XtX @ (sc.T @ sc) @ XtX * (G / (G - 1)) * ((n - 1) / max(n - k, 1))
    se = np.sqrt(np.diag(V)); p = 2 * stats.t.sf(abs(b / se), G - 1)
    out = dict(b=b, se=se, p=p, n=n, G=df.unit.nunique() if 'unit' in df else 0, Gh=df[df.high == 1].unit.nunique() if 'unit' in df else 0, xs=xs, V=V, ncl=G)
    if ret: out.update(Z=Z, gi=gi)
    return out
X3 = ['hF', 'hO', 'hC']; XZ = ['h12F', 'h12O', 'h12C', 'h3F', 'h3O', 'h3C']
def strip(r): return {k: v for k, v in r.items() if k not in ('Z', 'gi')}

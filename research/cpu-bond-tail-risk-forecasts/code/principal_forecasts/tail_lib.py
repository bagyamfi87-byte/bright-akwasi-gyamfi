import os
exec(open(os.environ['CS_WORKDIR']+'/.cache/rv_lib.py').read())
from statsmodels.regression.quantile_regression import QuantReg
# monthly controls exactly as in Table 3C (controls_monthly.csv holds the z-scored values)
Mz = pd.read_csv('controls_monthly.csv', index_col=0); Mz.index = pd.PeriodIndex(Mz.index, freq='M')
CTRL = ['rate10', 'slope', 'ratevol', 'credit', 'usd', 'eur']
TAUS = [0.01, 0.025, 0.05]
vix = R['VIX'].dropna()
def panel_c(k):
    s = R[k].dropna(); df = pd.DataFrame({'r': s}); df['z'] = df['r']/df['r'].std()
    df['cpu'] = month_lag1(df.index, cpu_z['cpu_index_narrow']); df['news'] = month_lag1(df.index, cpu_z['cpnews_index_narrow'])
    for c in CTRL: df[c] = month_lag1(df.index, Mz[c])
    lv = np.log(vix).shift(1).reindex(df.index, method='ffill'); df['lvix'] = (lv-lv.mean())/lv.std()
    df['rlag'] = df['z'].shift(1); df['month'] = df.index.to_period('M').astype(str)
    return df.dropna()
SPEC_COLS = {'S0': ['cpu', 'lvix', 'rlag'],
             'S1': ['cpu', 'lvix', 'rlag', 'rate10', 'slope', 'ratevol'],
             'S2': ['cpu', 'lvix', 'rlag', 'credit'],
             'S4': ['cpu', 'lvix', 'rlag'] + CTRL}
def qr_beta(y, X, tau):
    return QuantReg(y, X).fit(q=tau, max_iter=5000).params[1]   # column 1 = cpu (column 0 = constant)
def design(df, cols): return np.column_stack([np.ones(len(df))] + [df[c].values for c in cols])

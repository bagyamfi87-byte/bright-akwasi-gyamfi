"""Prepare the inputs that this repository does not redistribute.
Writes ETF returns (Yahoo Finance) and the Baa spread (FRED) to code/refit_and_penalized/data/.
Add the licensed green index returns yourself as column GB. Provider revisions can change historical values."""
import shutil,numpy as np,pandas as pd,yfinance as yf
from pathlib import Path
H=Path(__file__).resolve().parent;O=H/'code/refit_and_penalized/data';O.mkdir(parents=True,exist_ok=True)
s={}
for k in ('BWX','BNDX','AGG'):
    x=yf.download(k,start='2013-12-31',end='2026-05-09',auto_adjust=True,progress=False)['Close'].squeeze().dropna();s[k]=100*np.log(x).diff()
r=pd.DataFrame(s).dropna(how='all');r.index=pd.to_datetime(r.index).tz_localize(None);r.index.name='date';r.insert(0,'GB',np.nan);r.to_csv(O/'returns.csv',date_format='%Y-%m-%d')
pd.read_csv('https://fred.stlouisfed.org/graph/fredgraph.csv?id=BAA10Y&cosd=2013-01-02&coed=2026-05-08').to_csv(O/'BAA10Y.csv',index=False)
for f in ('cpu_monthly.csv','DGS10.csv'): shutil.copy(H/'data'/f,O/f)
print('Saved to',O,'- fill column GB in returns.csv with licensed Bloomberg data.')

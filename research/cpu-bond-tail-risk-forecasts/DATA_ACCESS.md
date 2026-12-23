# Data sources, terms and access

Sample period: 2 January 2014 to 8 May 2026.

| Input | Source | In this folder | Access |
|---|---|---|---|
| Bloomberg MSCI Global Green Bond Index (GBGLTRUU) | Bloomberg | No, licensed | Bloomberg license |
| ICE Global Carbon Futures Index | Bloomberg | No, licensed | Bloomberg license |
| BWX, BNDX, AGG; ICLN, QCLN, TAN, LIT | Yahoo Finance and Bloomberg | No prices or returns | `download_inputs.py` for BWX, BNDX and AGG |
| Cboe Volatility Index (VIX) | Cboe | No | Cboe or a data provider |
| Baa corporate spread (BAA10Y) | Moody's via FRED | No, copyrighted by Moody's | https://fred.stlouisfed.org/series/BAA10Y |
| Treasury yields (DGS10, DGS2) | Federal Reserve Board via FRED | Yes | https://fred.stlouisfed.org |
| Broad dollar index (DTWEXBGS), dollar price of the euro (DEXUSEU) | Federal Reserve Board via FRED | Yes | https://fred.stlouisfed.org |
| US climate policy uncertainty, narrow and broad, and climate-policy news | Gavriilidis, Känzig, Raghavan and Stock (2026) | Yes, `cpu_monthly.csv` | https://www.policyuncertainty.com/climate_uncertainty.html |
| Alternative US index | Basaglia et al. (2025) | No | https://policyuncertainty.com/media/cpu_base_pos_neg_all_countries_monthly.csv |

`cpu_monthly.csv` is an extract of the authors' data under the Creative Commons Attribution 4.0 International License (http://creativecommons.org/licenses/by/4.0/). Column names were changed and the values were not. Please cite the original authors.

The files `daily_losses_etf_*.csv.gz` contain model scores (FZ0 losses), not prices or returns. Daily losses for the green index are withheld because they derive from licensed Bloomberg data. The green index appears only as aggregate results.

Original providers keep all rights to their series. Nothing here grants permission to redistribute third-party data.

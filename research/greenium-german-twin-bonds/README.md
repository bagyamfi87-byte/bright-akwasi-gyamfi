# Does the Greenium Buy Downside Protection?
## Climate-Policy Uncertainty and German Sovereign Twin Bonds

[Download the replication ZIP](Greenium_Replication.zip?raw=true) and extract it. From the extracted folder, use Python 3.12 and run

```bash
python run_all.py
```

Open **output/index.html**. The report covers 4 main tables, Tables A1–A14 and B1–B14, and Figures 1, A1 and B1–B5. See output/checks.csv for numerical comparisons and output/estimates for unrounded results. The program checks SHA-256 input hashes and overwrites its own output files. If a dependency is missing, it creates a project-local virtual environment and installs requirements from PyPI. An existing environment with the dependencies works offline.

### Scope
* The scripts in twins/ estimate the nine-pair models, including the August 2053 twins. The May 2041 pair enters the source files only. The main panel has 7,650 observations, 365 pair-months and 64 outcome months. Lagged return models use 7,641 pair-days. A positive yield spread is conventional minus green. A positive stress payoff is green minus conventional.
* The runner recomputes the matched-bond analysis, the omission tests, the paired stress and power calculations, Figure 1 and Figure A1. It retains the historical eight-pair bootstrap margin and the older A9 comparison from saved results. The key for each numbered table is in the sources dictionary in run_all.py. A colon marks a historical result file.
* The report exports the published table panels from exhibits/reference_tables.json alongside fresh estimates or archived CSVs. Reference panels preserve the manuscript labels, rounding and significance marks. They do not update automatically if the input sample changes. Tables 1 and B12 include definitions. The numerical checks cover selected fields, not every cell.
* Part B uses archived model results and original figure files. The public command does not refit the rolling portfolio models or redraw B1–B5. portfolio/analysis contains the original model scripts. portfolio/historical_code.ipynb preserves the original code cells and their order with outputs removed. It includes exploratory steps and original workspace paths. It is a research record, not the one-command entry point. Original file numbers predate the final appendix. See portfolio/legacy_formatting for earlier presentation code.
* For an independent portfolio refit, obtain licensed historical returns and the original controls described in Appendix Table B12. The original workflow uses CS_WORKDIR/.cache for helpers, FRED series and forecasts. See portfolio/environment.lock.json for historical dependencies. Separate historical estimates can vary with solver versions, particularly extreme quantiles. Only the public command is intended for standalone execution.

### Sources and attribution
* Deutsche Bundesbank, [prices and yields of listed Federal securities](https://www.bundesbank.de/en/statistics/money-and-capital-markets/interest-rates-and-yields/prices-and-yields-of-listed-federal-securities). The files sources.csv, source_workbooks.csv and source_date_notes.csv document workbook provenance. The processed twin panel and new_pair_daily.csv are the analysis inputs.
* [Basaglia et al., multi-country CPU](https://policyuncertainty.com/media/cpu_base_pos_neg_all_countries_monthly.csv), Germany and US. Gavriilidis et al., [US climate policy uncertainty](https://www.policyuncertainty.com/climate_uncertainty.html). National log indices use the standardization periods in the manuscript.
* [ECB Data Portal](https://data.ecb.europa.eu/), EMMS SDFR and SOIS for German collateral. [FRED](https://fred.stlouisfed.org/) controls include DGS10, DGS2, BAA10Y, DTWEXBGS and DEXUSEU. The VIX control uses the lagged standardized log value. The source index belongs to Cboe.
* Ardia, Bluteau, Boudt and Inghelbrecht (2023), Management Science, doi:10.1287/mnsc.2022.4636. [Sentometrics Research](https://sentometrics-research.com/download/mccc/), monthly Aggregate MCCC, standardized for the regression window. Academic research use only.
* Original providers retain rights to their series. The public archive omits raw Bloomberg files, portfolio returns and private forecast caches. No permission to redistribute third-party data is implied.

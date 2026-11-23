# When Oil Supply News Meets the Futures Curve

Replication materials for *When Oil Supply News Meets the Futures Curve: Preregistered Evidence on State-Dependent Price Transmission*.

**Publication status:** The README has been published here, but the complete 49-file replication package has **not yet been uploaded to this GitHub directory**. Do not cite this directory as a publicly available dataset until the package is uploaded.

## Study

470 monthly observations, February 1985–March 2024. The preregistered primary hypothesis tests whether stronger backwardation amplifies the six-month real oil-price response to adverse oil-supply news. The positive-direction hypothesis was unsupported (one-sided p = 0.951). The negative three-month interaction is a designated secondary result (BH-adjusted q = 0.022). Remaining sensitivity and rolling-contract tests are exploratory.

Preregistration: https://osf.io/w7hp5/ . The OSF protocol did not archive frozen executable code.

## Replication package

Once uploaded, this directory should contain:
- `data/`: published Känzig shock/macro inputs and EIA WTI C1/C4 futures history.
- `code/`: estimation, tables and figures, exploratory tests, validation.
- `outputs/`: 470-month CSV/XLSX master, Tables 1–8, Figures 1–6, and validation report.
- `documentation/`: reference outputs and audits.
- `run_all.py`, `RUN_ALL.bat`, `requirements.txt`: one-run workflow.

On Windows, run `RUN_ALL.bat` after installing Python 3. On Mac/Linux, install the packages in `requirements.txt` and run `python3 run_all.py`. The provided validation log reports 12 successful manuscript checks; users should rerun validation on their own machines.

## Sources and limitations

- Känzig (2021), original shock/macro replication data: https://github.com/dkaenzig/oilsupplynews (https://doi.org/10.1257/aer.20190964)
- U.S. EIA WTI daily futures settlements: https://www.eia.gov/dnav/pet/pet_pri_fut_s1_d.htm

The study reuses, rather than reidentifies, published oil-supply-news shocks. Rolling C1/C4 futures are not fixed-delivery returns. Physical storage and risk-premium mechanisms are not uniquely identified. Original supplier licensing and attribution remain applicable.

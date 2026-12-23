# When Does Climate Policy Uncertainty Improve Bond Tail-Risk Forecasts? The Role of Interest Rates and Credit Spreads

Data, code and results for the submitted manuscript (December 2026). Author: Bright Akwasi Gyamfi, Multimedia University.

This folder is separate from the German twin-bond paper in `research/greenium-german-twin-bonds`.

> **Blind review:** this repository identifies the author. Do not link to it from an anonymized manuscript.

## Quick check (public files only)

```bash
pip install numpy pandas scipy
python verify_public.py
```

The script recomputes the paired contrast (Equation 10a), its HAC standard error and its p-value for BWX, BNDX and AGG under the principal, refitted and penalized forecasts. It checks them against the reported results.

## Contents

| Folder or file | Content |
|---|---|
| `data/` | Shareable inputs, and daily forecast losses for the three exchange-traded funds |
| `code/refit_and_penalized/` | Complete refit, CPU transformations, penalized forecasts and related tests |
| `code/principal_forecasts/` | Original scripts for the twelve joint VaR and ES models and their evaluation |
| `code/quantile_and_evaluation/` | Original scripts for quantile regressions, incremental gains, state tests, calibration and portfolio returns |
| `code/h2_tests/` | Original scripts for the H2 tests and the annual decomposition |
| `results/` | Unrounded results, including the green index in aggregate form |
| `DATA_ACCESS.md` | Source, terms and access route for every input |
| `DATA_AVAILABILITY.md` | Statements for the manuscript |

## Where the results come from

| Exhibit | Results | Code |
|---|---|---|
| Table 9 | `principal/gains.csv` | `quantile_and_evaluation/extra.py` |
| Table 10, Panel A; Table A15 | `principal/h2_principal.csv` | `h2_tests/`, `verify_public.py` |
| Table 10, Panel B; Tables A20 to A22 | `refit/` | `refit_and_penalized/1_refit.py`, `4_analysis.py` |
| Table 10, Panels C and D; Tables A23 to A26 | `penalized/` | `refit_and_penalized/2_penalized_main.py`, `3_penalized_rules.py`, `4_analysis.py` |
| Table 11 | `principal/state.csv` | `quantile_and_evaluation/extra.py` |
| Table 12, Table A7 | `principal/strategy.csv`, `tolerance.csv` | `quantile_and_evaluation/extra.py`, `econ.py` |
| Tables 4 and A8 | `principal/slopes.csv`, `contrasts.csv` | `quantile_and_evaluation/refit.py` |
| Table A6 | `principal/timing.csv`, `joint.csv` | `quantile_and_evaluation/timing.py`, `joint.py` |
| Tables A17 to A19 | `principal/annual_contrast.csv`, `components.csv`, `rate_increase_periods_agg.csv` | Computed from the daily losses |

Portfolio codes: GB green index, BWX, BNDX, AGG. Loss columns: `credit`, `credit_cpu`, `rates_credit`, `rates_credit_cpu`. A lower FZ0 loss is better.

## Re-estimate the refit and the penalized forecasts

Requires Linux or macOS, Python 3.12 or later, a C compiler and a Bloomberg license for the green index.

```bash
pip install -r requirements.txt
python download_inputs.py            # then fill column GB in returns.csv
cd code/refit_and_penalized
gcc -O3 -march=native -shared -fPIC gm.c -o gm.so -lm
python 1_refit.py A 2026 20          # sequential quadratic programming, all CPU series
python 1_refit.py B 777 20           # quasi-Newton, CPU level
python 2_penalized_main.py A 2027 5  # main penalized design
python 3_penalized_rules.py A 99 6   # fits for the alternative rules
python 4_analysis.py                 # writes CSV files to output/
```

The arguments are the optimizer, the random seed and the number of starting points. To estimate the funds without Bloomberg data, add `BWX BNDX AGG` to the first four commands. `4_analysis.py` needs all four portfolios.

## Known limits

- **No end-to-end run from public files.** Licensed inputs are excluded, so the green index cannot be re-estimated here.
- **Original scripts are a research record.** The scripts in `principal_forecasts/`, `quantile_and_evaluation/` and `h2_tests/` keep their original paths and expect a private working directory. They do not run as they stand.
- **Paired bootstrap.** `quantile_and_evaluation/refit.py` is an earlier version with 499 draws. The manuscript reports 4,999 draws in Tables 5, A11 and A12. `paired_point_estimates.csv` therefore holds point estimates only.
- **Simulation.** The code for the 499-path simulation in Table A13 is not included.
- **Main H2 bootstrap.** `h2_tests/run_h2.py` uses 4,999 draws. The reported probabilities in `h2_principal.csv` use 99,999 draws.
- `download_inputs.py` depends on Yahoo Finance and FRED, which can revise or withdraw data.
- Small numerical differences can arise across library versions and processors.

# Buying Back the Floodplain — replication package

Data and code for **"Buying Back the Floodplain: Public Acquisitions and the Informational Content of Housing Turnover"**.

The package reproduces every estimate, table input and figure in the main manuscript and the Online Appendix from public data.

## Contents

| Path | What it holds |
|---|---|
| `replicate_buyback_floodplain.py` | **Single script** that runs the whole analysis, in order, from `data/inputs/` and writes everything to `output/` |
| `code/steps/` | The same analysis as numbered step files (`01_…` to `NN_…`), in run order, for reading or running one step at a time |
| `code/common.py` | Shared sample construction: parcels, grid cells, boundary segments, matched acquisitions |
| `code/figure_helpers.py` | Plain-matplotlib figure styling used by the plotting steps |
| `data/inputs/` | Analysis-ready data (see *Data* below) |
| `Supplementary_File_1_Buyback_Reconciliation.xlsx` | Matched Homes Reuse Program addresses and the matching audit (identifiers, dates, price, method, locality check, grade, flags) |
| `requirements.txt` | Python package versions used |
| `check_results.py` | Compares key replicated numbers with the values reported in the manuscript |
| `DATA_AVAILABILITY.md` | Data availability statement for the article |

## How to run

```bash
pip install -r requirements.txt
python replicate_buyback_floodplain.py            # full run, including the R/HonestDiD steps
RUN_R=0 python replicate_buyback_floodplain.py    # skips R; stops at the first step that needs HonestDiD output
RSCRIPT=/path/to/Rscript python replicate_buyback_floodplain.py   # if Rscript is not on your PATH
```

The script copies `data/inputs/` into `output/`, runs each step, and prints the time taken. A full run takes about 35 minutes on one CPU core, about 18 of them in the two HonestDiD steps. When it finishes, run `python check_results.py`: it compares 17 key numbers with the values reported in the paper and prints OK or CHECK for each.

**R requirements.** The sensitivity analysis uses R 4.5 and the HonestDiD package, version 0.2.8, installed from GitHub:

```r
install.packages("remotes")
remotes::install_github("cran/TruncatedNormal@2.3")   # TruncatedNormal 2.3, required by HonestDiD 0.2.8
remotes::install_github("asheshrambachan/HonestDiD")
```

Fixed random seeds are set in every bootstrap and simulation step, so reruns reproduce the reported numbers.

## Where the paper's results are written

| Manuscript item | Output file(s) in `output/` |
|---|---|
| Figure 1 (study area) | `rev41/figs/Figure2_study_area_priority_zones.png` |
| Figure 2 (raw trends) | `rev41/figs/Figure3_raw_trends.png` |
| Figure 3 (event study) | `Figure3_event_study.png`; coefficients in `rev41/data/event_study_turnover_price.csv` |
| Figure 4, Table S7 (HonestDiD) | `rev47/figs/Figure8_honestdid.png`; `rev47/data/honestdid_*.csv` |
| Figure 5, Table 3 (boundary design) | `rev45/figs/Figure6_boundary_design.png`; `rev43/data/res_*.pkl`, `rev43/data/tables_v3.json` |
| Figure 6, Table 4 (bounds) | `Figure6_bounds_frontier.png`; `rev47/data/yellow_part1.pkl`, `rev47/data/final_bounds.pkl` |
| Table 1 (descriptives) | `rev39/data/nr_turnover_price_pooled_by_zone_period.csv`, printed by step `c213` |
| Table 2 (baseline) | `rev43/data/res_a.pkl`, `rev43/data/tables_v3.json` |
| Tables S2–S5 (robustness, boundary checks) | `rev43/data/res_*.pkl` |
| Table S6, Figure S2 (Lismore price signature) | `rev43/data/res_mix.pkl`, `rev43/figs/Figure6_buyback_mixture.png` |
| Table S8 (register selection) | `rev46/data/selection.pkl` |
| Table S9 (flood exposure) | `rev47/data/exposure_desc.pkl`, `rev47/data/exposure_models.pkl` |
| Table S10, Tables D1–D3 (resale) | `rev47/data/yellow_resale.pkl` |
| Table S11 (spillovers) | `rev47/data/spillover.pkl` |
| Appendix C (frontier, PPML simulation, matching scenarios, bootstrap) | `rev47/data/ppml_sim.pkl`, `rev47/data/final_bounds.pkl`, `rev47/figs/FigureOA1_ppml_simulation.png` |
| Appendix G (map diagnostics, boundary robustness) | `rev47/data/appG.pkl` |

The `revNN` folder names are kept from the working project so that every step reads and writes the same paths as in the original analysis.

## Data

All inputs are public. The files in `data/inputs/` are the analysis-ready versions used by the code:

| File | Content | Source and licence |
|---|---|---|
| `rev39/data/nr_parcels_final_priority_all_maps.csv` | 37,674 cadastral lots with centroid coordinates and the Resilient Homes priority read from each georeferenced map | NSW Spatial Services cadastre (Land Parcel and Property Theme, Lot layer), CC BY; priority maps published by the Northern Rivers Reconstruction Corporation, 19 June 2023 |
| `rev39/data/nr_residential_sales_with_priority_all_towns.csv` | Residential sales ≥ A$50,000 linked to a lot, one record per property and contract date | NSW Valuer General, Bulk Property Sales Information (weekly files to 22 December 2025), CC BY |
| `rev7/data/au_nsw_vg_sales_northern_rivers.csv` | All Valuer General sales records for the study postcodes, used to find each property's next sale | NSW Valuer General, CC BY |
| `rev8/data/*.csv` | Lismore lot elevations (5 m DEM at the centroid) and the mapped 2022 flood extents | NSW Spatial Services, CC BY |
| `rev36/data/*.csv`, `rev37/data/*.csv` | Homes Reuse Program addresses and the Lismore sales file used for the price-signature analysis | NSW Reconstruction Authority, Homes Reuse Program (public list); NSW Valuer General |
| `rev42/data/buyback_reconciliation.csv` | Matched-address reconciliation (also provided as Supplementary File 1) | Derived by the author |
| `rev39/data/nr_turnover_price_pooled_by_zone_period.csv` | Turnover and median price by zone and period (Table 1, Panel B), summarised from the sales and parcel files | Derived |
| `rev39/data/map_georeferencing_diagnostics.csv` | Georeferencing diagnostics for each priority map (Table G1) | Derived |

The personal-name field (`property_name`) of the Valuer General records is removed from the shared files; no step uses it. Addresses are retained because the Valuer General publishes them under its open licence and the matching to the Homes Reuse list depends on them.

**Not included.** The georeferencing of the priority-map PDFs (classifying each lot from the map raster) was carried out before this pipeline; its method, diagnostics and validation are documented in Online Appendix G, and its result is the priority classification in the parcel file. The priority-map PDFs themselves are available from the NSW Reconstruction Authority's prioritisation-mapping page.

## Software

Python 3.13 with pandas 3.0, NumPy 2.5, statsmodels 0.15, SciPy 1.18 and matplotlib; R 4.5 with HonestDiD 0.2.8.

## Licence

Code: MIT licence. Data: the original licences of the public sources apply (Creative Commons Attribution for NSW Valuer General and NSW Spatial Services data); please cite the sources listed above.

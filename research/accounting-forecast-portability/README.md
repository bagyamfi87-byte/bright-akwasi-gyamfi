# Accounting Measurement Comparability and Forecast Portability

**Research-code companion** for *Accounting Measurement Comparability and Forecast Portability: Evidence from Matched Compustat and SEC Filings* (2026).

**Repository status:** public source code, aggregate results, and instructions only. **No proprietary Compustat or observation-level SEC–Compustat matched data are deposited here.** This folder sits in the author's academic-website repository; it does not modify the website.

## Reproduce the empirical analysis

1. Download the author's **private research archive** through an authorized data-sharing arrangement. Do not use the publicly accessible repository as a source of restricted Compustat records.
2. Extract the archive, preserving its `source_inputs/`, `source_extracts/` and `code/` directories. These directories contain data that are not supplied here.
3. From the extracted archive root, install Python requirements: `py -3 -m pip install -r requirements.txt` (Windows), or `python3 -m pip install -r requirements.txt` (macOS/Linux).
4. **One-command run:** `py -3 run_all.py` (Windows); `python3 run_all.py` (macOS/Linux).

The runner executes `code/build_four_models.py`, `code/add_robustness.py`, and `code/bootstrap_feature_analyses.py`. The supplied model-level replication inputs are the reconstructed candidate training and SEC evaluation files plus the historical accounting extract used to recover the alternative training label.

## Intended benchmark

- Historical matched common training sample: 5,349 firm-years (2009–2013).
- Common SEC evaluation sample: 19,966 firm-years (2016–2024), 3,883 companies.
- Four ridge models (penalty λ = 20); one-variable source substitution; OLS and ridge-penalty sensitivity.
- 3,000 evaluation-firm clustered bootstrap resamples; fitted model coefficients held fixed.

## Key limitations

This is **model-level** replication from reconstructed inputs, not a complete original SEC-filing acquisition or point-in-time Compustat vintage pipeline. The research design is retrospective; the evaluation period informed earlier specification search. The reported bootstrap intervals do not include estimation or specification-selection uncertainty. Source files must be obtained under the holder's data-access rights; publishing or redistributing derivative Compustat records may violate licensing restrictions.

## Contents

- `run_all.py` – portable one-command coordinator.
- `code/` – three analysis scripts (four-model accuracy and clustered inference, robustness, and feature-level intervals).
- `requirements.txt` – Python dependencies.
- `results/` – selected **aggregate** outputs only; no observation-level predictions.
- `DATA_ACCESS.md` – controlled-access instructions.

## Suggested citation

Gyamfi, B. A. (2026). *Accounting Measurement Comparability and Forecast Portability: Research Code and Aggregate Replication Outputs*. GitHub. https://github.com/bagyamfi87-byte/bright-akwasi-gyamfi/tree/main/research/accounting-forecast-portability

This code deposit should not be described as an open-data or end-to-end raw-data replication archive.

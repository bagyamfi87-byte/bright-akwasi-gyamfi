# Tables 6–8 — executable estimator and limits

The `estimate_tables_6_8.py` file is an **executable, prospective reconstruction of manuscript model descriptions**, not the original final-analysis script. The original EDINET-linked 1,476-issuer panel was not in the available V8–V10 empirical workbook. **Exact published estimates have not been reproduced.**

## Local input schema (one row per eligible non-grace Prime issuer)

Required CSV columns:
`code,sector,fo_2023_pp,mcap_2023_jpy_mn,mat_2023,mat_2024,mat_2025,earn_2024,earn_2025`.

Status encoding `U` = Unavailable, `P` = Partially available, `A` = Available, blank = genuinely missing. Foreign ownership is percentage points (0–100), using eligible as-filed ownership information by December 2023; capitalization is December 2023 JPY million. File must be vetted for actual Prime non-grace sample eligibility, EDINET accession match, filing chronology and market-cap source.

## Computations

- Table 6: linear-probability foreign-ownership slopes for baseline 2023 material-fact any-English reporting and 2025 Available among 2024 nonreporting firms who began reporting in 2025; HC3 robust standard errors; log(1+market cap) and sector indicators.
- Table 7: early adoption among 2023 U firms, 2025 upgrade among 2024 P firms; pooled stacked model with flow-specific intercept, cap and sector controls; two pooled slope weighting approaches; firm-level joint bootstrap from full issuer roster, default 5,000 fixed-seed replications; bootstrap-normal p-values and percentile CIs; Holm adjustment and dependence-aware, centered, studentized Romano–Wolf stepdown max-|t| adjustment for the **three original contrasts**, excluding the two post-hoc pooled ones from that family.
- Table 8: issuer fixed-effect document indicator for 2025 material-fact vs earnings Available (implemented by algebraically equivalent paired within-issuer differences), change in paired gap 2024–2025, and sector-adjusted size heterogeneity with HC3 errors.

Each specification pools sectors with fewer than 10 eligible observations into Other. **The original manuscript does not establish that this was its exact sparse-sector rule.** Further differences could result from ownership filing cutoffs, treatment cohorts, sector categories, omitted observations, bootstrap seed and studentization. This must be compared numerically with the original final estimation before upgrading reproducibility claims.

## Command

```bash
python -m pip install -r research/japan-english-disclosure/requirements-estimation.txt
python research/japan-english-disclosure/code/estimate_tables_6_8.py --input /PRIVATE/ownership_issuer_panel.csv --out output/tables_6_8 --draws 5000 --seed 20261203
```

Do **not** push the private issuer-level input CSV or infer that a successful synthetic run equals verification of published model estimates.

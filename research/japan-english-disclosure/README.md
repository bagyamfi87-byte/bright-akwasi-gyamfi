# Japan English Disclosure Reform — Research Replication Repository

**Deposit status (3 December 2026): PARTIAL, VERIFIED DESCRIPTIVE REPLICATION.** This repository is publicly accessible and identifies the author. It is **not suitable as an anonymous double-blind submission link.**

## Files deposited

- `data/published_margins.csv` and `code/reproduce_published_margins.py`: selected published aggregate margin calculations; older Fréchet bounds are supplemental, not a numbered current paper table.
- `code/rebuild_descriptive_tables.py`: independently executed and corrected for Standard issuer nonresponse. Recreates local matched descriptive rates and material-fact transition counts **from the separately held V8–V10 workbook**.
- `output/matched_2024_2025_summary.csv`: tested summary output (Prime 1,476, Standard 1,310; material-fact any-English change contrast +38.54061938 percentage points).
- `output/material_fact_transitions.csv`: tested matched descriptive transition counts.
- `code/export_workbook_tables.py`: exports 14 locally held summary/audit/result sheets without publishing the two company-level sheets. This copies stored regression coefficients; **it does not refit models**.
- `requirements.txt`, `SOURCES.md`, `DATA_RIGHTS_AND_BLIND_REVIEW.md`, `REPLICATION_GAPS.md`.

## Commands

```sh
python -m pip install -r research/japan-english-disclosure/requirements.txt
python research/japan-english-disclosure/code/reproduce_published_margins.py
python research/japan-english-disclosure/code/rebuild_descriptive_tables.py --input /path/to/Japan_V8_V10_Empirical_Results.xlsx --out output
python research/japan-english-disclosure/code/export_workbook_tables.py --input /path/to/Japan_V8_V10_Empirical_Results.xlsx --out output/workbook_tables
```

The original analytical workbook is intentionally **not hosted in this public repository**, pending clearance for JPX-sourced issuer-level information. See [JPX terms](https://www.jpx.co.jp/term-of-use/) and [English guidance](https://www.jpx.co.jp/english/term-of-use/).

## What this does not currently reproduce

This repository does NOT provide the full 2023–2025 source-file reconstruction, EDINET foreign-ownership panel, foreign-ownership models, Holm or Romano–Wolf multiple-testing adjustments, joint bootstrap/H5 specifications, or original within-firm bilingual document fixed-effects analysis. Some numerical coefficients are preserved in a separate workbook but that is not equivalent to code that re-estimates them. No Zenodo DOI or anonymized mirror has been created.

**Do not describe this as a full manuscript replication package or cite this identified URL in a blinded manuscript.**

## Tables 6–8 estimator (added 3 December 2026)

[Python implementation](code/estimate_tables_6_8.py) | [Input schema, model definitions and caveats](code/TABLES_6_8_README.md) | [Estimation dependencies](requirements-estimation.txt)

The new estimator contains ownership linear-probability models with HC3, early/scope/upgrade cohorts, full-issuer joint resampling (5,000 draws by default), Holm and studentized Romano–Wolf stepdown testing, pooled ownership-slope contrasts, and issuer-paired document-scope fixed effects. It needs the non-public EDINET-linked ownership input panel with `fo_2023_pp` and is **not yet validated to reproduce the final published numerical coefficients**. The existence of executable code is not evidence of full manuscript replication.

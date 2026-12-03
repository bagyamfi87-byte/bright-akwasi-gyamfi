# Japan's 2025 English-disclosure reform: research replication

**Study:** *Mandating Language Access: Investor Clientele, Disclosure Transitions, and Document-Specific Reporting under Japan's 2025 Reform*

**Author:** Bright Akwasi Gyamfi (research materials and analysis)

**Snapshot:** 2026-12-03. The material documents *observed disclosure reporting* and conditional associations, **not** a causal estimate of the legal reform or proof of translation completeness.

## What this release includes

- `data/paired_2024_2025.csv` -- derived binary outcomes and status transitions for **2,786** matched Prime/Standard issuers (1,476 Prime, 1,310 Standard). Company names, web URLs and original JPX registers are **not** included.
- `data/prime_ownership_1476.csv` -- linked 1,476-firm Prime research panel with verified as-filed EDINET foreign-ownership percentages, filing dates, December 2023 capitalization, sector and 2023-25 survey status indicators. The H5 baseline estimation has 1,441 nonmissing observations.
- `scripts/reproduce_compliance.py` -- Tables 3-5 and 8-style calculations: rates, transitions, descriptive contrasts, HC3 confidence intervals and within-issuer document-status gaps.
- `scripts/reproduce_multiplicity.py` -- 5,000 full-firm bootstrap draws, ownership-slope contrasts, Holm and studentized Romano-Wolf stepdown inference.
- `scripts/reproduce_pooled_h5.py` -- 5,000 full-firm bootstrap draws for the *exploratory post-hoc* pooled stock-versus-flow comparison with transition-specific controls; compares observation and equal-flow-type weights.
- `results/` -- published benchmark CSVs and audited descriptive results. `reproduced_outputs/` is populated when code runs.
- `docs/` -- variable dictionary, legal-exposure cautions, source URLs, dated transfer and grace documents, and coded issuer reason information with explicit provenance flags.
- `run_all.py` -- single Python entry point.

## One command to reproduce the analyses

After cloning this repository, from this study's subdirectory:

```powershell
py -3 -m pip install -r requirements.txt
py -3 run_all.py
```

The default command performs **5,000 bootstrap replications per bootstrap analysis** and writes outputs under `reproduced_outputs/`. Use `py -3 run_all.py --quick` only for a 100-draw installation/smoke check; its p-values are **not** publication estimates. Python 3.10+ is recommended. The full run may be faster with `OPENBLAS_NUM_THREADS=1` set in the environment.

## Headline cross-checks

| Evidence | Reproducible value |
| --- | ---: |
| Matched issuers | 2,786 |
| Prime material-fact firms with no English in 2024 who reported English in 2025 | 579 / 579 |
| Of these, source-defined Available in 2025 | 481 |
| Partial-to-Available Prime status upgrades | 228 / 342 |
| Descriptive Prime-minus-Standard within-company English change | +38.54 percentage points |
| 2025 material-fact vs earnings Available status, paired Prime firms | +26.02 percentage points |
| 2023 foreign ownership baseline LPM slope | +0.00756 |
| Post-hoc baseline-minus-pooled flow association | +0.00578; p ~ 0.0012 |
| Original family of three slope contrasts, Holm / Romano-Wolf | adjusted p ~ 0.0554 / 0.0536 |

The pooled comparison was designed after inspection of individual tests; it is **exploratory, not preregistered**. Its significance must not replace reporting the component comparisons, which do not meet the 5% familywise threshold.

## Data sources, reuse rights, and what is not deposited

The original issuer surveys and company status files come from **Japan Exchange Group / Tokyo Stock Exchange**. Ownership is derived from publicly filed **Financial Services Agency EDINET** documents, with shareholder-unit reconciliation. The status categories `Available`, `Partially available`, `Unavailable` and `Simultaneously` are *source-reported* and are **not** independently validated translations or release-time differences.

Original JPX spreadsheets, EDINET filing ZIPs, subscription data, Yahoo-derived daily equity prices, personal credentials, API tokens and commercial market databases are intentionally **not** reproduced in this public repository. Those source materials must be accessed from their original publishers subject to their terms. See `DATA_ACCESS.md` and `docs/official_source_register.csv` for source locations. Researchers should verify whether their own reuse or redistribution requires source-provider permission. The study does not claim open licensing of third-party source data.

The derived 2,786-issuer panel supports the reported 2024-25 within-company analysis; the curated ownership panel supports the H5 associations. The aggregate 2022-25 TSE rates and complete original source audit require the original publisher documents. Some issuer transfer-reason URLs in `docs/` are secondary mirrors and **must not** be treated as verified first-public filings.

## Journal review and anonymity

For *double-anonymized* review, **do not insert this author-identifying GitHub URL into the blinded manuscript** without checking the journal's anonymous-repository policy. Manuscript, reviewer correspondence, email, funding and declarations are not part of this public code release. An anonymous review copy or link can be prepared separately.

## Suggested data-availability wording

> Researcher-derived analysis panels, source inventories, replication scripts and benchmark outputs for the study are archived at this repository. Original JPX survey registers and EDINET filings are available from their respective public authorities subject to source-provider conditions. Survey-reported English availability and simultaneity are not verified against original document pairs. Replication code separates descriptive associations from causal policy identification.

## Citation

See `CITATION.cff`. Cite the original JPX/TSE/EDINET providers for data and this repository for harmonization and analysis code. Files have not been assigned a DOI or independently registered release as of this snapshot.

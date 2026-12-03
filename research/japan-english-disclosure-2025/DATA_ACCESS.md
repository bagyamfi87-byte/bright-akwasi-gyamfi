# Source provenance, data permissions, and research limitations

## Public research panels

- `data/paired_2024_2025.csv`: 2,786 matched issuer identifiers with 2024/2025 derived source-reporting status, binary AnyEnglish and SourceAvailable, and issuer-reported simultaneous indicators by document category. It is a researcher-harmonized subset, not a reproduction of the original JPX company register.
- `data/prime_ownership_1476.csv`: 1,476 Prime issuer identifiers. The foreign ownership variable is a percentage of shareholder units as verified against as-filed EDINET XBRL tags. `filing_date` is the *actual filing date*, not fiscal-period end (`fye`). Missing ownership observations are not imputed.

## Original sources excluded from the repository

1. **JPX English Disclosure GATE:** original annual listed-company availability spreadsheets and English-disclosure survey reports. https://www.jpx.co.jp/english/equities/listed-co/disclosure-gate/availability/index.html
2. **JPX 2024 rule amendment:** https://www.jpx.co.jp/english/rules-participants/rules/revise/dh3otn00000066d7-att/outline.pdf
3. **FSA EDINET:** original annual securities reports and XBRL shareholder-unit records, obtained with an individual API key; the key is not stored or shared.
4. **Historical grace-list and segment evidence:** retained source locators in `docs/official_source_register.csv`. Only 168 issuer segment records were independently checked for March 2025, not the entire principal matched cohort.
5. **Third-party Yahoo Finance prices and 2026 snapshot:** excluded. They pertain to a separate, nonidentified market-consequences project and are not necessary for the compliance paper.

**Important:** JPX reserves rights to its website and compilation and restricts unauthorized commercial data reuse. No third-party dataset or original document is licensed by this repository. The derived research tables and code are supplied for scholarly reproducibility, with acknowledgment of original sources; users must determine their own reuse permissions. The scripts' inclusion does not guarantee permission to republish underlying datasets.

## Research-specific caveats

- The December 2023 issuer survey follows a public October 2023 Council discussion and is not a clean never-anticipated pretreatment observation.
- Standard issuers differ from Prime issuers in size and ownership. The descriptive two-period difference does not establish parallel trends.
- `Available` is an issuer-reported survey option, not independently established full-text equivalence. `Simultaneously` is not a first-public timestamp pair.
- Pooled H5 was designed after examining individual comparisons. The post-hoc pooled result is statistically different from zero but does not establish a causal reduction in foreign investor demand.
- Bootstrap inference concerns hypothetical sampling uncertainty and respects firm overlap; it does not resolve endogeneity, anticipation or misclassification.

## Excluded archival items

Raw EDINET annual XBRL ZIPs and cached API responses; JPX source CSV/XLSX originals; 246 MB of daily price data; proprietary-price or issuer-content downloads; any hard-coded API key. Copies can be requested from the original rights holders or reconstructed using individual source access. All investor-clientele associations rely on the archived derived company-level panel, not these excluded large price downloads.

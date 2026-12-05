# Data and code availability

**Paper:** Debt Dependence, Financing-Cost Pass-Through, and Corporate Investment: Evidence from Japan's Monetary Normalisation.

**Repository:** https://github.com/bagyamfi87-byte/bright-akwasi-gyamfi/tree/main/research/boj-normalisation-debt-dependence

## Deposit status

The archive `BOJ_replication_package.zip` is publicly present in this repository (verified 5 December 2026). GitHub reports its size as 1,376,775 bytes. Its presence and size have been checked; independent end-to-end reproduction of manuscript estimates has not been certified.

## Manuscript data availability statement

Firm financial data are from Bloomberg and are used under licence. Because the licence does not permit redistribution, these data are not included in the replication package, and a data exemption will be requested from the journal upon submission. The statutory borrowing schedules and shareholder lists are publicly available from EDINET (Financial Services Agency, 2026), and the TSE 33-sector classification is available from Japan Exchange Group (2026). The replication package, available at https://github.com/bagyamfi87-byte/bright-akwasi-gyamfi/tree/main/research/boj-normalisation-debt-dependence, contains the parsed EDINET and JPX data, the code that downloads and parses the EDINET filings, the list of Bloomberg fields and security identifiers needed to rebuild the firm panel, the Python estimation scripts and the R code for the HonestDiD sensitivity analysis (Rambachan & Roth, 2023).

## Source and redistribution notes

- Bloomberg Professional: subscription-licensed data; the firm-financial workbook is excluded.
- EDINET (Financial Services Agency, Japan): public statutory borrowing schedules, filing indexes and shareholder disclosures.
- Japan Exchange Group: publicly available TSE 33-sector classifications.
- Independent analysts need their own Bloomberg extract to rerun the complete panel analysis.
- An EDINET API key is required to fetch statutory filings afresh; do not commit API keys.
- The GitHub archive has not yet been independently executed against all main-text and appendix estimates.

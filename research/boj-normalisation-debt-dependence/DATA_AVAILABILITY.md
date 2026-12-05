# Data and code availability

**Paper:** Debt Dependence, Financing-Cost Pass-Through, and Corporate Investment: Evidence from Japan's Monetary Normalisation.

**Repository:** https://github.com/bagyamfi87-byte/bright-akwasi-gyamfi/tree/main/research/boj-normalisation-debt-dependence

## Current repository status

**Deposit incomplete (5 December 2026):** the supplied archive has not yet been uploaded to GitHub. The statement below is intended for the manuscript **after the full archive has been deposited and verified**. It should not yet be used to claim that the repository contains executable code and parsed data.

## Publication statement — use after completing the upload

Firm financial data are from Bloomberg and are used under licence. Because the licence does not permit redistribution, these data are not included in the replication package, and a data exemption will be requested from the journal upon submission. The statutory borrowing schedules and shareholder lists are publicly available from EDINET (Financial Services Agency, 2026), and the TSE 33-sector classification is available from Japan Exchange Group (2026). The replication package, available at https://github.com/bagyamfi87-byte/bright-akwasi-gyamfi/tree/main/research/boj-normalisation-debt-dependence, contains the parsed EDINET and JPX data, the code that downloads and parses the EDINET filings, the list of Bloomberg fields and security identifiers needed to rebuild the firm panel, the Python estimation scripts and the R code for the HonestDiD sensitivity analysis (Rambachan & Roth, 2023).

## Source and redistribution notes

- Bloomberg Professional: subscription-licensed data; firm financial workbook excluded from the supplied archive.
- EDINET (Financial Services Agency, Japan): public statutory borrowing schedules, filing indexes and shareholder disclosures.
- Japan Exchange Group: publicly downloadable TSE 33-sector issuer classifications.
- Independent analysts need their own Bloomberg extract to rerun the complete panel analysis.
- An EDINET API key is needed only to fetch statutory filings again; never commit API keys.

The uploaded source archive was inspected for the presence of the expected data and scripts, but this documentation is **not** independent empirical replication.

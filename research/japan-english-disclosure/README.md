# Japan English Disclosure Reform — Replication Materials

Research project: mandatory English disclosure and reporting responses on the Tokyo Stock Exchange.

**Status (2026-12-03): PARTIAL PUBLIC REPLICATION DEPOSIT.** This folder currently contains reproducible calculations using selected published JPX survey aggregates, a source register, and a recovery checklist. It **does not yet contain** the final analysis-ready 1,476-company panel, the pooled H5 regression/bootstrap implementation, the original 2023–2025 survey CSVs, V7 recovery files, final tables/workbook, or the final manuscript. Do not represent the repository as reproducing all manuscript results.

## Quick start

Python 3.9+; standard library only:

```bash
python research/japan-english-disclosure/code/reproduce_published_margins.py
```

The script reads `data/published_margins.csv`, prints changes in percentage points, computes Fréchet bounds on the full-scope/same-time intersection, and verifies the reported 2024/2025 difference bounds. These are **descriptive aggregate contrasts**, not firm-level causal estimates.

## Project evidence and cautions

- Annual issuer-survey proportions reflect different reporting populations; October 2023 Prime re-selection is an important compositional break.
- Reported simultaneous English disclosure should not be treated as validated original Japanese/English document-level timestamps.
- Issuer transfers cannot be attributed to regulatory avoidance without contemporaneous issuer-level evidence.
- Original JPX / TDnet / EDINET records belong to their publishers; preserve URL, retrieval date, original file hashes, and usage restrictions.
- No first-public bilingual disclosure-timestamp panel or economic market outcomes are included here.

## Files

- `code/reproduce_published_margins.py` — transparent arithmetic from selected JPX margins.
- `data/published_margins.csv` — transcribed percentages used by the script, not raw JPX microdata.
- `SOURCES.md` — primary-source pointers and source distinctions.
- `REPLICATION_GAPS.md` — evidence and code still needed for a genuine full replication.

**Citation:** Cite the actual paper and primary JPX publications, not this provisional deposit as a source of causal estimates.

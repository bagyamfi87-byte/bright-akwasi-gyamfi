# Variable dictionary

## Derived matched-company panel (`data/paired_2024_2025.csv`)

`code`: original issuer's exchange security code, as a string (leading zeros preserved if any).

`market`: `Prime` or `Standard`; stable observed market cohort, with initial March 2025 grace-listed Prime firms excluded from the main sample.

For each prefix `mat` (material facts), `earn` (earnings), `agmn` (AGM notices), `cg` (corporate governance), and `ir` (IR presentations), each in 2024 and 2025:

- `<prefix>_status_<year>`: original response label `Unavailable`, `Partially available`, `Available` or `NR`.
- `<prefix>_any_<year>`: 1 for `Available`/`Partially available`, 0 for `Unavailable`, missing for NR.
- `<prefix>_reported_full_<year>`: 1 for the *source-defined* label `Available`, 0 for other observed labels; not validated comprehensive translation.
- `<prefix>_simul_joint_<year>`: 1 when any English and source timing is `Simultaneously`; 0 for observed later timing or observed unavailable; missing otherwise.

Data are harmonized from the year-end JPX issuer registers, not release-by-release first-publication records.

## Prime linked-ownership panel (`data/prime_ownership_1476.csv`)

- `code`, `sector`, `cap_2023` (JPY million), `log_cap` (= ln(1+JPY million)).
- `mat_status_2023/2024/2025`, `earn_status_2023/2024/2025`: source survey categories.
- `mat_any_<year>`, `earn_any_<year>`: available in some English; `mat_full_<year>`, `earn_full_<year>`: source label `Available`.
- `foreign_pct`: EDINET shareholder-unit foreign ownership measured in percentage points, verified against unit totals, latest filing no later than December 2023.
- `filing_date`, `fye`: source filing date and fiscal-year-end; these are different time notions.
- `baseline_any`, `early_2024_any`, `entrant_2025_full`, `upgrade_2025_full`: derived coding variables; their appropriate eligibility restrictions are applied in `scripts/reproduce_multiplicity.py`.

No field measures actual translation workload, bilingual semantic consistency, original TDnet publication delay or causal policy treatment assignment.

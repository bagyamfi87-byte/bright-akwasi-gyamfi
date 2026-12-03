# Japan English Disclosure Reform — Reproducibility Archive (in progress)

**Status: PARTIAL REPRODUCTION, not a complete reproducibility deposit.**

This project studies the descriptive reporting response to Prime Market English-disclosure requirements in Japan. The public repository contains source documentation and working scripts; original issuer-level JPX extracts, the analytical workbook, foreign-ownership data, and some model code have not yet been deposited.

## Reproduce selected published survey margins
```sh
python research/japan-english-disclosure/code/reproduce_published_margins.py
```
The Frechet joint-share bounds in this older script are **supplemental** and are not a reproduction of a current numbered main-text manuscript table.

## Reproduce selected matched firm-panel descriptives (input held separately)
Install dependencies:
```sh
python -m pip install -r research/japan-english-disclosure/requirements.txt
```
Run from any location:
```sh
python research/japan-english-disclosure/code/rebuild_descriptive_tables.py --input /path/to/Japan_V8_V10_Empirical_Results.xlsx --out output
```
Expected validation: 2,786 matched firms (Prime 1,476; Standard 1,310) and the 38.54061938 pp material-fact any-English difference in change. This is not a treatment effect.

## Limitations
- The matched descriptive panel does not establish firm-level causal identification.
- Foreign-ownership regressions, multiple-testing adjustments (including Romano-Wolf), H5 pooled contrast and within-issuer document fixed-effects results are not reproducible from the presently deposited materials.
- Underlying JPX information may be subject to redistribution restrictions; see [SOURCES.md](SOURCES.md).
- This is an **identified public GitHub account**, not suitable for an anonymous double-blind submission. Do not submit this URL as a blinded repository.

See [REPLICATION_GAPS.md](REPLICATION_GAPS.md) for the detailed gap audit and [SOURCES.md](SOURCES.md) for primary evidence.

# Climate Policy and Delayed Electricity Decarbonisation in OECD Economies

## Replication status (3 December 2026)
The October 2026 revision-stage Python package was independently tested against the final November 2026 manuscript. The original input SHA-256 hashes match, the revision script executes successfully using Python 3.12, and all eight reproduced output CSVs agree exactly with the archived CSV values. The main reported five-year estimates are -5.4% for carbon intensity, +1.82 percentage points for renewable share, and -2.50 percentage points for fossil share.

**This repository page is a documentation record, not the complete deposit of the replication files.** The full verified revision-stage package has been prepared separately. The supplied ZIP is missing `OECD_master.xlsx`, `geographic_weights.csv` and `build_report.py`, which are required by the broad analysis engine to regenerate all final manuscript tables and figures. No claim of full final-manuscript reproducibility is made.

## Verified reproduction command
From the separately supplied revision package, after installing Python 3.12 and running `python -m pip install -r requirements.txt`:

```bash
python VERIFY_REPLICATION.py
```

The script validates the five input file hashes, executes the 9,999-draw revision checks, and confirms equality for the eight stored revision result CSVs.

## Data and code availability wording
The derived OECD country-year dataset, revision-stage Python code, version-pinned dependencies and the verified numerical outputs have been prepared as a replication package. Source indicators and variable definitions are documented in Table 1 of the manuscript. The supplied revision archive has been verified against the eight included outputs but does not yet contain all inputs and scripts required to regenerate every table and figure in the final manuscript. A complete repository or archival DOI must be supplied before claiming full public replication.

## Scope
Unpublished manuscript; observational policy associations, not identified causal effects.

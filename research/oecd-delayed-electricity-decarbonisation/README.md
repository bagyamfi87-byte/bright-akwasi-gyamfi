# Climate Policy and Delayed Electricity Decarbonisation in OECD Economies

## Repository status — 3 December 2026

This repository currently hosts the **replication documentation only**. It does **not yet host the complete datasets or scripts**. Please do not cite this GitHub page as a downloadable full-replication archive until the data and code files are deposited and checked.

### Locally verified datasets and scripts

- **Master source workbook:** `OECD_Master_Integrated_2026-10-22(1).xlsx`, SHA-256 `a9108a66101047b3f553d3e465193f0c55f3ccf7fa96ac28d3e9f8e6d4b68c76`. Contains 46 sheets, including `MASTER_PANEL`, `W_GEOGRAPHIC_CEPII`, `VARIABLE_DICTIONARY`, original-source and merge-audit sheets.
- **Derived analysis panel:** `analysis_panel.csv`, comprising 700 country-year observations, 28 OECD economies, 2000–2024.
- **Revision-stage code:** `run_revision_checks.py`, `analysis_engine.py`, `VERIFY_REPLICATION.py`, dependency list, instructions, metadata, archived and reproduced results.
- **Geographic weight matrix:** `geographic_weights.csv` has now been extracted from the workbook's `W_GEOGRAPHIC_CEPII` worksheet.
- **Verified revision-stage results:** Executing the provided revision script with Python 3.12 regenerated all eight archived CSV results exactly at parsed-data level. Verification included five input hashes.

### Reproduction scope

The October revision-stage checks reproduce. **Full November manuscript tables and figures have not yet been shown to regenerate exactly.** In particular the broader `analysis_engine.py` still expects `build_report.py`, which was not in the submitted ZIP. The original raw files are not separately provided. A combined local archive was produced containing the workbook, extracted geographic weights and verified revision package, but is **not yet deposited in this GitHub repository**.

Reproduce the verified revision outputs in the extracted archive:

```bash
python -m pip install -r OECD_Revision_Checks/requirements.txt
cd OECD_Revision_Checks
python VERIFY_REPLICATION.py
```

For the broader engine, the workbook must be supplied under its expected name (`OECD_master.xlsx`), and generation of complete report outputs additionally requires the missing `build_report.py`.

### Submission-safe data availability language

> The analysis is based on a harmonised country-year panel of OECD economies assembled from public climate-policy, electricity-system and macroeconomic sources. The source workbook, variable dictionary, derived panel, geographic weights, Python analysis scripts and revision-stage result files have been compiled into a replication package. The revision-stage numerical outputs have been independently reproduced. GitHub currently provides the replication documentation, while the underlying package has not yet been deposited publicly. Full reproduction of every figure and table in the final manuscript has not yet been independently verified.

**Do not state that complete code and data are openly downloadable here until they have actually been uploaded.**

Gyamfi, B. A. (2026). *Climate Policy and Delayed Electricity Decarbonisation in OECD Economies*. Unpublished manuscript.

# Data availability and restrictions

The models require local files arranged as follows:

```text
source_inputs/
  Accounting_Reconstructed_Training_Candidates.csv.gz
  Accounting_SEC_Evaluation_Candidates.csv.gz
source_extracts/
  01_extracted_records.csv.gz
```

These are **not included** in the public GitHub folder. The first file contains matched historical SEC–Compustat values and the third is a Compustat-derived historical extract. They should only be shared where the applicable S&P Global/Compustat license allows. Other SEC-derived or intermediate data may have additional provenance and validation obligations.

To reproduce the published model-level results, authorized researchers should obtain the precise frozen reconstructed inputs from the authors through an approved controlled-access process, place them in the directory layout above, install dependencies, and run `python run_all.py` (or `py -3 run_all.py` on Windows).

**Not an end-to-end raw-filing replication.** The full SEC-to-candidate extraction, XBRL tag adjudication, and Compustat source-vintage acquisition procedures are not implemented in this public code deposit. The study uses retrospective model comparison and conditional firm-clustered bootstrap inference.

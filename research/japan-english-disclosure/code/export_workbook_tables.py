"""Export all non-issuer-level result/audit worksheets from the local workbook.

This exports STORED workbook values; it does NOT re-estimate regression models.
The raw issuer-level sheets are intentionally excluded from public outputs.
"""
import argparse
import csv
import re
from pathlib import Path
from openpyxl import load_workbook

EXCLUDED = {"V8 Firm Year Master", "V10 Propensity Inputs"}
def slug(name):
    return re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--input", type=Path, required=True)
    p.add_argument("--out", type=Path, default=Path("output/workbook_tables"))
    args = p.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    wb = load_workbook(args.input, read_only=True, data_only=True)
    manifest = []
    for sheet in wb:
        if sheet.title in EXCLUDED:
            continue
        sheet.reset_dimensions()
        rows = list(sheet.iter_rows(values_only=True))
        # Only write actual cell values and preserve all headers.
        with (args.out / (slug(sheet.title) + ".csv")).open(
                "w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerows(rows)
        manifest.append((sheet.title, len(rows) - 1, "STORED_VALUES_NOT_REESTIMATED"))
    with (args.out / "manifest.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["source_sheet", "data_rows", "reproduction_status"])
        w.writerows(manifest)
    print(f"Exported {len(manifest)} workbook worksheets (saved values only)")
    print("Excluded issuer-level master and propensity input sheets.")
    print("Econometric coefficients are COPIED, not independently re-estimated.")

if __name__ == "__main__":
    main()

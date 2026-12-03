"""Rebuild descriptive firm-level comparisons from the original V8-V10 workbook.

This is NOT a reproduction of the manuscript's foreign-ownership models,
Romano-Wolf bootstrap, EDINET panel, or within-issuer document fixed effects.
Usage:
  python code/rebuild_descriptive_tables.py --input Japan_V8_V10_Empirical_Results.xlsx --out output
Requires openpyxl.
"""
import argparse
import csv
from collections import Counter, defaultdict
from pathlib import Path
from openpyxl import load_workbook

OUTCOMES = ("mat_any", "mat_reported_full", "mat_simul_joint",
            "earn_any", "earn_reported_full", "earn_simul_joint")

def write_csv(path, headers, records):
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        writer.writerows(records)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True, type=Path)
    ap.add_argument("--out", default=Path("output"), type=Path)
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    wb = load_workbook(args.input, read_only=True, data_only=True)
    ws = wb["V8 Firm Year Master"]
    ws.reset_dimensions()
    it = ws.iter_rows(values_only=True)
    headers = next(it)
    records = [dict(zip(headers, r)) for r in it]
    by_id = defaultdict(dict)
    for row in records:
        if row["primary_sample"] and row["market"] in ("Prime", "Standard"):
            by_id[str(row["code"])][int(row["year"])] = row
    matched = []
    for code, years in by_id.items():
        if 2024 in years and 2025 in years:
            a, b = years[2024], years[2025]
            if a["market"] == b["market"]:
                matched.append((code, a, b))
    assert len(matched) == 2786, f"Unexpected matched count: {len(matched)}"
    assert Counter(a["market"] for _, a, _ in matched) == {"Prime": 1476, "Standard": 1310}
    summary = []
    for outcome in OUTCOMES:
        differences = {}
        for market in ("Prime", "Standard"):
            pairs = [(a[outcome], b[outcome]) for _, a, b in matched
                     if a["market"] == market
                     and a[outcome] is not None and b[outcome] is not None]
            if not pairs:
                continue
            n = len(pairs)
            from_rate = sum(x for x, _ in pairs) / n
            to_rate = sum(y for _, y in pairs) / n
            delta = (to_rate - from_rate) * 100
            summary.append((outcome, market, n, from_rate, to_rate, delta))
            differences[market] = delta
        if len(differences) == 2:
            summary.append((outcome, "Prime minus Standard", "", "", "",
                            differences["Prime"] - differences["Standard"]))
    write_csv(args.out / "matched_2024_2025_summary.csv",
              ["outcome", "market", "paired_n", "share_2024", "share_2025", "delta_pp"], summary)
    transitions = Counter()
    for _, a, b in matched:
        transitions[(a["market"], str(a["mat_status"]), str(b["mat_status"]))] += 1
    write_csv(args.out / "material_fact_transitions.csv",
              ["market", "status_2024", "status_2025", "companies"],
              [(m, a, b, n) for (m, a, b), n in sorted(transitions.items())])
    # Preserve the actual panel for local comparisons only. Do not auto-publish
    # derivative issuer records without reviewing source licensing.
    expected = next((r[-1] for r in summary
                     if r[0] == "mat_any" and r[1] == "Prime minus Standard"), None)
    assert expected is not None and abs(expected - 38.5406193756594) < 1e-8
    print("Verified matched sample: 2,786 firms (Prime 1,476; Standard 1,310).")
    print(f"Verified descriptive mat_any difference: {expected:.8f} pp")
    print("Generated: matched_2024_2025_summary.csv, material_fact_transitions.csv")
    print("Ownership models, document fixed effects and H5 bootstrap: NOT REPRODUCED.")

if __name__ == "__main__":
    main()

"""Regenerate selected matched-panel descriptive comparisons, not regression models.

Input: original locally held Japan_V8_V10_Empirical_Results.xlsx.
This script explicitly excludes nonresponding Standard issuers from matched
2024/2025 outcomes. Only descriptive aggregate tables are exported.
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
    p = argparse.ArgumentParser()
    p.add_argument("--input", required=True, type=Path)
    p.add_argument("--out", type=Path, default=Path("output"))
    args = p.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    w = load_workbook(args.input, read_only=True, data_only=True)
    sheet = w["V8 Firm Year Master"]
    sheet.reset_dimensions()
    it = sheet.iter_rows(values_only=True)
    columns = next(it)
    by_code = defaultdict(dict)
    for values in it:
        record = dict(zip(columns, values))
        if record["primary_sample"] and record["market"] in ("Prime", "Standard"):
            by_code[str(record["code"])][int(record["year"])] = record
    matched = []
    for code, years in by_code.items():
        if (2024 in years and 2025 in years
                and years[2024]["market"] == years[2025]["market"]
                and years[2024]["mat_any"] is not None
                and years[2025]["mat_any"] is not None):
            matched.append((code, years[2024], years[2025]))
    assert len(matched) == 2786, len(matched)
    assert Counter(a["market"] for _, a, _ in matched) == {
        "Prime": 1476, "Standard": 1310}
    summary = []
    for outcome in OUTCOMES:
        rates = {}
        for market in ("Prime", "Standard"):
            pairs = [(a[outcome], b[outcome]) for _, a, b in matched
                     if a["market"] == market
                     and a[outcome] is not None and b[outcome] is not None]
            n = len(pairs)
            before = sum(x for x, _ in pairs) / n
            after = sum(y for _, y in pairs) / n
            change = (after - before) * 100
            summary.append((outcome, market, n, before, after, change))
            rates[market] = change
        summary.append((outcome, "Prime minus Standard", "", "", "",
                        rates["Prime"] - rates["Standard"]))
    write_csv(args.out / "matched_2024_2025_summary.csv",
              ["outcome", "market", "paired_n", "share_2024", "share_2025", "delta_pp"],
              summary)
    transitions = Counter(
        (a["market"], str(a["mat_status"]), str(b["mat_status"]))
        for _, a, b in matched)
    write_csv(args.out / "material_fact_transitions.csv",
              ["market", "status_2024", "status_2025", "companies"],
              [(m, a, b, n) for (m, a, b), n in sorted(transitions.items())])
    main_diff = next(r[-1] for r in summary
                     if r[0] == "mat_any" and r[1] == "Prime minus Standard")
    assert abs(main_diff - 38.5406193756594) < 1e-8, main_diff
    print(f"Verified {len(matched)} firms: 1476 Prime, 1310 Standard.")
    print(f"Descriptive mat_any change contrast: {main_diff:.8f} pp")
    print("Results saved. No regression, ownership, bootstrap, or fixed effects reproduced.")

if __name__ == "__main__":
    main()

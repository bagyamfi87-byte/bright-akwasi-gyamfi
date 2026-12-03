"""Descriptive replication of selected published JPX survey marginals.

This program DOES NOT replicate firm-level models, test causal hypotheses,
or independently verify issuer bilingual disclosure timestamps.
Requires Python 3.9+ and the standard library only.
"""
from __future__ import annotations
import csv
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data" / "published_margins.csv"

def intersection_bounds(a: float, b: float) -> tuple[float, float]:
    """Frechet bounds for two events expressed in percentage points."""
    return max(0.0, a + b - 100.0), min(a, b)

def main() -> None:
    with DATA.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    values = {(int(r["year"]), r["measure"]): float(r["percent"]) for r in rows}
    assert len(values) == len(rows), "Duplicate year/measure entries"
    for percent in values.values():
        assert 0 <= percent <= 100
    full_24 = values[(2024, "full_scope")]
    full_25 = values[(2025, "full_scope")]
    time_24 = values[(2024, "same_time_nonfinancial")]
    time_25 = values[(2025, "same_time_nonfinancial")]
    lo24, hi24 = intersection_bounds(full_24, time_24)
    lo25, hi25 = intersection_bounds(full_25, time_25)
    print(f"Full-scope change (2025-2024): {full_25-full_24:+.1f} pp")
    print(f"Same-time nonfinancial change: {time_25-time_24:+.1f} pp")
    print(f"2024 intersection bounds: [{lo24:.1f}%, {hi24:.1f}%]")
    print(f"2025 intersection bounds: [{lo25:.1f}%, {hi25:.1f}%]")
    print(f"Cross-snapshot change bounds: [{lo25-hi24:+.1f}, {hi25-lo24:+.1f}] pp")
    assert round(full_25-full_24, 1) == 45.9
    assert round(time_25-time_24, 1) == 56.8
    assert round(lo25-hi24, 1) == 41.3
    assert round(hi25-lo24, 1) == 81.3
    print("Checks passed (descriptive arithmetic only).")

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Run model-level replication using authorized local source files."""
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
required = [
    ROOT / "source_inputs" / "Accounting_Reconstructed_Training_Candidates.csv.gz",
    ROOT / "source_inputs" / "Accounting_SEC_Evaluation_Candidates.csv.gz",
    ROOT / "source_extracts" / "01_extracted_records.csv.gz",
]
missing = [str(p.relative_to(ROOT)) for p in required if not p.exists()]
if missing:
    raise SystemExit(
        "Missing restricted local data (not public on GitHub):\n  " +
        "\n  ".join(missing) +
        "\nSee DATA_ACCESS.md. Copy authorized data from the private archive."
    )
(ROOT / "results").mkdir(exist_ok=True)
for script in ("build_four_models.py", "add_robustness.py", "bootstrap_feature_analyses.py"):
    print("Running", script, flush=True)
    subprocess.run([sys.executable, str(ROOT / "code" / script)], cwd=ROOT, check=True)
print("Complete: model accuracy, clustered inference and robustness results in results/")

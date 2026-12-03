# Optional recovery and reconstruction code

The principal manuscript is directly replicable from the two researcher-derived panels committed under `data/`. Two additional scripts are retained to make the original acquisition and coding auditable to researchers who have independently obtained the source data and necessary permissions.

1. `scripts/source_linkage_original_pipeline.py`: the original, more extensive JPX harmonization and fixed-firm survey-panel coding pipeline. It requires the official source files (`202312_tse_englishdisclosure.csv`, `202412_tse_englishdisclosure.csv`, `202512_tse_englishdisclosure.csv`) in the folder passed using `--source`, plus any grace and supplementary documents that its source audit expects. These publisher-owned downloads are intentionally excluded from the public repository. The original run used the separate source package retained by the project.
2. `scripts/edinet_parser_v3.py` and `scripts/EDINET_REPAIR_AND_REPROCESS_V3.py`: source EDINET percent-versus-shareholder-unit reconciliation and recovery routines. They operate on historical EDINET API cache/directories and may prompt locally for an API key. Do not enter a key into repository files or copy it into issues. The scripts do not reproduce any original EDINET filings by themselves; their inputs must be obtained from the Japanese FSA.

The large original-source pipeline may write additional exploratory tables unrelated to the present disclosure-compliance manuscript. Those exploratory outputs, especially market liquidity estimates based on provisional Yahoo price data, are not included in the paper's identified claims. The compact `run_all.py` is the recommended entry point for the final paper.

Optional original-linkage dependencies beyond `requirements.txt`:

```powershell
py -3 -m pip install -r requirements-original-sources.txt
```

Never treat a source survey's `Simultaneously` response as a verified pair of publication timestamps, or its `Available` response as a proven full-text Japanese-English translation.

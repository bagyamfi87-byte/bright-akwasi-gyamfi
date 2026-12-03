# Replication status and missing components (3 December 2026)

## Available reproducible calculations
- Published aggregate margins, and optional Frechet bound calculations (supplemental, not current primary tables).
- New script `code/rebuild_descriptive_tables.py` computes the matched 2024–2025 firm-level **descriptive** rates and material-fact transitions from the separately held `Japan_V8_V10_Empirical_Results.xlsx`.
- The V8–V10 workbook is **not hosted in this public repository**, pending review of JPX reuse/redistribution rights.

## Not yet reproduced or deposited
- [ ] Complete Table 2 source-count extraction with audited country/market denominators and 2022 sources.
- [ ] Full Table 3–5 and 9 end-to-end reconciliation to final manuscript, including every specification, transition and headroom definition.
- [ ] EDINET-linked 1,476-firm **foreign-ownership** panel, source-link mapping and dated source provenance.
- [ ] Tables 6 and 7 models: foreign-ownership, joint bootstrap, Holm, Romano-Wolf, fixed seeds, expected outputs and H5 contrast.
- [ ] Table 8 within-issuer document fixed-effects data and estimation code.
- [ ] Full figure recreation, table-to-script manifest and continuous integration tests.
- [ ] Reuse clearance for issuer-level data; sanitized/redacted deposit or reproducible licensed input access where required.
- [ ] Independent final comparison against the accepted manuscript.

## Blind review and archiving
The linked repository exposes the author's identity. Do not provide it as an anonymous review link. Use a journal-compliant anonymous deposit and remove identity from metadata, data paths and code. An anonymous mirror must be verified, not merely proposed. After publication/acceptance, create a versioned Zenodo archive (DOI) when appropriate; GitHub itself does not mint archival DOIs.

**Do not claim complete reproducibility at this stage.**

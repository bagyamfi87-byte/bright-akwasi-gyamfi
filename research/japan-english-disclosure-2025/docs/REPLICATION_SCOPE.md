# Exactly what can be reproduced

This public release was checked against the final December 2026 manuscript. The bundled code and panels reproduce:

- 2,786 matched Prime/Standard issuers; source-defined material-fact adoption, upgrades and reversals (Tables 3-4);
- descriptive Prime-minus-Standard reporting changes with HC3 standard errors (Table 5);
- baseline and selected flow associations, the three 5,000-replication slope contrasts and their Holm / Romano-Wolf familywise tests (Tables 6-7);
- the exploratory pooled 5,000-replication test with observed firm overlap and type-specific sector/size effects (Table 7);
- paired material-fact-versus-earnings source-Available gaps and capitalization interactions (Table 8);
- derived source-response averages and source-register provenance checks (Table 9 where the requisite paired variables are present).

Aggregate TSE market population rates in Table 2 and externally reported timing percentages in Table 10 are documented in the manuscript and publisher survey reports, not reconstructed from the public firm panels. The public original source ZIPs are not redistributed here; the original full linkage pipeline is separately archived with the project and can be run by authorized researchers with original data access.

The original joint bootstrap random draws were regenerated successfully using the published script and deterministic seeds (`20261204` for component tests and `20261205` for pooled tests). The full 5,000-draw output matches the reported p-values and percentile intervals. Regenerated binary `.npz` draws are local outputs and not required for a clean checkout because the code reproduces them.

This is not a preregistered causal analysis. It does not validate `Available` as translated-text equivalence or compare original TDnet announcement timestamps.

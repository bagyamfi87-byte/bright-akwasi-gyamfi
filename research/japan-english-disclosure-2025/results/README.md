# Reference results

Files suffixed `reported` are the locked manuscript benchmark estimates; the statistical programs write independently reproduced results under `../reproduced_outputs/`. The reported individual component tests use 5,000 joint firm resamples, not the earlier 1,500-draw pilot.

The three tests have individual two-sided normal-approximation p-values approximately 0.0254, 0.0235 and 0.0185. The familywise Holm and studentized Romano-Wolf corrections are approximately 0.05538 and 0.05359. These are *familywise summary* values, not three distinct hypothesis-specific p-values. The post-hoc pooled contrast has a bootstrap-normal p of 0.001234, reported alongside rather than instead of the component family.

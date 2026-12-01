# Gram-moment claim (PR 1117): local review

The owner chose codex and grok on 2026-11-30. Both ran read-only on one [brief](brief.md):
[codex](codex-daybreak-blue.md) and [grok](grok-4.7-xhigh.md). Every number they recomputed matches `collect.json`, and
the three digests match.

| Finding | Reviewers | Disposition |
|---|---|---|
| the boundary omitted the rule thresholds, the producer commit (882f78998 against fc1a3ff40) and the missing per-block summary | both | fixed in the claim |
| rules 2 and 3 define a 40-block and a 24-block mean, not per-operand ranges | both | fixed: 0.2505 [0.2464, 0.2547] and 0.4745 [0.4644, 0.4847] |
| rules 2 to 4 hold on the shot-pooled estimand; replica index 7 falls below the bands, and so does replica index 13's signal | grok | fixed: the estimand is named and the replicas are given in the boundary |
| "inside the void band" was backwards | grok | fixed: the void rule keeps replica index 7 |
| the threshold is sqrt(3/2) - 1 = 0.2247, not 0.22 | grok | fixed |
| the nullity reading needs the exact block restriction | codex | fixed as an assumption; no claim binds the exact test yet |
| visibility per operand | both | fixed: 0.897, 0.898 and 0.943, and undefined for the control |
| collect.json holds bare NaN | both | recorded in the boundary |

# Review reconciliation: FS-4 v2 narrows to an absolute-scale calibration

Tier T3 (`workspace/review_tier.py`, 350 changed lines). Readers on 591b591e5: agy `gemini-4-neon-low` (A) and Savant on
the OpenCode Go route (S), from the brief beside this file. The owner chose no further reader on 2026-12-23. Raw reports
stay in the ignored `local/reviews/fs4-v2-scale-calibration/`.

| Finding | Disposition |
|---|---|
| A5, S5: a core with fewer than two finite copies and a blank peak are dropped without a count, so the verdict can change with no trace | survives; 2d1873ac3 counts blank peaks, cores under two copies and bodies without a core response in the output, and an empty sample raises ValueError; on the retained tables CCD 4 holds 9 blank-peak copies and 1 single-copy core, with no scored or fit body in it |
| A1, S3: the record quotes a 1.1 percent pooled-response figure and a bootstrap range that the script does not compute, and names six CCD 3 ratios where four are scored | survives; 2d1873ac3 removes both figures and states the counts the script computes |
| S3: "no better than a constant rescale" overstates CCD 3, where v2's rms error is lower (2.174 against 2.351) | survives; a90b3da39 states the measured ratios, 1.018 on CCD 4 and 0.925 on CCD 3, against the rule's 0.8 |
| S4: the retained-table test only recomputes the script's own output | survives; a90b3da39 adds a test against the values the draft FS-4 v2 prediction computed with separate code; a factor-2 cut in place of factor 1 fails it |
| A2: the population fit set and the r fit set are defined apart | survives as a count; 2d1873ac3 reports the population set's size (9) beside the r set's, and the record names both rules |
| A3: the constant is rounded before use | survives; 2d1873ac3 rounds it only for output; rms_constant on CCD 3 moves in its sixth decimal |
| A4: the mixed reading and the edge paths have no test | survives; 2d1873ac3 tests the reading's truth table, the skip counts and an empty CCD |
| S: the flat control's r of -0.478 sits 0.022 under the 0.5 limit | refuted; the limit is r below 0.5, which -0.478 meets by 0.978 |
| S: the owner decision date 2026-12-23 is in the future | refuted; the date is UTC |

Validation at a90b3da39: `python3 -m pytest -q -p no:cacheprovider tests/test_tess_fs4_v2_scale_check.py`, 6 passed;
`--self-test` and `--check` pass; ruff and mypy clean. Planted mutants: the rms half and the r half of the rule each
replaced by a constant, the blank-peak count zeroed, and the factor cut moved to 2, each fail a test.

## Last reviewer

The Advisor read the reconciled head 98ba13a5b with every finding above.

| Finding | Disposition |
|---|---|
| The P-core "holds" on sector 19 is post hoc: the draft set its thresholds with the sector-19 values beside it | survives; the record says the reading describes sector 19 and tests nothing, and names the unrun fresh-sector run as the test |
| The record and the test cite a draft held outside the repository | survives; the draft is committed byte for byte beside this file as `draft-prediction.md` (sha256 0e0e406801b18cc45567d9a5c82027ed3571218c459eca7db944342878cb5e69) |
| The draft's scored set caps v1 at 15 and the script does not | survives; the script applies the cap, and `--check` still matches the committed record, so no sector-19 body lies above it |
| The digest check of the edited results file grepped the full digest only | refuted on rerun; `git grep f46a156a1f4c` finds no citation in gororoba-quantum or gororoba-open |
| CI on 98ba13a5b unread | read: contracts, lint, spelling and types pass; the test shards start at `gh pr ready` |

## Hosted Codex round

One round on b8e952f59, two inline findings.

| Finding | Disposition |
|---|---|
| P1: the two retained-table replays run in the pull-request suite (`ci/pr_checks.sh tests` selects `-m "not audit"`), against the root `AGENTS.md` rule that historical replays run in on-demand gates | survives; both carry `@pytest.mark.audit`; `-m "not audit"` runs the other 4 tests and `-m audit` the 2 replays |
| P1: the serial loop over the two independent CCD evaluations has no recorded timing exemption | survives; reading the tables and evaluating both CCDs measured 1.2 ms (slowest of 20 runs on the build host), under the 100 ms bound, and the comment at the loop records it |

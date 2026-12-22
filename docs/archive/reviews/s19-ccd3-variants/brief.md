# Brief: TESS sector 19 camera 1 CCD 3 background-variant results (PR 1325)

Read first: ~/Projects/gororoba-workspace/AGENTS.md, then ~/Projects/gororoba-workspace/gororoba-quantum/AGENTS.md. Work read-only: change no file except your report; never commit, push, stash, submit to a provider or start a cloud resource; spawn no subagents. You may run git, rg, and python3 with GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 for checks of at most 5 minutes in a scratch directory outside every repository. Your working directory is the worktree of branch tess/s19-ccd3-variants of gororoba-quantum.

Material: `git diff origin/tess/s19-candidate-cross-sector...origin/tess/s19-ccd3-variants` (PR 1325 is stacked on PR 1323). Key files, all under docs/evidence/tess-tglc-star-model/: PREDICTIONS-blind-s19-ccd3-variants.md (written before any pass), blind-s19-ccd3-variants-results.md (results), blind_s19_ccd3_shape.py (shape and forced-amplitude probe), blind_s19_shape.py (the CCD 4 probe it reuses), blind_search_ccd.py (search3, admit3, stage3_background, column_median_subtract, grid7_injections), and the outputs under blind-s19-ccd3/V2k30, V4, V4k3, V4k10 (admission.tsv, thresholds.tsv, injections-grid7.tsv, admit-summary.txt, known-bodies-recovered.tsv, shape/stamps.tsv, shape/summary.txt). Tests: tests/test_tess_blind_s19_ccd3_shape.py, tests/test_tess_blind_search_ccd.py.

## Claims under review (each is a claim; justify or falsify it)

1. Every number and verdict in the results record's Predictions, Thresholds, Forced amplitudes and Peaks tables equals its source file, and each verdict applies the prediction record's own rule. Status: computed. Falsifier: a number that differs from its TSV or summary, or a verdict that uses a different rule than the prediction record states.
2. V-3 and the mechanism: the 80 au over 33 au ratio of median ePSF amplitude per unit factor is 1.016 (V4), 1.007 (V4k3), 0.844 (V4k10), 0.480 (V2k30), and within the V4 family only the temporal-mode count changes, so the completeness fall sits in the temporal modes. Status: inference from computed values. Falsifier: another difference within the V4 family (window, spatial filter, threshold), or a ratio that depends on how copies are selected (all 64 copies per distance, recovered or not).
3. The shape probe stamps each grid7 injection on the same track and flux that search3 grid7 injects (same cube, same per-flux scale, same distance), so its amplitudes and widths describe the searched copies. Status: claimed. Falsifier: any difference between run_task's grid7 branch and the grid7 branch of search_cmd in blind_search_ccd.py.
4. Selection: the prediction record sets no order among challengers, so "V4 family replaces V2k30, V4 and V4k3 not separated" is the strongest reading. Status: interpretation. Falsifier: text in the prediction record that orders challengers or a reading that the data do separate V4 from V4k3.
5. Candidate core 5,7 (column 1433, row 1998, 36.3 au): rank-1 forward peak of its core in all four variants, above its S2 threshold under V2k30, V4 and V4k3; its stamp width over the tile ePSF width under V4 is 0.94 against an injection median of 1.17 and a null median of 2.6. Status: computed. Falsifier: a source file that disagrees, or a selection effect (for example a stamp on a different track than the admitted peak) that would make the width comparison invalid.
6. The V-1 mechanism paragraph is labeled hypothesis and the shape-cut paragraph admits nothing. Status: wording. Falsifier: text that presents either as established.
7. column_median_subtract returns NaN for a column with no finite row without a numpy warning, and ColumnMedianTests fails before the fix. Status: tested. Falsifier: an input shape or NaN pattern where the output differs from np.nanmedian's or a warning escapes.

## Questions to answer

- Does any claim in the results record overstate what the outputs show?
- Any defect in blind_s19_ccd3_shape.py that would change a verdict (task construction, row parsing, summary arithmetic).
- Conjecture where nothing is posited: what makes the reversed maxima under V4 extended (median width 1.66 px), and the cheapest test that separates a real moving body at core 5,7 from an artifact; each with its falsifier.

## Report

Write the report as your final answer. List findings most severe first; each cites file and line or a command with its output, and marks its class (computed, measured, hypothesis). Keep it under 1,200 words.

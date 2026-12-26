# Box-size variants V4bN of the stage 3 background and their measurement record

Tier T3. The change adds the variant names V4b5 to V4b13 to `docs/evidence/tess-tglc-star-model/blind_search_ccd.py` (the
15 by 15 box median of V4 at 5 to 13 pixels; the default background is unchanged) and files the measurements of
`docs/evidence/tess-tglc-star-model/background-box-size/` with the probe that recomputes their tables.

Readers, in order: Gemini 4 Neon at high effort on 3ec9b9d11; OpenCode Iceman on the resolved head 9febf5d6a, on a brief that
carried the 16 dispositions (the paid seat of that order was closed, its weekly allowance spent, and the Iceman row answered
without an effort setting); the Advisor on 9095a6de2 with every finding and disposition. Each reader ran in a detached worktree
of the commit it read, and the worktree was unchanged after each run.

Claims the briefs put under review: the engine change adds the five names and changes no other variant; V4bN applies the V4 steps
in the V4 order at half-width (N - 1) / 2; every branch on the variant name treats V4bN as V4; `score --check` fails on any
difference between the retained tables and their recomputation; the recovered counts take the search's own flag within a rounding
window; every number of RESULT.md equals the table it cites; new-peaks.tsv follows from the trace rule; the sign test is exact;
the reading of "Which size"; the probability attached to three forward peaks; the byte equality of the named variants with the
runs that replaced the half-width at run time; the process-pool rule; the absence of local paths, host names and private text; the
README index sentence.

| # | Reader | Finding | Disposition |
|---|---|---|---|
| 1 | Gemini 4 Neon, high, on 3ec9b9d11 | RESULT.md "1 in 20" is wrong: the three largest maxima of both passes all forward has probability near 1 in 8 under exchangeable passes, and the size and count were chosen after the data | Fixed in 9febf5d6a: the sentence states 1 in 8 and the selection after the data |
| 2 | Gemini 4 Neon, high, on 3ec9b9d11 | The engine sha256 cited for the recomputation (c2bcae274d9e26e8) is not the committed file (9e6a87c71c771200) | Fixed in 9febf5d6a: the record names the file run as not retained and states that the committed file differs in the line breaks of the module docstring alone (syntax trees without it equal, computed) |
| 3 | Gemini 4 Neon, high, on 3ec9b9d11 | The test of score --check passes with the comparison deleted (the changed threshold raised ValueError first) | Fixed in 9febf5d6a: five single-value changes each end in SystemExit "differs from its recomputation"; the mutant now fails |
| 4 | Gemini 4 Neon, high, on 3ec9b9d11 | Four known-body means, 0.145 and "0.15 under R" disagree with the retained two-decimal tables | Fixed in 9febf5d6a: tables/known-body-changes.tsv is recomputed from known-bodies.tsv under --check and RESULT.md quotes it; 0.15 and 0.14 corrected |
| 5 | Gemini 4 Neon, high, on 3ec9b9d11 | trace and largest_peaks read gzipped tables in serial loops over 100 ms | Fixed in d3f405003. The first fix (9febf5d6a) called parallel.ordered_map below its minimum item count, so the reads stayed serial (row 26) |
| 6 | Gemini 4 Neon, high, on 3ec9b9d11 | recovered_at_reference_threshold at 9 px counts a printed 7.167 against 7.1667 (178, unrounded score equals the threshold) | Fixed in 9febf5d6a: above() counts a printed score only beyond ROUNDING; the cell reads 177 |
| 7 | Gemini 4 Neon, high, on 3ec9b9d11 | The retained recovered_shell flags reverse the order of 7 and 9 px (194 against 197) and are omitted | Fixed in 9febf5d6a: column recovered_by_shell and a paragraph of RESULT.md |
| 8 | Gemini 4 Neon, high, on 3ec9b9d11 | trace's NEAR = 4.0 leaves the 5 px cell of (1844, 805) empty though a 7.308 peak lies 4.1 px away | Boundary: NEAR was fixed before the table was read and stays; RESULT.md names the peak and its distance |
| 9 | Gemini 4 Neon, high, on 3ec9b9d11 | PREDICTION.md wording "the session's own record"; README conflates the measured and the named sizes; three unretained statements unmarked | Fixed in 9febf5d6a |
| 10 | Gemini 4 Neon, high, on 3ec9b9d11 | Statistics: the reversed pass rises 2 to 5 percent as the box shrinks, so neither each size's own R nor one numeric threshold is a constant false-alarm level; at null-matched thresholds 9 and 7 px tie near +10 of 256 and 11 px gains 1 or 2 | Fixed in 9febf5d6a: per-core reversed maxima and the 50 largest peaks of each pass are retained, recovery.tsv gains two null scales and the counts at the threshold scaled by each, and the headline and "Which size" of RESULT.md are rewritten |
| 11 | Gemini 4 Neon, high, on 3ec9b9d11 | Claim 9: a third reading of record 5 | Fixed in 9febf5d6a: third reading in "Which size" |
| 12 | Gemini 4 Neon, high, on 3ec9b9d11 | Ten surviving mutants of the new tests; main() subcommands untested | Fixed in 9febf5d6a, 6bc0e8f05 and d3f405003: 26 single-line changes of the engine and the probe, the reader's ten among them, each fail the tests; tables, trace and score run through main() in tests |
| 13 | Gemini 4 Neon, high, on 3ec9b9d11 | Conjecture: core (0, 1) holds the reversed peak (62, 345) and the forward peak (105, 271) and gains most | Fixed in 9febf5d6a as a labeled hypothesis with retained support (that core's reversed maximum rises 34 percent against 4.8 for the median core; five of the nine largest 5 px peaks lie in that corner). Boundary: the per-core injection gain (+27 percent) is not carried, since the retained injection tables hold no core label |
| 14 | Gemini 4 Neon, high, on 3ec9b9d11 | Conjecture: the gain is largest at locally noisy places (correlation with the 15 px score) | Boundary: exploratory correlation, not in the record |
| 15 | Gemini 4 Neon, high, on 3ec9b9d11 | Conjecture: shell thresholds rise unevenly (33 au +12.2 percent) | Fixed in 9febf5d6a: the 33 au figures stand in RESULT.md beside the shell counts |
| 16 | Gemini 4 Neon, high, on 3ec9b9d11 | Remaining work: CCD 4 sweep at 9 and 7 px; corner inspection; retained catalog answers | Fixed in 9febf5d6a: named under Limits as not run; the catalog answers stay unretained and marked so |
| 17 | OpenCode Iceman, on 9febf5d6a | recovered_by_shell counts the shell flags without holding them to the shell scores and thresholds | Fixed in 6bc0e8f05: recovered_by_shell() applies the rule of recovered() to each row's shell score and shell threshold; a flipped flag ends in ValueError (test) |
| 18 | OpenCode Iceman, on 9febf5d6a | new-peaks.tsv is outside --check and cannot be recomputed from the retained tables | Fixed in 6bc0e8f05: --check holds it to the trace of the retained forward peaks (same rows; each cell equal, or under the 50th forward peak of its size where the retained peaks hold none). Boundary: a cell under that floor is bounded, not reproduced |
| 19 | OpenCode Iceman, on 9febf5d6a | No single-value change of thresholds-b*.tsv or peaks-b*.tsv in the tests | Fixed in 6bc0e8f05: one threshold by a unit of its last decimal and the 50th reversed peak each end in SystemExit |
| 20 | OpenCode Iceman, on 9febf5d6a | "matched place in the null" reads stronger than two linear scalings | Fixed in 6bc0e8f05: "at a threshold scaled by either null scale", the scaled threshold named a first-order control, and the shell thresholds named as moving with the null |
| 21 | OpenCode Iceman, on 9febf5d6a | Test notes: above() with NaN; rank at RANK other than 2; body_changes sizes | Refuted: the above() test holds a NaN entry and expects one key; RetainedTables recomputes the retained files at RANK 50 and all five sizes without a patch |
| 22 | OpenCode Iceman, on 9febf5d6a | Test notes: printed text after the write; core-maxima values; stale new-peaks.tsv | Fixed in 6bc0e8f05: both printed texts, the core-maxima values, and new-peaks.tsv (row 18) are asserted |
| 23 | OpenCode Iceman, on 9febf5d6a | Test notes: equal-value ordering in trace; faint leaves the factors replaced after an exception | Boundary: a tie among forward peaks changes only the order of two rows of equal value; faint replaces a module constant in a process that runs the engine once and exits |
| 24 | OpenCode Iceman, on 9febf5d6a | Conjectures: gain by factor; scaled-null gain by shell | Boundary: the by-factor counts stand in the table; a per-shell scaled count is not added (one null scale a shell from one reversed pass) |
| 25 | OpenCode Iceman, on 9febf5d6a | Conjecture: other NEAR-boundary misses | Fixed in 6bc0e8f05: the trace was rerun at radii 3, 4.2, 5 and 6 px; the rows are the same and only the cell named in row 8 changes at 4.2 (RESULT.md says so, marked not retained) |
| 26 | Advisor, on 9095a6de2 | Row 5 is not fixed: ordered_map returns the serial list below 64 items, and tables and trace pass 2 and 5 | Fixed in d3f405003: both calls pass min_items=2; tables for the five sizes and trace were rerun from the command line and the retained tables are unchanged byte for byte |
| 27 | Advisor, on 9095a6de2 | The corner sentence (record 7, added in 9095a6de2 after both readers) concludes from a core median that the variance does not account for the peaks, while the tenth percentile of the same ratio reaches the size of the rise | Fixed in d3f405003: the sentence states the spread within a core (a tenth of the pixels lose a fifth of their variance or more in every core), the small excess of the corner over other cores, and the ratio along the peak tracks as not measured |
| 28 | Advisor, on 9095a6de2 | Row 12 is overstated: two of the reader's ten mutants had not run | Fixed: both run and fail the tests (row 12) |
| 29 | Advisor, on 9095a6de2 | tests/ci has not run since the probe imports parallel | Run on d3f405003 merged with main at 5fe5fbc9b: 300 pass and test_retained_qrng_references_match_the_runtime_ledger fails; main at 5fe5fbc9b gives the same 300 and the same failure without this change |
| 30 | Advisor, on 9095a6de2 | Two sentences of RESULT.md: "the three rows are the same at radii of 3 to 6" (one more cell changes from 5 px); "with the code of this change" (the probe of that run was an earlier revision) | Fixed in d3f405003 |

Checks on d3f405003: the pinned `ruff format`, `ruff check` and `mypy` on the four Python files, `pytest` on
`tests/test_tess_background_box_size.py` and `tests/test_tess_blind_search_ccd.py` (37 pass, 8 skip without the retained cubes),
`background_box_size.py score tables --check`, `scripts/check_markdown_links.py` and `ci/check_us_spelling.py` each exit 0.

Not read by a reader other than the Advisor: prediction record 7 and the corner paragraph of RESULT.md, added in 9095a6de2.

Hosted Codex round on cd7ee8f29: completed with no finding; lint, types and spelling pass on that head.

Correction after the round, by the author from the engine source: a hypothesis paragraph of RESULT.md added in d3f405003 stated
that the CCD-median variance ratio alone raises every snr by 3.1 percent at 7 by 7. The stage 3 snr divides the robust score by
the spread of 24 fixed-track scores pooled over the neighborhood, so a common fall of the variance cancels. The paragraph is
replaced by the statement of that normalization, the robust scores at the new peaks, and two labeled hypotheses with their
falsifiers.

The Advisor read the replacement at 7238916cb and found three sentences that outran the numbers; each is fixed in the commit after
it. The trials hypothesis cited 7 by 7 alone, while the growth from the 10th to the 100th peak reads 1.10, 1.19, 1.26 and 1.45 at
the four sizes against 1.29 from the model: the paragraph now states all four and is marked not decided. "A threshold scaled with
the null is the matched comparison" contradicted that hypothesis, under which the shift at the threshold is half the scale the
null-scaled columns apply: the sentence is removed. "The robust score moves little" left out (1844, 805), whose robust score
rises 13 percent: the paragraph gives all three peaks and names the 15 by 15 values as those of the best track up to 2 pixels
away. The premise of row 27, a conversion of variance ratios to snr percent by an inverse root, is superseded by the same source:
each bin's score is scaled by its frame's spread and snr by the null spread, and the record carries no such figure.

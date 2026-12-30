# Brief: TESS sector 19 candidate cross-sector test (PR 1323) and fast-mover preparation (PR 1324)

Read first: ~/Projects/gororoba-workspace/AGENTS.md, then ~/Projects/gororoba-workspace/gororoba-quantum/AGENTS.md. Work read-only: change no file except your report; never commit, push, stash, submit to a provider or start a cloud resource; spawn no subagents. You may run git, rg, and python3 with GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 for checks of at most 5 minutes in a scratch directory outside every repository. Your working directory is the worktree of branch tess/s19-candidate-cross-sector of gororoba-quantum.

Material:
- PR 1323: `git diff origin/main...origin/tess/s19-candidate-cross-sector`; the key files are docs/evidence/tess-tglc-star-model/PREDICTIONS-blind-s19-candidate-cross-sector.md (prediction, written before the run), docs/evidence/tess-tglc-star-model/blind-s19-candidate-cross-sector-results.md (results), docs/evidence/tess-tglc-star-model/blind_s19_cross_search.py (search, follow-up, injections), docs/evidence/tess-tglc-star-model/blind_s19_cross_data.py (cutouts and family), tests/test_tess_blind_s19_cross_search.py, and the outputs under docs/evidence/tess-tglc-star-model/blind-s19-candidate/cross-sector/.
- PR 1324: `git diff origin/main...origin/tess/s19-fast-movers`; key files docs/evidence/tess-tglc-star-model/PREDICTIONS-fast-movers-s19.md, docs/evidence/tess-tglc-star-model/fast_mover_margins.py, docs/evidence/tess-tglc-star-model/fast_mover_trailing.py, docs/evidence/tess-tglc-star-model/fast-movers/margins.tsv. Read them with `git show origin/tess/s19-fast-movers:PATH`.

## Claims under review (each is a claim; justify or falsify it)

1. The results record's verdicts follow from the outputs: X-2 holds (no sector 59 peak above R59 = 5.0046 has p73 <= 0.001; minimum 0.040) and X-1 fails (11 of 16 at 0.72 e/s, 1 of 16 at 0.36 e/s). Status: computed. Support: cross-sector/59-1-4/peaks-*.tsv, threshold.txt, injections-*.tsv, cross-sector/73-1-*/followup-index*.tsv. Falsifier: any number in the record that differs from its TSV, or a verdict that contradicts the prediction record's stated rule.
2. The follow-up p73 is a valid single-track p-value with a Bonferroni factor: rank of the forced score among 1,000 random family-shaped tracks, smallest over a peak's members times their count. Status: computed. Support: followup_cmd, rank_p_value, peak_p73 in blind_s19_cross_search.py. Falsifier: the random tracks differ in construction from the member tracks (a different forced-score window, offset, or coverage rule), or the p-value floor exceeds 0.001 so the threshold is unreachable.
3. The chunked trial builder (commit c3c13517c) equals the old per-member loop bit for bit, and dropping all-NaN bins (7ac78a766) changes only the orbit split and no finite bin. Status: computed. Support: ChunkedTrialsTest, LoadDirTest. Falsifier: an input where order, rounding or the first-seen reordering differs.
4. The bound section's arithmetic: a line through (0.36, 1/16) and (0.72, 11/16) crosses one half near 0.61 e/s and gives recovery 0.3 to 0.57 over 0.5 to 0.65 e/s; the odds factor lies between about 0.43 and 1. Status: inference. Falsifier: recomputation, or a step that does not follow.
5. The refactor in ec4ae0081 (_forced_scorer shared by followup and inject73) leaves followup's output unchanged. Status: hypothesis (a byte-identity rerun is running). Falsifier: any behavior change visible in the diff.
6. PR 1324: margins are rounded up to multiples of 8 from the measured one-sided reach, and 30 au rim reach of 97.7 columns exceeds stage 3's MARGIN_COLUMNS of 80. Status: computed. Support: fast-movers/margins.tsv, fast_mover_margins.py. Falsifier: a margin below its measured reach, or a reach computed from a different velocity set than the record states.
7. Every seed comes from the QRNG draw docs/evidence/anu_qrng/draw-2026-12-21T032937Z.json with its index cited, each index used once across both PRs and CCD 3 (index 0 CCD 3 null, 1 and 10 sector 73 nulls, 2 to 9 fast-mover permutations). Status: claimed. Falsifier: a reused index or an uncited seed.

## Questions to answer

- Does any claim in the results record overstate what the outputs show (for example "bound" versus "test", or the sector 19 contamination hypothesis presented as fact)?
- Any defect in the search or follow-up code that would change a verdict.
- Conjecture where nothing is posited: a structure in the sector 59 forward and reversed tails, or a cheaper decisive test of the candidate than more sectors; each with its falsifier and cheapest test.

## Report

Write the report as your final answer. List findings most severe first; each cites file and line or a command with its output, and marks its class (computed, measured, hypothesis). Keep it under 1,200 words.

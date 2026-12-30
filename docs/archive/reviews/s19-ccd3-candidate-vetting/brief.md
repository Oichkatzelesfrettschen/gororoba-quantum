# Brief: in-sector vetting of the TESS sector 19 camera 1 CCD 3 peak at core 5,7 (PR 1332)

Read first: ~/Projects/gororoba-workspace/AGENTS.md, then ~/Projects/gororoba-workspace/gororoba-quantum/AGENTS.md. Work read-only: change no file except your report; never commit, push, stash, submit to a provider or start a cloud resource; spawn no subagents. You may run git, rg, and python3 with GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 for checks of at most 5 minutes in a scratch directory outside every repository. Your working directory is the worktree of branch tess/s19-ccd3-candidate-vetting of gororoba-quantum.

Material: `git diff origin/main...origin/tess/s19-ccd3-candidate-vetting`. Key files, all under docs/evidence/tess-tglc-star-model/: PREDICTIONS-blind-s19-ccd3-candidate-vetting.md (commit 159188904, pushed before the run), blind-s19-ccd3-candidate-vetting-results.md (results), blind_s19_ccd3_vet.py (probe), blind_s19_ccd3_shape.py (work list and track geometry it reuses), PREDICTIONS-blind-s19-ccd-stage3-vetting.md (the segment rule), blind_s19_ccd_vet.py (the CCD 4 segment probe), blind_search_ccd.py (stage3_background, matched_filter, score_images, huber_kappa), and the outputs under blind-s19-ccd3/vetting/ (segments.tsv, controls.tsv, track.tsv, known.tsv, summary.txt, sb-ident.json.gz). Test: tests/test_tess_blind_s19_ccd3_vet.py.

## Claims under review (each is a claim; justify or falsify it)

1. Every number and verdict in the results record's table equals its source file, and each verdict applies the prediction record's own rule. Status: computed. Falsifier: a number that differs from segments.tsv, controls.tsv, known.tsv or summary.txt, or a verdict under a rule the prediction record does not state.
2. segment_scores and verdict reproduce the rule of PREDICTIONS-blind-s19-ccd-stage3-vetting.md and the arithmetic of blind_s19_ccd_vet.py (six segments, three per orbit split at the largest time gap, T_s = sum u / sqrt(kappa sum W), at least 5 of 6 positive and largest positive share at most 0.40). Status: claimed, unit-tested. Falsifier: any difference in segment edges, masking, normalization or the share definition.
3. The null maxima, injections and the peak are scored on the same statistic and the same tracks as the shape probe uses, so p0 and p1 calibrate the rule for this peak. Status: claimed. Falsifier: a track, cube direction or background that differs between groups, or a selection that makes the null group unlike the peak (for example nulls selected by a different statistic).
4. The off-track control (eight origins at 10 px, same velocity) and the stationary-pixel control (score of a fixed pixel over all bins, at the six segment-midpoint pixels, against the core's 99th percentile) test what the record says they test: extended structure and a stationary source. Status: interpretation. Falsifier: a geometry error (pixel offsets in the wrong frame, midpoint bins off the track) or a reading under which a stationary source could pass VF-1.
5. VK: no catalogued body matches the track; sb_ident is geocentric, and at 36.3 au TESS's parallax is below a pixel, while for main-belt bodies it is not, which the record handles with a Horizons query from TESS for 2010 GV78. Status: computed and exploratory. Falsifier: a parse error in known (RA/Dec forms, rate ratio), an epoch-time conversion error (BTJD to UTC), or a body the eight epochs miss between them that could match the track's rate.
6. The exploratory section is labeled as run after the outcomes were read, and claims nothing it does not measure: robust-score rank (2 of 64 nulls at or above), per-bin profile, and the bin-0 recomputation. Status: wording and computed. Falsifier: a claim stated as predicted, or a number that segments.tsv does not support.
7. The verdict sentence: the peak survives by the registered rule while the segment pass carries no weight, and only the sector 59 and 73 stacks can separate a faint mover from a noise maximum. Status: interpretation. Falsifier: an in-sector check already in the data that would separate them.

## Questions to answer

- Does any sentence of the results record overstate what the outputs show?
- Any defect in blind_s19_ccd3_vet.py that would change a verdict.
- Conjecture where nothing is posited: why does the robust statistic rank this peak below two null maxima while the search's snr statistic ranks it above all 64, and what is the cheapest check that decides which ranking to trust; each with its falsifier.

## Report

Write the report as your final answer. List findings most severe first; each cites file and line or a command with its output, and marks its class (computed, measured, hypothesis). Keep it under 1,200 words.

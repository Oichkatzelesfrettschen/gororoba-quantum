# Brief: second pass on PR 1332 after round one (fix diff f51ba972d..65b89ec1e)

Read first: ~/Projects/gororoba-workspace/AGENTS.md, then ~/Projects/gororoba-workspace/gororoba-quantum/AGENTS.md. Work read-only: change no file except your report; never commit, push, stash, submit to a provider or start a cloud resource; spawn no subagents. You may run git, rg, and python3 with GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 for checks of at most 5 minutes in a scratch directory outside every repository; the network is not needed. Your working directory is the worktree of branch tess/s19-ccd3-candidate-vetting of gororoba-quantum.

Material: `git diff f51ba972d..65b89ec1e` and `git log --oneline f51ba972d..65b89ec1e`. Files under docs/evidence/tess-tglc-star-model/: blind_s19_ccd3_vet.py (per-bin table, comet query, Horizons crossings, name parser), blind-s19-ccd3/vetting/ (track-bins.tsv, crossings.tsv, known.tsv, summary.txt), blind-s19-ccd3-candidate-vetting-results.md (revised), PREDICTIONS-blind-s19-ccd3-null-scale.md (commit d1b0079a3, pushed before its run), blind_s19_ccd3_null_scale.py, blind-s19-ccd3-null-scale-results.md, blind-s19-ccd3/null-scale/null-scale.tsv, PREDICTIONS-blind-s19-ccd3-cross-sector.md (commit 31cc403ab, before any fetch), blind_s19_candidate_family.py (candidate selector), blind-s19-ccd3/cross-sector/family-census.tsv and family-samples.tsv. Review record: docs/archive/reviews/s19-ccd3-candidate-vetting/reconciliation.md. Tests: tests/test_tess_blind_s19_ccd3_vet.py, tests/test_tess_blind_s19_ccd3_null_scale.py.

## Claims under review (each is a claim; justify or falsify it)

1. Each round-one finding's disposition in the reconciliation matches the diff. Status: claimed. Falsifier: a disposition the diff does not carry out.
2. The null-scale probe reproduces the search's null: it reaches empirical_null through search_core with the search's own cube, tracks and window, replaces only the search engine (whose output the null does not read), and evaluates the null at the right map pixel. NS-0 (registered snr reproduced to 1e-3 at five points) is the check. Status: computed. Falsifier: a path by which the replaced engine or the pixel index could pass NS-0 while misplacing the null, or a seed reference that resolves to a value other than the ledger's.
3. The null-scale results state each verdict by the record's own limits (5 percent CV; 5 percent at 200 tracks; ordering under 200 tracks) and the table equals null-scale.tsv. Status: computed. Falsifier: a number that differs or a verdict under a different rule.
4. The cross-sector record is written before any data and fixes a decidable test: footprint from family-samples.tsv, a joint statistic J = (S59 + S73)/sqrt(2) maximized over the family, a null of independent per-sector offsets, single injections, J-1, J-2 and the discovery standard. Status: design. Falsifier: a free choice left to after the data (a threshold, a null size, a family cut, a background), a null that keeps the cross-sector coherence a body carries, or a statistic whose null distribution the stated null does not sample.
5. The family selector leaves the CCD 4 default unchanged and the census numbers in the record equal the TSVs. Status: computed. Falsifier: a default that differs from the old constants, or a census number that the TSVs do not give.
6. The crossings table covers only bodies near the track at the eight epochs, as the results now say. Status: wording. Falsifier: a sentence that claims more.

## Questions to answer

- Any defect in the new code (name parser, Horizons parsing, per-bin table, null probe) that would change a stated number.
- Is the offset-track null of the cross-sector record calibrated for the maximum of J over a family whose members share pixels (correlated trials)? Conjecture where nothing is posited, with its falsifier and cheapest check.

## Report

Write the report as your final answer. List findings most severe first; each cites file and line or a command with its output, and marks its class (computed, measured, hypothesis). Keep it under 1,200 words.

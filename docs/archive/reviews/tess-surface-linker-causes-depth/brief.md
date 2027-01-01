# Brief: a surface linker, the causes of reversed peaks and the ZTF depth on the targets' sky

Read first: the workspace AGENTS.md, then AGENTS.md of the worktree you start in. Work read-only: edit no tracked file and add no file to the
worktree; never commit, push, stash, submit to a provider, run a publisher script or start a cloud resource; spawn no subagents. Read no
credential, key, token or login file and nothing of the private
documents repositories. Run code and tests: interpreter $PYTHON with PYTHONDONTWRITEBYTECODE=1 CUDA_VISIBLE_DEVICES= OMP_NUM_THREADS=1;
tests `$PYTHON -W ignore -m pytest -q -p no:cacheprovider tests/test_tess_surface_link.py tests/test_tess_reversed_peak_causes.py
tests/test_tess_ztf_second_stage_sky.py tests/test_tess_blind_s19_ccd3_vet.py`; readings `$PYTHON -W ignore
docs/evidence/tess-tglc-star-model/X.py report --check` for X in surface_link_read, reversed_peak_causes, ztf_second_stage_sky. The host is
busy: one process at a time, each under 5 minutes, scratch files under TMPDIR. Draw no new random numbers.

Material: the git worktree you start in, commit ecf38291b of gororoba-quantum; the first reader read 8d9d6e833, and `git diff 8d9d6e833..HEAD` is what answered it; the change is `git diff origin/main...HEAD`. All paths below are under
docs/evidence/tess-tglc-star-model/. The search finds slow Solar System bodies by adding shifted TESS images; a reversed pass is a null.

## Claims under review (each is a claim, not a fact; justify or falsify it)

1. At the threshold that gives 42 chance links in 750,000 pairs, a linker on two whole score surfaces keeps 0.867 of planted pairs of score 5
   to 6.5 where the present linker keeps 0.810, and 0.834 against 0.983 of brighter ones. Status: computed. Support: surface_link_read.py,
   surface-link/reading.txt. Falsifier: the two are not compared at equal chance, or planted and real pairs are fitted differently.
2. The joint bar (chi-square under 3 or loss at most 6.88) was fixed before the 1,000,000 rolled pairs were read, and it lets in no more
   chance pairs than the present linker there, also on the places not met before. Status: computed. Support: PREDICTIONS-surface-link.md and its git history, the
   function `rolled`, surface-link/pairs-ccd4-rolled.npz. Falsifier: the order of commits, or a dependence between the sets that makes 54
   against 57 empty.
3. One null scale pooled over all trials is 1.12 to 1.15 times too small for the far trials of the highest reversed peaks, and this is the
   main cause of their excess beyond 70 au; stars on the path are a small second cause. Status: computed. Support: reversed_peak_causes.py,
   reversed-peak-causes/RESULT.md. Falsifier: a third cause that the same tables show, or a test that holds by construction.
4. ZTF stacks are as deep on their targets' sky as in the null cells beside them: 0.650 against 0.631 of planted bodies pass. Status:
   computed. Support: ztf_second_stage_sky.py, ztf-second-stage/SKY.md, sky.txt. Falsifier: an error in the patch reading that its control
   cannot see, or a bar taken from the wrong cells.
5. Of two null cells above the bar one is a single night and one is fixed sky, and the second falls below the mean of its null cells once each night gives up the flux that other nights show at its place. Status: computed. Support: `name_of`, `other_nights`, `without_sky`,
   ztf-second-stage/sky-cells.tsv. Falsifier: the classes depend on a choice made after the numbers were seen.
6. 2018 PO175 in the known-body gate leaves its verdict undecided, and the vetting script refuses an answer older than the closing date.
   Status: computed. Support: known-body-gate/, blind_s19_ccd3_vet.py and its test.

## Findings so far

The rows 1a to 11 of [reconciliation.md](reconciliation.md).

## Questions to answer

- Check each row marked Fixed against the fix diff, and test the evidence of each Boundary row. Report a settled finding again only with new
  evidence. Then read the whole change for what the first reader did not find.
- Defects: code, claims and records, with file:line. Recompute at least three numbers of each RESULT.md from the retained tables.
- Each README or RESULT sentence that no retained table carries.
- Is each derivation right: the loss of a pair, the error of a difference of paired shares, the scale of a shell null?
- What is the weakest prediction of each record, and what was not asked that would change a conclusion?
- Conjectures the tables suggest and no record states, each with its falsifier and cheapest test.

Report ranked by consequence, every claim tied to a file:line or a command with its output, each marked proved, computed, measured or
hypothesis. Print it as your answer, under 150 lines. Stop each shell job you left in the background, then end with a last line
`VERDICT: proceed` or `VERDICT: fix first`.

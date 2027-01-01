# Brief: a lost body in single Subaru exposures of 2016

Read first: WORKSPACE/AGENTS.md, then AGENTS.md of the worktree you start in. Work read-only: edit no tracked file and add no file to the
worktree; never commit, push, stash, submit to a provider, run a publisher script or start a cloud resource; spawn no subagents. Read no
credential, key, token or login file (~/.ssh, ~/.config, ~/.aws, ~/.oci, ~/.netrc, any auth.json or .env) and nothing of the private
documents repositories. Run code and tests: interpreter PYTHON with PYTHONDONTWRITEBYTECODE=1 CUDA_VISIBLE_DEVICES= OMP_NUM_THREADS=1;
tests `PYTHON -W ignore -m pytest -q -p no:cacheprovider tests/test_tess_ab309_hsc_frames.py`;
reading `PYTHON -W ignore docs/evidence/tess-tglc-star-model/ab309_hsc_frames.py report --check`. The host is
busy: one process at a time, each under 5 minutes, scratch files under TMPDIR. Draw no new random numbers.

Material: the git worktree you start in, a commit of gororoba-quantum; the change is `git diff origin/main...HEAD`. All paths below are under
docs/evidence/tess-tglc-star-model/. The search finds slow Solar System bodies by adding shifted TESS images; a reversed pass is a null.

The images themselves (WORK) stay on the host and are not part of the material: judge code, tables and records.

## Claims under review (each is a claim, not a fact; justify or falsify it)

1. (2015 AB309) stands within 0.1 arcsec of the best ZTF orbit in 21 single Subaru exposures of three nights of 2016, and the catalogued place, 12 arcsec away,
   is empty. Status: measured. Support: ab309_hsc_frames.py, ab309-hsc-frames/, ab309-hsc-frames-results.md. Falsifier: a home box treated otherwise than a control
   box, a star or the body's own trace in the mask, an error of time (UTC, TAI, TDB), of aberration or of the observer's place that the agreement hides.
2. Prediction, nulls and planted bodies were committed before the home boxes were read. Support: commits d9d44dcfa, 2267fba91 and the one after. Falsifier: the order, or an undisclosed
   choice after a number was seen.
3. HF-4 and HF-6 fail because the mask of a bright star cuts into the body in the late z group. Support: centers.tsv, column under_a_source. Falsifier: another cause that
   the tables show.
4. The fitted errors and the offsets by night support the statement on positions. Falsifier: east and north offsets that the record misstates.
5. IMAGE-SOURCES.md and the README entry say what was measured and no more; no login, cookie or account name stands in the change.

6. One orbit through 21 published, 21 Subaru places and one place for each stack fits with chi-square 33.5 in 82 terms; the fit without a stack lands 4.1 and 1.1 arcsec from the ZTF orbit, at errors of 2.1
   and 1.0. Support: stage orbit, orbit-fits.tsv, orbit-residuals.tsv, published.tsv; prediction HO-1 to HO-3 in commit e799466cd, before the run. Falsifier: an error in the fit, the covariance, or the wording.
7. The repairs after opening change no verdict and are disclosed in full: compare commits 2267fba91, dcd499cb7 and HEAD.
8. The program is as fast as its work allows without a change of result: separable filter, polynomial plate map with its own error check, FITS sections, one read for three jobs, worker memory kept by
   glibc. Falsifier: a cheaper form that gives the same tables; name it and its expected gain.

## Questions to answer


- Defects with file:line in code, tests, claims and records. Recompute at least three numbers from the retained tables.
- Is the derivation right: flux scale, variance, the spread factor, the floor, the box as a maximum, the parallax from Subaru?
- The weakest prediction; what was not asked that would change the conclusion; the cheapest further test that could still refute claim 1.

Report ranked by consequence, every claim tied to a file:line or a command with its output, each marked proved, computed, measured or
hypothesis. Print it as your answer, under 100 lines. Stop each shell job you left in the background, then end with a last line
`VERDICT: proceed` or `VERDICT: fix first`.

The findings of the first pass and their dispositions, which the brief carried here, stand in [reconciliation.md](reconciliation.md).

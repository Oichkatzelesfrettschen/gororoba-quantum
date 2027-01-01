# Brief: a lost body in Pan-STARRS exposures, and a ZTF stack on a TESS peak

Read first: WORKSPACE/AGENTS.md, then AGENTS.md of the worktree you start in. Work read-only: edit no tracked file and add no file to the
worktree; never commit, push, stash, submit to a provider, run a publisher script or start a cloud resource; spawn no subagents. Read no
credential, key, token or login file (~/.ssh, ~/.config, ~/.aws, ~/.oci, ~/.netrc, any auth.json or .env) and nothing of the private
documents repositories. Run code and tests: interpreter PYTHON with PYTHONDONTWRITEBYTECODE=1 CUDA_VISIBLE_DEVICES= OMP_NUM_THREADS=1;
tests `PYTHON -W ignore -m pytest -q -p no:cacheprovider tests/test_tess_ab309_ps1_warps.py`;
reading `PYTHON -W ignore docs/evidence/tess-tglc-star-model/ab309_ps1_warps.py report --check`. The host is
busy: one process at a time, each under 5 minutes, scratch files under TMPDIR. Draw no new random numbers.

Material: the git worktree you start in, a commit of gororoba-quantum; the change is `git diff origin/main...HEAD`. All paths below are under
docs/evidence/tess-tglc-star-model/. The search finds slow Solar System bodies by adding shifted TESS images; a reversed pass is a null.

The first reader read 6a2898ae6; `git diff 6a2898ae6..HEAD` answers it. Findings and dispositions stand at the end.

## Claims under review (each is a claim, not a fact; justify or falsify it)

1. The ZTF source of 2018 and 2019 is the published body (2015 AB309): on its orbit the early Pan-STARRS exposures read S 9.95 against a largest control cell
   of 5.08, and the catalogued orbit reads 0.05. Status: measured. Support: ab309_ps1_warps.py, ab309-ps1-warps/, ab309-ps1-warps-results.md. Falsifier: a
   control that is easier than the home cell (coverage, family spread, weight floor), a leak of the body or of a star into it, a step that
   favors the home cell, or trials not counted.
2. The prediction was fixed before any pixel at the place was read, and nulls and planted bodies before the home cell. Support: git history of
   PREDICTIONS-ab309-ps1-warps.md, commits 21c1c5127, e7c0b4596, 95e5a5a74, f81a865b2. Falsifier: the order of commits, or a choice made after a number was seen
   that the record does not say.
3. The catalogued orbit at 0.05 tells against it: it is one track, while its uncertainty is large. Is the comparison fair as worded?
4. The Gaussian filter loses 0.36 mag on real stars, which brings r 22.85 to 22.5. Support: stars_stage, stars.tsv. Falsifier: saturation, sky, or the
   zero point FPA.ZP and EXPTIME used wrongly.
5. That both surveys pick orbits 1.6 arcsec apart in 2010 out of a family of 19 arcsec is agreement by itself. Falsifier: the family's density is concentrated there.
6. IMAGE-SOURCES.md: each measured figure and each "open" or "account" entry.
7. With any one night left out the home cell stays above all 160 control cells (16 of 16), the halves by nights read 8.44 and 5.34, and the stacked source is as
   wide as a star to 1.17. Support: nights_stage, nights.tsv, profile.tsv, PW-6 to PW-8 (written in fdf6c17bd before the run). Falsifier: a dropped night that still enters, or a bar read on other terms.
8. The camera 3 CCD 2 peak reads noise in a ZTF stack too shallow to exclude it. Support: blind-s19-cam3-ccd2-ztf-stack-results.md and its folder; nulls committed in 6603c25b2 before the cell was opened.
9. The field `cam3` in blind_s19_ccd3_ztf_stack.py changes no reading of the fields before it (MEASURED split into MEASURED and PAIRED, `asked`).

## Questions to answer

- Defects with file:line in code, tests, claims and records. Recompute at least three numbers from the retained tables.
- Is the derivation right: weights, the color terms, the spread factor, the floor of 0.25, the reference median, the clip at 5 scatter?
- The weakest prediction; what was not asked that would change the conclusion; the cheapest further test that could still refute claim 1.

Report ranked by consequence, every claim tied to a file:line or a command with its output, each marked proved, computed, measured or
hypothesis. Print it as your answer, under 120 lines. Stop each shell job you left in the background, then end with a last line
`VERDICT: proceed` or `VERDICT: fix first`.

The findings of the first pass and their dispositions, which the brief carried here, stand in [reconciliation.md](reconciliation.md).

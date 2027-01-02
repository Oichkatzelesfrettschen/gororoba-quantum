# Brief: a body named by an old orbit in seven later seasons, its lock to Neptune, and a findings table

The reader worked read-only in a worktree of the commit, with the tests, the two `--check` runs and a shell. It was told to read no credential file and no private repository.

Material: the worktree you start in, a commit of gororoba-quantum; the change is `git diff origin/main...HEAD`. Paths below are under docs/evidence/tess-tglc-star-model/. The ZTF images stay on the host and are not part of the material: judge code, tables and records.

## Claims under review (each is a claim, not a fact; justify or falsify it)

1. In each of the seven seasons from 2019-20 to 2025-26 a body stands within three errors of the place that an orbit of data before 2020 names, and no one night, no one filter and no sum of misplaced nights makes it. Support: ab309_ztf_seasons.py (score, orbit, apart stages), ab309-ztf-seasons/, ab309-ztf-seasons-results.md. Falsifier: a home box treated otherwise than a control box, a residue fixed to sky or detector that the sum along the track keeps, an offset stack that is easier to pass than it looks, an error of time or observer's place.
2. The errors given to the places are too small by 1.8 to 1.9 in most seasons, and not in 2021-22 alone. Support: quarters.tsv, halves.tsv, the function quarters. Falsifier: a way of cutting or of picking the peak within 3 arcsec that makes such a scatter by itself; an error in the chi-square.
3. The orbit through all seasons is locked 3:2 with Neptune, for states up to ten errors away; the published places alone do not decide it. Support: ab309_resonance.py, resonance.txt. Falsifier: an error in frame, units, masses, step, in the angle or in the rule for a swing.
4. findings.tsv says what its records say. Support: tests/test_tess_findings_ledger.py and two rounds of reading. Falsifier: open 15 rows of your choice, none of records whose name holds ab309, and report each that misstates its record.
5. The statement on the count of places, the two theorem notes in prior-search-methods.md and the new lines of IMAGE-SOURCES.md are true and claim no more than they carry.

An earlier reader of an older head found: the middle of a season counted unused images (fixed); a swing judged by gaps in the angle (fixed, now an unwrapped angle); states on one side of the orbit only (fixed, both sides and ten errors); six ledger rows misstated (all 272 read again); the theorem notes overstated (rewritten). Its claim that 2021-22 alone is at fault was not confirmed: see claim 2.

## Questions to answer

- Defects with file:line in code, tests, claims and records. Recompute at least three numbers from the retained tables.
- What was not asked that would change a conclusion; the weakest prediction; the cheapest further test that could still refute claim 1.

Report ranked by consequence, every claim tied to a file:line or a command with its output, each marked proved, computed, measured or hypothesis. Print it as your answer, under 100 lines. Stop each shell job you left in the background, then end with a last line `VERDICT: proceed` or `VERDICT: fix first`.

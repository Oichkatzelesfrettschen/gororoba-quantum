# Adversarial review brief, third pass: the forced read of a bundled family in the TESS cross-sector tool

You are reviewing a change to a public research repository. Read it to break it. Report findings ranked by
consequence, each with file, line, the input or state that triggers it, and the class of your evidence (computed,
read in source, or hypothesis). Do not report style. An earlier reader's findings and their dispositions are
listed below; do not repeat a resolved finding unless its fix is wrong.

## Rules

- Work in the repository root (a detached git worktree of the reviewed commit). Edit no tracked file, start no subagent,
  open no credential file, and make no network request: run no `fetch` command of the tool and nothing that
  contacts mast.stsci.edu, ssd.jpl.nasa.gov or tess.mit.edu. Use no GPU.
- You may run: `git diff origin/main...HEAD`, `git log`, `rg`, `cat`, and
  `GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 python3 -m pytest -q -p no:cacheprovider tests/test_tess_blind_s19_cross_data.py tests/test_tess_blind_s19_cross_search.py`,
  and small read-only Python snippets with that interpreter that import the changed modules from
  docs/evidence/tess-tglc-star-model.

## Target

`git diff origin/main...HEAD` (seven commits). Files under docs/evidence/tess-tglc-star-model:
blind_s19_cross_data.py, blind_s19_cross_search.py (new: bundle_best, bundle_exclusion, place_p_value,
bundle_places, forced_cmd, inject1_cmd), blind_s19_candidate_family.py (one registry row),
PREDICTIONS-blind-s19-cam3-ccd2-cross-sector.md, README.md (one paragraph); tests/test_tess_blind_s19_cross_data.py,
tests/test_tess_blind_s19_cross_search.py.

## Dispositions of the first reader's findings

1. `inject` put 16 tracks of a bundled family on one patch: survives. The record now uses `inject1`, one track
   per copy of the cube at 16 displaced places; `inject` is unchanged for the first candidate.
2. `empirical_null` over a 9 by 7 window with a 101 px pooling box: survives. The record now uses `forced`, whose
   normalization pools over the whole cutout and whose p-value is a rank among places of that cutout.
3. Outcomes not exclusive, NaN unspecified: survives. The record lists four outcomes in order of precedence.
4. `fetch_tile` shadowed the requested size with the archive byte count: survives, fixed with a test that fails
   before the fix.
5. Places moved by 20 rows within the filter footprint: survives; the `shifted` command is removed.
6. The bound interval was where every corner is bound: survives; `bound` prints both intervals and the record
   states both.
7. Options without a value were ignored: survives; the command line rejects them.
- Boundary, stated in the pull request: the sampler census uses the TESS velocity at mid time; `horizons_table`
  does not check a cached table's span.

## Dispositions of the second reader's findings

1. No outcome for a rank that is not finite: survives, fixed. `outcome(p, p_rev, plain_hits)` is total and tested;
   `forced` prints it.
2. The exclusion used member midpoints only: survives, fixed. `bundle_exclusion` takes the largest spread of the
   members' stacked pixels in one bin; the constant 5 px stays as a margin for the kernel and the patch.
3. The saved family holds members that fail the 1 px neighbor rule: boundary. The record says the family is saved
   whole, that the count is recorded and reported, and that a gap lowers power and leaves the rank as it is.
4. `inject1` uses 16 exact member tracks at 16 fixed places: boundary, stated in the record as an upper estimate.
5. Exchangeability is assumed and the normalization pools over a box wider than the cutout: boundary, stated. The
   record calls p a screen, not a calibrated probability, and reports place scores by ring (flat on three
   stand-ins).
6. A midpoint on the border scored where `_forced_scorer` gives none: survives, fixed (`interior`).
7. Footprint numbers come from a 625-point grid at daily times: survives; the record says so.
- After those fixes a rehearsal on sector 19 pixels with a bundle shaped like the sector 20 family (exclusion
  15 px, 1,440 places) recovered 0, 5, 10 and 16 of 16 injections at 0, 0.26, 0.40 and 0.50 e/s; the record's
  power prediction Z-1 now follows it, and the record states that the read is one-sided.

## Claims, each with its support and what would refute it

1. `bundle_best` returns, at offset (dx, dy), the largest score over members of the score map of each member's
   trial at (member midpoint + offset), NaN where no member has a score. Support: unit tests. Refuted by an axis
   swap, an off-by-one between offset and index, or a member whose midpoint the unique-centers step drops.
2. `bundle_places` computes a member's score as `_forced_scorer.forced` does (same normalization, same 3 by 3
   maximum, same coverage rule), forward and time reversed. Refuted by a difference from `forced` that changes a
   score, or by a wrong time reversal (compare `_search_pass`).
3. `place_p_value` ranks a place among places farther than the exclusion, and the exclusion
   (`bundle_exclusion`: 3 + 2 + the largest spread of the members' stacked pixels in one bin) is wide enough that
   a point source at the place adds no flux to a null place. Refuted by a geometry in which an injected source at one place raises the score of a
   place outside its exclusion (kernel half 5 px, Gaussian sigma 0.8 px, 3 by 3 maximum, the shift sequences of
   other members).
4. `inject1_cmd` injects exactly one track per cube copy, at the place it then reads, and its recovery count is
   the count of p at or below 0.01. Refuted by an offset sign error between the injected track and the read place,
   or by a place of `INJECT_PLACES` whose track or 24 px null square leaves a 126 by 77 cutout whose family midpoints
   sit near (63, 38) and whose tracks span 60 columns and 11 rows.
5. The prediction record matches the code: the statistic, the exclusion, the rank formula, the power definition,
   the four outcomes (exhaustive, ordered), and each number it quotes from a tracked table. Refuted by a mismatch,
   an outcome no rule covers, or a choice left open that can be made after seeing the data.
6. The rank p-value is valid under the stated hypothesis and the record states that hypothesis's limits. Name
   the largest way the family's place is not exchangeable with the other places of the cutout.
7. The `fetch_tile` fix restores the first candidate's tile metadata exactly (compare origin/main).

## Questions

- What is the weakest prediction of the record now, and what would make it decidable?
- The rehearsal ran on sector 19 pixels with a family that is a single trial there. Which of its numbers should
  not be expected to carry over to sector 20, and in which direction?
- Is p at or below 0.01 on one cutout with a time-reversed control a defensible standard for "survives" as the
  record uses that word (a route to more data, not a claim of a body)?
- What is missing: a control not run, a statement wider than its evidence, an input never read?

- Is Z-1 as revised a prediction that can fail, or do its intervals (at least 12 of 16 at 0.50 e/s, 6 to 14 at
  0.40, 1 to 9 at 0.26, at most 2 without injection) admit nearly every result? Is the read worth one request,
  given that the record itself says a peak that is not seen moves the odds by less than a factor of three?

# Short-arc asteroid search on 3-day stacks, sector 19

A blind shift-and-add of 3-day windows recovers catalogued main-belt asteroids in the star-subtracted sector 19 cubes of
camera 1, and a rule that merges duplicate tracks keeps the unmatched share under 10 percent on rows 3 to 5 of CCD 4
cores. Row 5 is the confirmatory pass: its prediction P7 is committed before the row is searched, and with the rule it
recovers 117 of 149 eligible body-core pairs (0.785) and leaves 13 of 316 tracks unmatched (0.041). Every earlier result
is exploratory: predictions P1 to P6 are records without a commit. [PREDICTIONS.md](PREDICTIONS.md) holds all of them
and the outcome of each line of P7.

## Mechanism

- Input: stage2/mosaic.npy of a CCD (star-subtracted, bins of 3 h), V4 background, cores of 256 px with a 128 px margin.
- Windows: 23 of 3 days, stepped by 1 day.
- Rate cells: 9672 of ecliptic velocity, westward longitude 20 to 65.06 and latitude -20.125 to 20.125 arcsec/h in
  steps of 0.4375 arcsec/h. A Gaussian of sigma 0.8 px is smeared along the motion of one bin.
- Score: matched filter clipped at 3 over the bins with data, 12 bins or more.
- Null: within each TESS orbit of n bins, slot i takes bin (s i) mod n, where s is the smallest integer of 37 or more
  that is coprime to n (37 on every orbit of the retained runs). The threshold is the largest null score of the core.
  No random seed.
- Peaks and tracks: greedy suppression (5 px, or paths within 3 px in the window), then one-to-one links of peaks of
  consecutive windows whose straight paths meet within 2 px.
- Census: bodies of the retained sb_ident answers of CCDs 3 and 4 with JPL Horizons tracks seen from TESS. A body of V
  19.5 or brighter in a core at 2 consecutive window centers is eligible, and is recovered when one track holds 2 peaks
  within 3 px of it. A track matches when one body lies within 3 px of half of its peaks or more.
- Duplicate rule: of two tracks of a core with peaks in windows 2 or less apart, the one with the lower top score is
  dropped when they differ by 6 px or less and 2.05 px/d or less. The +-3 clip flattens the score of a bright trailed
  source into a ridge along its motion, and the 5 px suppression takes a second maximum on it (inference).
- Seam rule (secondary): a track whose median y lies within 4 px of a tile seam row of the star-model residual and whose
  median |vy| is 1.8 px/d or less is dropped.

## Route

TESS_EV is docs/evidence/tess-tglc-star-model and TESS_DATA the work directory of the CCD. --searches and --cache are
directories outside the tree for a new run; the retained search records of rows 3 to 5 are in this directory.

    python3 census.py 5 --cache CACHE                      # Horizons tracks of one row, one request in 1.1 s
    python3 search.py 2 5 4 --out SEARCHES                 # one core a run, on a CUDA card; repeat for cores 3 to 5
    python3 compare.py 5 6 2.05 --searches SEARCHES --cache CACHE --out compare-row5.json
    python3 seams.py rows --searches SEARCHES --compare compare-row5.json --maps SEARCHES --out seams-row5.json

[rules.py](rules.py) holds the duplicate rule, the 3 px matcher and the seam rule, and
[tests/test_tess_short_arc.py](../../../../tests/test_tess_short_arc.py) tests them. The maps (about 24 MB a core) and
the Horizons answers are not retained: compare.py needs the answers census.py fetches again.

Checks of the filed scripts against the runs behind the records: compare.py reproduces the earlier row 3 and row 4
comparisons exactly in their pooled figures, cores, pairs and tracks; suppression and link of search.py reproduce the
peaks and tracks of all eight CCD 4 cores from their maps; and a full rerun of core (2, 4) gives a record equal to the
retained one in every field but the run time.

## Confirmatory result, row 5 of CCD 4

| Cores (2 to 5, 5) | Without the rule | With the duplicate rule | With the seam rule after it |
|---|---|---|---|
| eligible pairs recovered, of 149 | 120 (0.805) | 117 (0.785) | 113 (0.758) |
| tracks unmatched | 42 of 361 (0.116) | 13 of 316 (0.041) | 13 of 311 (0.042) |
| rest tracks | 1 | 1 | 1 |

Of the 149 eligible pairs, 8 have no two consecutive windows with a stack (windows 0, 10, 12 and 22 hold none) and none
of the 8 is recovered; over the 141 supported pairs the duplicate rule recovers 0.830 (post hoc count, kept beside the
committed rule in the records as "supported").

The route passes with the duplicate rule and fails without it, by its limit of 0.10 unmatched
([compare-row5.json](compare-row5.json)). The seam rule removes no rest track and loses 4 recovered pairs, against a
predicted 0.003 share (at most 0.012), so it is not adopted on this evidence. Row 5 shares sector, camera, CCD, census
rule and code with rows 3 and 4: it is a fresh set of cores, not an independent sector or camera.

## Earlier results, all exploratory

| Run | Result | Record |
|---|---|---|
| P1: CCD 3 core (3, 3) | threshold 6.56; 38 of 45 eligible bodies recovered; 10 of 121 tracks unmatched | [compare.json](compare.json), [search.json](search.json) |
| P2: null over bins with data, post hoc | threshold 10.58; 36 of 45 recovered; 6 of 71 unmatched. A stride that keeps a moving body coherent sets this threshold (inference), so P1 stays primary | [compare-nullvalid.json](compare-nullvalid.json), [search-nullvalid.json](search-nullvalid.json) |
| P3: CCD 3 cores (0 to 7, 3) | 323 of 412 body-core pairs recovered; 123 of 1085 tracks unmatched (0.113); thresholds 6.44 to 7.14 | [pool8.json](pool8.json), [posthoc8.json](posthoc8.json) |
| P4: CCD 4 cores (2 to 5, 3) | 165 of 226 pairs recovered; 65 of 415 tracks unmatched (0.157), 58 of them copies of a bright body. The route fails | [compare-ccd4.json](compare-ccd4.json) |
| Duplicate rule chosen on row 3 | 162 of 226 recovered; 25 of 352 unmatched (0.071) | [compare-row3.json](compare-row3.json) |
| P5c: rule frozen, row 4, without the rule | 119 of 163 recovered; 45 of 395 unmatched (0.114) | [compare-row4.json](compare-row4.json) |
| P5c: row 4, with the rule | 118 of 163 recovered; 18 of 344 unmatched (0.052). The route passes | [compare-row4.json](compare-row4.json) |
| Seam rule after the duplicate rule, row 3 (in-sample) | 161 of 226 recovered; 20 of 344 unmatched; rest tracks 6 to 1 | [compare-row3.json](compare-row3.json) |
| Seam rule after the duplicate rule, row 4 | 118 of 163 recovered; 16 of 338 unmatched; rest tracks 7 to 5 | [compare-row4.json](compare-row4.json) |

A rest track is unmatched and not a copy. Rows 3 and 4 share sector, CCD, census and code.

Mechanism of the duplicates on row 3 ([row3-dup.json](row3-dup.json)): 38 of 45 unmatched second tracks share a window
with the matched track, and lie a median 5.2 px from it, 5.1 px along the motion and 0.7 px across.

### Rest tracks

- Row 3: JPL identification names none of the 7 rest tracks ([lookup.json](lookup.json)). Six lie within 4 px of a tile
  seam row and score when moved along the row and not across it ([split-rows3.json](split-rows3.json), from
  [forced5b.json](forced5b.json)); the seventh runs 7.7 px (median) from 55 Pandora. No candidate body remains
  (inference).
- Seam pixels: map pixels above threshold are 4.2 (row 3) and 3.5 (row 4) times as frequent within 2 px of a seam row as
  elsewhere ([seams-rows34.json](seams-rows34.json)).
- Row 4: JPL names none of the three rest tracks away from seam rows ([lookupf.json](lookupf.json)), and none passes the
  flank test ([forcedf.json](forcedf.json); the seven of row 3 are in [forced5.json](forced5.json)).
- The flank test passes 26 of 113 known faint bodies and 3 of 339 displaced paths ([forced5h.json](forced5h.json)), so a
  failure says little about whether a track is real.

## Scripts

Filed: search.py (the search, core row and CCD as arguments), census.py (the census rule and the Horizons fetch),
compare.py (comparison, shifted-track chance control, both rules), seams.py (seam geometry of the tracks and maps, and
the row against column split of a forced-score record).

Kept outside the repository, by name:

| Scripts | Reason |
|---|---|
| search5.py, census4.py, census5.py, compare5.py, seams5.py, split5.py | folded into the filed scripts |
| compare.py of the CCD 3 runs, pool8.py, posthoc8.py | CCD 3 comparison and pooling; their records are retained |
| compare4.py | row 3 comparison without the rule, which compare.py reproduces |
| lookup.py, lookupf.py | one-off JPL identification of the rest tracks |
| forced5.py, forced5b.py, forced5h.py, forcedf.py, table5h.py, sub5h.py, path5h.py | one-off forced scores of rest and known tracks |
| p5_geom.py, pf_geom.py | track paths of the one-off probes |
| stars5.py, starsf.py, star5g.py, noise5.py | one-off star-distance, bright-star and noise probes |
| row3.py, plateau.py, sweep3.py, nms3.py, splitf.py | development of the duplicate rule on row 3, and a split variant |

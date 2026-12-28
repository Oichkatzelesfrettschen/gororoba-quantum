# Result: the stamp width leaves the forward peaks of camera 3 CCD 2 open, and loses its power near the threshold

Sector 19, camera 3, CCD 2, 15 by 15 search (V4 background). Record: [PREDICTION.md](PREDICTION.md). Stamps:
[tables/stamps-cam3-ccd2.tsv](tables/stamps-cam3-ccd2.tsv) (580 stamps; the run's own summary beside it, whose
"recovered" counts every injection with a listed peak, 256, since the five-column injections table carries no
threshold; the shape step now prints "listed" for such a table); sets and
candidates: [width.tsv](tables/width.tsv), [candidates.tsv](tables/candidates.tsv), which
`stamp_width.py table tables --check` recomputes. The card held the lock for 19 minutes; no random input.

## Sets

w is the width of the stamp over that of the point-spread function of its tile (0.51 to 0.81 px on this CCD).

| Set | Stamps | Median w | Tenth to ninetieth percentile | A null is wider with probability |
|---|---|---|---|---|
| null: largest reversed peak of a core | 64 | 2.46 | 1.56 to 6.79 | |
| null at 77.8 au and more | 29 | 2.13 | 1.58 to 4.82 | |
| injection, injected track | 256 | 1.25 | 0.96 to 2.95 | 0.83 |
| recovered, trial track | 256 | 1.25 | 0.96 to 2.78 | 0.83 |
| recovered, snr 6 to 8 | 52 | 1.19 | 0.86 to 5.08 | 0.75 |

## Registered outcomes

| | Prediction | Measured | Outcome |
|---|---|---|---|
| control | nine in ten stamps of each group fitted | every stamp of every group | holds |
| control | injections on injected tracks: median w 0.9 to 1.4 | 1.25 | holds |
| S1 | a null is wider than a recovered injection of snr 6 to 8 with probability 0.85 or more; under 0.75 the verdicts carry no weight | 0.752 | fails, at the edge of no weight |
| S2 | median w of the nulls 1.7 or more | 2.46 | holds |
| S3 | recovered over injected, ratio of medians 1.0 to 1.3 | 0.997 | fails by 0.003: the trial track costs no width |
| S4 | (213, 1966) is not source-like | undecided | holds |
| S5 | at most one of the four forward peaks source-like | none | holds |
| S6 | far nulls no wider than the others, medians within 0.3 | 2.13 against 2.77 | fails: the medians differ by 0.64; the far nulls are the narrower ones |

## The four forward peaks

| Place | Distance | snr | Width | w | Nulls as narrow | Like-score recovered as wide | Verdict |
|---|---|---|---|---|---|---|---|
| (213, 1966) | 77.8 au | 6.994 | 1.78 px | 3.51 | 0.75 | 0.17 | undecided |
| (1684, 950) | 103.6 au | 6.981 | 1.39 px | 1.79 | 0.27 | 0.35 | undecided |
| (773, 1953) | 85.6 au | 6.949 | 1.59 px | 2.94 | 0.66 | 0.17 | undecided |
| (97, 483) | 53.1 au | 6.873 | 6.00 px, the bound of the fit | 8.78 | 0.94 | 0.04 | null-like |

The peak at (213, 1966) is wider than three in four of the reversed maxima and than five in six of the recovered
injections of like score. The rule calls it undecided, since a sixth of those injections are as wide. No peak is
source-like.

## What the stamps show (exploratory, read after the tables)

- **The width separates bright injections from nulls and fails at the threshold.** The probability that a null is
  wider is 0.87 for recovered injections of snr 10 and more (91), 0.85 at 8 to 10 (109), 0.78 at 7 to 8 (38) and
  0.67 at 6 to 7 (14). The 0.95 of camera 1 CCD 3 was measured on injections of one to three times the unit flux,
  far above the threshold. At the scores where a veto would act, a third of the pairs are in the wrong order.
- **Half of the injections of snr 6 to 7 are wider than 2**, and four of the 52 of snr 6 to 8 reach the bound of
  the fit at 6 px, as seven of the 64 nulls do. A cut that removes the widest sixth of the nulls (w of 4.5 and more)
  costs a ninth of the like-score injections.
- **Near w of 3.5, where (213, 1966) lies, the nulls outnumber the like-score injections by 1 to 4 to 1, by the
  bin.** Between 2.5 and 4.5 stand 19 of 64 nulls and 4 of 52 like-score recovered injections (3.9 to 1), between
  2 and 5 stand 33 and 9 (3.0 to 1), and at 3.5 and more 16 and 9 (1.4 to 1); against the 29 nulls at 77.8 au and
  more the three ratios are 2.2, 2.4 and 1.2. Every bin was chosen after the fact and four injections carry the
  largest ratio.
- **The fit of the point-spread function is poor at three of the four forward peaks.** The reduced chi-square of
  the fit is 1,137 at (213, 1966), 485 at (1684, 950), 197 at (773, 1953) and 7 at (97, 483). Of the 256 recovered
  injections none reaches 485 (median 3.9, largest 474; largest of the 52 of like score 93), and the chi-square of
  an injection does not grow with its score (correlation -0.07). Of the 64 nulls one reaches 1,137, five reach 485
  and eleven reach 197 (median 10.2). The record registered the width and not the chi-square, so these counts test
  nothing here; they say that the stamp of (213, 1966) is unlike that of any injected point source of this CCD and
  like that of one null in 64. The fitted amplitude, a column a later reviewer read, says the same: 2.4e-5 at
  (213, 1966) against a median of 1.3e-6 and a largest of 1.1e-5 over the 52 injections of like score, with two of
  the 64 nulls above 1.6e-5. hypothesis: the stamp sums flux without the clip of the score, so an amplitude 18
  times that of a source of the same score is flux that a few clipped bins carry.
- **The largest reversed peak of the same core lies 6.7 px from (213, 1966)**, at (216, 1960), with snr 6.29 and a
  chi-square of 487. The reversed pass has a peak within 3.0 px of (1684, 950) and within 10.3 px of (773, 1953) as
  well. The third read of [orbit-split-contrast](../orbit-split-contrast/RESULT.md) registered the reversed
  neighbor of a forward peak as a statistic before its rates on injections and known bodies were read: a forward
  peak of this CCD has one within 10 px with a share of 0.137, an injection peak with 0.024, and none of six known
  bodies has one within 28 px.
- **An aside without a control: a detected body and the open candidate of camera 1 CCD 3 look like point sources.** In the retained stamps of
  that CCD ([stamps.tsv](../blind-s19-ccd3/V4/shape/stamps.tsv)), 470443 (2007 XV50), found at snr 8.35, has a width
  of 0.56 px (w 0.88), a chi-square of 2.8 and a centroid 0.30 px off, and the unidentified peak at (1433, 1998),
  snr 7.66, has 0.49 px (w 0.94), 1.4 and 0.37 px; its nearest reversed peak lies 19 px away. The peak at
  (213, 1966) has w 3.51, a chi-square of 1,137 and a centroid 1.21 px off, with a reversed peak 6.7 px away. One
  body and two candidates, compared after the fact across two cameras, two point-spread functions and unlike
  scores; it illustrates the two shapes and weighs nothing.
- **The orbit contrast of (213, 1966)** reads about 2 to 1 for the source side
  ([orbit-split-contrast](../orbit-split-contrast/RESULT.md)). The peak stays open on the registered width and
  contrast rules; the chance expectation of a larger forward peak is 0.59.
- **The far nulls are the narrower ones** (2.13 against 2.77), against the conjecture that slow tracks stack
  stationary structure into wide stamps.
- **The peak at (97, 483)** has no compact stamp: its fit runs to the bound, as one in nine nulls does.

## What follows

- The forward peak at (213, 1966) stays open by every registered rule on the data of this sector, and the
  unregistered statistics lean to structure at that place. A second sector that holds the place is the read that
  can decide it; fetching one is a request to the owner.
- A width veto has no registered support at the threshold on this CCD. A test of it as a veto on camera 1 CCDs 3
  and 4 needs faint injections of like score there, and this result predicts that it removes about as many of them
  as of the nulls.

## Limits

- One CCD, one background, 14 injections at snr 6 to 7.
- The stamp follows a trial track rounded to whole pixels; a body between trials is stamped off its track.

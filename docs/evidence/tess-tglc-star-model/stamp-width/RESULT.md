# Result: the stamp width leaves the forward peaks of camera 3 CCD 2 open, and loses its power near the threshold

Sector 19, camera 3, CCD 2, 15 by 15 search (V4 background). Record: [PREDICTION.md](PREDICTION.md). Stamps:
[tables/stamps-cam3-ccd2.tsv](tables/stamps-cam3-ccd2.tsv) (580 stamps; the run's own summary beside it); sets and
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
| S6 | far nulls no wider than the others, medians within 0.3 | 2.13 against 2.77 | no wider holds; the bound fails: they are narrower by 0.64 |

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
- **Between w of 2.5 and 4.5**, where (213, 1966) lies, stand 30 percent of the nulls and 8 percent of the
  like-score recovered injections: about 4 to 1 for the null side, from bins chosen after the fact. The orbit
  contrast of the same peak reads about 2 to 1 the other way
  ([orbit-split-contrast](../orbit-split-contrast/RESULT.md)). Two weak statistics that disagree leave the prior
  where it was: a chance expectation of 0.59 for a larger forward peak.
- **The far nulls are the narrower ones** (2.13 against 2.77), against the conjecture that slow tracks stack
  stationary structure into wide stamps.
- **The peak at (97, 483)** has no compact stamp: its fit runs to the bound, as one in nine nulls does.

## What follows

- The forward peak at (213, 1966) stays open on the data of this sector. A second sector that holds the place is
  the read that can decide it; fetching one is a request to the owner.
- A width veto has no registered support at the threshold on this CCD. A test of it as a veto on camera 1 CCDs 3
  and 4 needs faint injections of like score there, and this result predicts that it removes about as many of them
  as of the nulls.

## Limits

- One CCD, one background, 14 injections at snr 6 to 7.
- The stamp follows a trial track rounded to whole pixels; a body between trials is stamped off its track.

# Prediction record: the stamp width of the forward peaks of sector 19, camera 3, CCD 2

Written 2026-12-27T12:31Z, before any stamp of this CCD is made.

## Question

Four forward peaks of the 15 by 15 search of camera 3 CCD 2 stand above its reversed maximum, the largest at column
213, row 1966 (snr 6.994 at a trial distance of 77.8 au), and the census holds no catalogued body there. The split
of the sector in time does not decide them ([orbit-split-contrast](../orbit-split-contrast/RESULT.md)). Does the
width of the stacked stamp?

## What is known beforehand

On camera 1 CCD 3 under the same background, the stamp of a recovered injection is narrower than that of the
largest reversed peak of a core with probability 0.95
([blind-s19-ccd3-variants-results.md](../blind-s19-ccd3-variants-results.md), Shape step): medians of 0.66 to 0.73 px
against 1.28 to 1.66 px, over a point-spread function 0.65 px wide. A cut fixed on another CCD and background did
not transfer, so the comparison here is within the CCD. That step stamped an injection on its injected track and a
peak on its trial track, which favors the injection; a forward peak has a trial track alone.

Seen of this CCD: the admission table of the four peaks with their scores, and the scores and orbit contrasts of
its peak lists. No stamp and no width.

## Run

`blind_s19_ccd3_shape.py` with `--ccd=2 --camera=3 --variant=V4 --faint --recovered`, on the binned field and the
star-subtracted mosaic of the CCD, with the admission folder of its 15 by 15 search and the injections table of
[background-box-size/tables-cam3-ccd2](../background-box-size/tables-cam3-ccd2/injections-grid7-b15.tsv). Groups:
null, the largest reversed peak of each of the 64 cores, on its trial track in the reversed cube; recovered, the
peak of each of the 256 faint injections, on its trial track in the cube that carries them; injection, the same
injections on their injected tracks; candidate, the four forward peaks. The statistic is w, the Gaussian width of
the 9 by 9 stamp over that of the point-spread function of the tile. `stamp_width.py table` writes the sets and the
candidates. The card computes the backgrounds, behind the shared lock; no random input.

## Rule, fixed here

A candidate is held against the 64 nulls and against the recovered injections of snr 6 to 8, the range of a peak at
the threshold. It is source-like where at most a tenth of the nulls are as narrow and a tenth or more of those
recovered injections are as wide; null-like where under a tenth of those recovered injections are as wide and more
than a tenth of the nulls are as narrow; undecided otherwise. A verdict is a statement about one statistic: a
source-like peak is a candidate for a second sector and nothing more, and no report leaves the repository.

## Controls that can fail

- Nine in ten or more stamps of each group have a fitted width.
- The injections on their injected tracks have a median w between 0.9 and 1.4, as on camera 1 CCD 3 (1.0 to 1.1).
  Outside it the stamp or the point-spread function of this camera differs, and the candidates are reported
  without a verdict.

## Predictions

- S1 (0.7). A null is wider than a recovered injection of snr 6 to 8 with probability 0.85 or more. Under 0.75 the
  width does not separate the sets on this CCD, and the verdicts carry no weight.
- S2 (0.6). The median w of the nulls is 1.7 or more.
- S3 (0.6). Recovered injections are wider on their trial tracks than on their injected tracks: the ratio of the
  medians lies between 1.0 and 1.3.
- S4 (0.7). The peak at (213, 1966) is not source-like. The chance expectation of a larger forward peak is 0.59, so
  the prior is against a body; a source-like verdict counts for one.
- S5 (0.75). At most one of the four forward peaks is source-like.
- S6 (0.6). The nulls at trial distances of 77.8 au and more are no wider than the other nulls: their medians of w
  differ by under 0.3.

## What the read cannot show

- A body. A narrow stamp is what a point source gives, and what one hot pixel crossed by a track gives.
- A cut for the search. The sets here would fix it, and a cut is tested on another CCD.

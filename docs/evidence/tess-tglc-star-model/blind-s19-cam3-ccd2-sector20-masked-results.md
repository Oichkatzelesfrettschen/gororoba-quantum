# Results: the camera 3 CCD 2 peak in sector 20 with the bright pixels masked

The masked read does not see the peak, and the four predictions of
[the record](PREDICTIONS-blind-s19-cam3-ccd2-sector20-masked.md) hold by their written rules. With 939 of 9,702
pixels masked the family's place ranks at p 0.136 forward and 0.048 time reversed, against a threshold of 0.005.
Test places clear of masked pixels recover 7, 13 and 15 of 16 injections at 0.26, 0.40 and 0.50 e/s under the
mask and 5, 14 and 15 without it, so the cutout does not test 0.26 e/s, the flux the sector 19 cutout assigns
the peak, masked or not. The two readings the record attached to M-2 do not survive the tables: the mask changes
the whole score map, and three of the four ring places lost at 0.50 e/s were lost to a low starting score, one
to damped flux.

## Runs

- Record: first text at `4eaa62c26` (2026-12-28T05:44Z), revised at `a70dbb5a6` (05:54Z) after one outside
  read; `5a6fcaddd` (05:55:44Z) repairs a type in the scorer and adds one sentence on the stand-in's clear
  places. The reads started after that commit was pushed, with the scorer at `5a6fcaddd`; the shell clock read
  05:55:47Z before the first command, and no tracked file carries that time.
- Mask: `mask DIR OUT 1000 2` on the pinned cutout; 939 pixels
  ([mask.json](blind-s19-cam3-ccd2/cross-sector/20-3-4-masked/mask.json));
  [large-files.sha256](blind-s19-cam3-ccd2/cross-sector/large-files.sha256) pins the masked cube. The scorer
  of this commit, which also masks a pixel infinite in every bin, writes the same mask and the same cube.
- Reads: the three of the record, each at 0, 0.26, 0.4 and 0.5 e/s, on the card. Tables of the masked cube:
  [20-3-4-masked/](blind-s19-cam3-ccd2/cross-sector/20-3-4-masked/); of the unmasked cube at the clear places:
  `injections1-clear-places-*.tsv` in [20-3-4/](blind-s19-cam3-ccd2/cross-sector/20-3-4/).

## The predictions

| Read | Uninjected at p at or below 0.01, forward and reversed | 0.26 e/s | 0.40 e/s | 0.50 e/s |
|---|---|---|---|---|
| unmasked, registered places (the first read) | 0, 1 | 5 | 10 | 12 |
| masked, registered places | 0, 0 | 4 | 11 | 16 |
| unmasked, clear places | 0, 2 | 5 | 14 | 15 |
| masked, clear places | 0, 0 | 7 | 13 | 15 |

Recovered of 16 at p at or below 0.01.

- **M-1 holds.** Every place of the three reads has a finite rank in both directions, and no read exceeds 2
  uninjected places forward or reversed; the unmasked clear places sit at the bound with 2 reversed.
- **M-2 holds by its rules, both parts, and neither rule shows what it was written to show.** Local: the clear
  places recover 15 of 16 at 0.50 e/s on the unmasked cube, where the registered ring recovered 12. Global:
  over the three fluxes the clear places recover 35 of 48 on the masked cube and 34 of 48 on the unmasked one,
  a difference of 1. The next section gives the facts that undo both readings.
- **M-3 holds.** 7 of 16 at 0.26 e/s on the masked cube at the clear places; the record expected 6 to 10.
- **M-4 holds.** Forward score 3.1628, p 0.136 (177 of 1,312 places at or above it); time reversed 3.5084, p
  0.048. Not seen.

## What the mask changes (descriptive)

- **The whole map changes.** The masked and unmasked maps of the 2,401 forward scores correlate at 0.14, and the
  reversed maps at 0.05. Scores rise at 1,707 places forward and fall at 694 (median change over all places
  +0.42, largest fall 1.69); reversed they rise at 1,790 and fall at 611 (median +0.50). With the saturated
  column and the bright stars empty, the 30 temporal modes and the per-pixel scales are fitted to other pixels,
  so the mask acts on every place and not only on a track's own pixels. Score levels of the two cubes do not
  compare. A rank is taken within one cube, and it inherits that cube's rows: against null places of its own band
  of rows (dy from -7 to 7, 240 places) the family's place ranks at p 0.174 forward and 0.012 reversed on the
  masked cube (0.203 and 0.411 unmasked), where all 1,312 places give 0.136 and 0.048. No band brings a rank to
  0.005.
- **The equal totals are a cancellation.** The nine clear places at dx -16 recover 6, 9 and 9 of 9 under the
  mask against 3, 9 and 9 unmasked, a gain of 3 of 27; the seven at dx 16 recover 1, 4 and 6 of 7 against 2, 5
  and 6, a loss of 2 of 21. The rule of M-2 for "no action beyond the track" read the sum alone.
- **The ring's losses are mostly low starting scores.** Of the four registered places not recovered at 0.50 e/s
  unmasked, member 22 at (16, 16) gained 0.07 from the injection, a damped track. The other three gained 1.80,
  1.36 and 2.18, against a median gain of 2.17 over the sixteen places, and started from uninjected scores of
  0.62, 1.39 and 0.56. Under the mask the four places start at 2.42, 2.07, 2.01 and 2.13 and all are
  recovered, although their tracks meet a masked pixel in 30 to 98 of 200 bins.
- **The clear places' 15 against the ring's 12 is five changes.** Members 33, 55 and 77 are recovered at their
  clear places from higher starting scores (0.62 to 2.27, 1.39 to 2.36, 0.56 to 2.27). Member 22 is recovered
  by response: the injection adds 1.62 at its clear place where it added 0.07 at the registered one, from a
  lower start (1.60 against 1.81). Member 66 is lost at its clear place (the injection adds 1.23 where it
  added 2.11). No injection at places matched in rows and not chosen for clearance separates the row from the
  track.
- The seven registered places with dy at or above 8 recover 1, 5 and 7 of 7 under the mask, against 1, 3 and 3
  unmasked; the seven with dy at or below -8 recover 2, 5 and 7 (3, 5 and 7 unmasked) and the two with dy 0
  recover 1, 1 and 2 (1, 2 and 2).
- The median forward score by rows of the offset is 2.25, 2.49 and 2.53 for dy at or below -8, from -7 to 7 and
  at or above 8, where the unmasked read gave 2.03, 2.24 and 1.89: within the masked cube the rows at dy 8 and
  above no longer score low.
- The places within 5 px of the family's place have a median 0.48 above the places beyond 15 px forward (2.89
  against 2.40) and 0.12 reversed (2.68 against 2.56). Those 121 places read overlapping pixels and are about
  one draw in each direction, and both medians lie below the 90th percentile of the far places (3.19 and 3.27).
- The reversed rank of the family's place, 0.048, is the lowest of the four ranks of the two reads. It is above
  the threshold, in the time direction a body does not raise, and no registered rule reads it.
- An outside reader's replay of both cubes on the CPU, not rerun here, gives the mechanism as a hypothesis:
  unmasked, the bright pixels take the 30 modes and leave a positive residual with a gradient along the rows
  (mean of the null +1.76, scale 0.84); masked, the mean is 0.00 and the scale 0.56, and the modes remove more
  of a slow track's flux (median survival 29 percent against 35).

## What the counts decide

- Fewer than 12 of 16 at 0.26 e/s: the cutout does not test that flux, and the decision on a further read went
  back to the owner with these counts. The owner chose, on 2026-12-28, a star model fitted on the cutout as the
  next read, to be rehearsed first on a sector 19 stand-in; the full-frame download stays undecided behind it.
- The counts at 0.40 and 0.50 e/s are not read against the level of 12 of 16, which the record fixed for 0.26
  e/s on sixteen separated places. The sixteen clear places hold 10 distinct uninjected scores on the unmasked
  cube and 11 on the masked one, and the group at dx 16 recovers 4 or 5 of 7 at 0.40 e/s.

## Limits

- The pixels are those of the first read; the ranks of the two reads are dependent, and the second took half
  the first's threshold for that reason.
- The sixteen clear places are two groups of neighbors and stand for far fewer than sixteen noise draws; the
  groups differ at 0.26 and 0.40 e/s.
- `forced-outcome.txt` is written by the first read's rule (threshold 0.01, forward controls of the
  registered ring). Here M-1 is scored from the injection tables at 0.01 in both directions and M-4 from
  `forced.tsv` at 0.005 in both directions; the first read's rule and M-4 both give "not seen".
- The record says 146 of the 232 bright pixels lie in columns the tracks never reach. That is the count left
  of the ring's columns; 12 more lie right of them, 158 in all. These counts come from the pinned cube, which
  is not tracked; `mask.json` holds the masked rows and totals alone.
- No control separates the mask's action on the modes from its action on a track: a mask of the pixels outside
  the tracks' columns alone, or a mask applied after the modes are fitted, was not run.
- The injections follow members' exact tracks; a body between members was measured on the unmasked
  cutout alone, [without a loss in the sum over bodies](blind-s19-cross-gaps-results.md). One mask was read.

## State of the peak

The peak remains undecided. Two reads of the sector 20 cutout do not see it. Injections at places clear of
bright pixels are recovered at 0.50 e/s at 15 of 16 on both cubes, at 0.40 e/s at 13 or 14 of 16 with one group
of places at 4 or 5 of 7, and at 0.26 e/s at 5 to 7 of 16. No registered statistic favors a body.

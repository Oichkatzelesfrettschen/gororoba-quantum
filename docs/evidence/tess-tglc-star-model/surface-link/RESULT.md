# A linker on score surfaces against the linker of motions

The linker keeps one motion of each peak and refuses 2003 UP292, whose score is flat over 3 arcsec a day. Reading the
whole surfaces of both scores links that body and, at equal chance, more faint planted pairs. It also refuses bright ones
that the motions link. A joint bar, which takes a pair that either reading accepts under a tighter limit, keeps most of
both and lets in no more chance pairs on a second set of pairs. No new pair of detections follows.

The record is [PREDICTIONS-surface-link.md](../PREDICTIONS-surface-link.md) with its two addenda, and the numbers are in
[reading.txt](reading.txt).

| | Prediction | Result | |
|---|---|---|---|
| SL-1 | the present linker links 25 to 100 chance pairs of 750,000 | 42 | holds |
| SL-2 | a loss of 11.2 lets in at least twice as many | 116 | holds |
| SL-3 | at equal chance the surface linker gains less than 0.05 of the faint planted pairs | +0.0575 +- 0.0224 | fails, by a third of its error |
| SL-4 | 2003 UP292 stays unlinked and 2003 VS2 links | both link | fails |
| SL-5 | the present linker links 25 to 100 chance pairs of CCD 3 | 2 | fails |
| SL-6 | the joint bar links as many of them | 2 | holds, without weight |
| SL-7 | the present linker links 35 to 85 of 1,000,000 rolled pairs | 57 | holds |
| SL-8 | the joint bar links as many, within twice the root of the pairs that one links alone | 54, 29 by one alone | holds |

## Two linkers

Both read the 250 highest peaks a pass of CCD 4 in sector 19 and the 1,000 highest a pass of sector 45, over the same
allowed orbits. The present linker takes the highest trial of a peak as its motion, with a scatter of 1.05 arcsec a day,
and links under a chi-square of 4. The surface linker adds the two squared scores along one orbit and links when they
lose no more than a bar. At a bar of 8.035 it links as many chance pairs, 42.

| Planted pairs, score in both sectors | Present | Surface at 8.035 | Joint |
|---|---:|---:|---:|
| 5 to 6.5 | 0.810 | 0.867 | 0.870 |
| 6.5 and more | 0.983 | 0.834 | 0.960 |

- **Each linker loses what the other keeps.** A flat surface misleads the present linker: the highest trial of a faint
  body can lie 3 arcsec a day from its motion at hardly any cost in score. A steep surface misleads the other: the same
  small error costs a high score more, so one bar of loss refuses bright bodies.
- **The known bodies say the same.** 2003 UP292 has a chi-square of 7.61 and loses 6.48: the surface linker alone links it.
  Chaos has 1.55 and loses 9.80: the present linker alone links it. 2003 VS2 links by both. The pair without a name has
  2.14 and loses 17.41, more than 0.98 of the faint planted pairs do.
- **The record's first rule is not followed.** It said that the surface linker replaces the present one if SL-3 fails.
  SL-3 compared scores of 5 to 6.5 alone. Over the brighter pairs the replacement would lose 0.15. That was read after the
  fact, and it speaks against a change that would drop a known body, Chaos.
- **The orbits matter little.** On those of 2003 VS2, of Chaos and of the pair without a name the surface linker gains 0.052,
  0.058 and 0.049 of the faint pairs, and the joint bar 0.055, 0.062 and 0.055. The error holds the bar fixed; with one
  standard deviation fewer or more chance pairs the gain of the surface linker is 0.049 or 0.084 ([rows](reading.txt)).

## The joint bar

A pair links with a chi-square under 3 or a loss of at most 6.88. The two bars were chosen on the chance pairs of CCD 4,
after the planted shares were seen. On those shares it gains 0.061 +- 0.017 for the faint pairs and gives up
0.024 +- 0.006 for the bright ones, and it links 2003 UP292, 2003 VS2 and Chaos.

- **CCD 3 cannot test it.** Few allowed orbits join its sky to that of sector 45, and both linkers link the same 2 chance
  pairs there.
- **Rolled pairs can.** Each peak of CCD 4 keeps its place and takes the motion and surface of the peak 125 ranks on, which
  makes every one of 1,000,000 pairs a chance pair. No rolled pair was read before the bars were fixed. The present linker links 57 and
  the joint bar 54, and 29 pairs link by one of them alone, so the difference of 3 stands against a limit of 11.
- **They are not a wholly new set.** The places and the surfaces of sector 45 are those of the first set, and places that an
  orbit joins stay joined. On the places that no kept pair of the first set joins the counts are 39 and 35, with 24 by one
  alone, and say the same.
- **So lists with surfaces are read with the joint bar,** as the second addendum sets out, and lists without surfaces with
  the present linker. Surfaces cost a second search of a field on a card, 20 to 60 s a core.
- **A body that had no part in this links too.** 2007 XV50 joins its two peaks on CCD 3 and in sector 45 at a chi-square of
  0.18 and a loss of 4.59.

## A better bar, not yet tested

A review proposed the loss as a share of the two squared scores, since a small error of motion costs a score in
proportion. At equal chance on the first set that share is at most 0.1213. It keeps 0.872 of the faint planted pairs and
0.979 of the bright ones, links 2003 UP292, 2003 VS2 and Chaos, refuses the pair without a name, and links 47 rolled pairs. One
number would then do what the joint bar does with two. It was chosen after all of these numbers were seen, so it changes
nothing until it is predicted and read on peaks of another field.

## No new pair

Over CCD 4 the two forward lists link 21 pairs by the present linker, where chance gives 14.0, and three of the 21 are
the two bodies and the pair without a name. By the surface linker they link 16. Over CCD 3 both link 3, where chance gives
0.7, and one of the three is 2007 XV50. Six pairs link by loss alone and not by motion
([list](reading.txt)); chance explains that many, and none is claimed.

## Limits

- A share of planted pairs is no share of sky bodies. Each pair joins two bodies planted apart, and the orbits are those of
  2003 UP292 turned to their motions.
- Real pairs choose among 29,029 orbits with errors of place fitted, planted ones among the 7,452 of 2003 UP292. Both linkers
  are read on the same orbits, so the gains compare like with like, and their size is that of this set of orbits.
- All pairs share 512 planted bodies a sector, so the errors count bodies and not pairs.
- A planted body without a peak of 5 or more in its sector has no surface and enters no share.
- The loss is read on squares of 1 arcsec a day, interpolated, out to 12 arcsec a day from the peak.

## Commands

    "$PYTHON" surface_link.py passes FIELD BINNED STAGE2 WORK [CORES]     needs a card
    "$PYTHON" surface_link_read.py gather WORK
    "$PYTHON" surface_link_read.py pairs ccd4 [rolled]                    about 6 CPU hours
    "$PYTHON" surface_link_read.py report --check

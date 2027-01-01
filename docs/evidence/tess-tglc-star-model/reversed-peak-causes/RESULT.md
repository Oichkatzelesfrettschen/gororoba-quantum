# Why the highest reversed peaks of the blind search are high

The reversed pass holds no body, and its highest peak sets the bar R of a CCD. Two causes are named here. The search
measures the noise of far trials by that of all trials, which is smaller, and so reads far noise as high scores. Stars
on the path add to a smaller share of the peaks, some of the highest among them. All five predictions hold
([record](../PREDICTIONS-reversed-peak-causes.md), [numbers](reading.txt)).

| | Prediction | Result | |
|---|---|---|---|
| RC-1 | on sector 45 the far shell has at least 1.05 times the null scale used | 1.117 at its 50 highest peaks | holds |
| RC-2 | with a null by shell at most 43 of the 192 highest lie beyond 70 au | 14, where 87 did | holds |
| RC-3 | R of sector 45 falls by no more than 0.15, that of CCD 3 by 0.15 or more | rises by 0.29; falls by 0.78 | holds |
| RC-4 | planted bodies found change by 10 or fewer | 254 to 252, 241 to 247, 252 to 253 of 256 | holds |
| RC-5 | star excess of sector 45 at least 0.3 above moved stars, by over two errors | +0.91 +- 0.13 | holds |

Sector 45 was the test. CCDs 3 and 4 of sector 19 stand beside it, since the first cause was seen on one of them.

## The null of far trials

| | Sector 45 | CCD 4 | CCD 3 |
|---|---:|---:|---:|
| Null scale by shell over the one used: 30 to 33 au | 0.957 | 0.946 | 0.957 |
| 36 to 48 au | 1.004 | 1.001 | 1.000 |
| 53 to 71 au | 1.068 | 1.081 | 1.074 |
| 78 to 104 au | 1.095 | 1.133 | 1.132 |
| Of the three highest of each core beyond 70 au, one null | 87 | 115 | 123 |
| the same, null by shell | 14 | 18 | 19 |
| R, one null | 7.145 | 7.268 | 7.167 |
| R, null by shell | 7.436 | 6.936 | 6.389 |
| Planted bodies over R, one null | 254 | 241 | 252 |
| null by shell | 252 | 247 | 253 |

- **The scale grows with the distance on all three CCDs,** in the same order and by nearly the same amounts. The one null
  is drawn evenly from about 15,900 trials, of which some 650 are far ones, so it is the null of the near trials.
- **On sector 45 the scale alone does it.** The 1,000 listed peaks of sector 45, each divided by the scale of its own shell and not
  searched again, hold 17 far ones among the three highest of each core and give R 7.438, against 14 and 7.436 from the
  search. CCDs 3 and 4 keep scales of 250 peaks, too few for the count. R comes to 6.394 against 6.389 on CCD 3, and
  to 6.576 against 6.936 on CCD 4. The peak that sets R there is listed with a trial of the second shell; under a null by
  shell a trial of the first shell passes it, which a division of the old score cannot show.
- **With a null of its own the far shell loses its excess of peaks.** It had 45 to 64 percent of the three highest of each
  core and keeps 7 to 10 percent. Four shells of equal noise would share by their numbers of trials and not equally.
- **R falls where the far shell set it and rises where the first shell did.** The first shell has the smaller noise, and a
  null of its own raises its scores. So a null by shell is no gain in depth on every CCD.
- **The catalogued bodies found stay the same,** three, three and one. The list they are
  held against is older than 2018 PO175, which both searches of CCD 3 find as well. The
  [known-body gate](../known-body-gate/RESULT.md) finds the same five bodies of CCDs 3 and 4 under both and reads undecided.
  The change in z from the one null to the null by shell is zero by construction, since the gate holds each body against the
  null of its own track.

## Stars on the path

About half of the 250 highest reversed peaks of a CCD pass a star of G under 10 within 5 px on three bins or more. Their
bins near the star hold 0.79 to 0.91 standard deviations more than with the stars moved by 40 px, and an excess of 2 or
more stands at 0.159, 0.268 and 0.218 of them against 0.073, 0.111 and 0.076. So stars carry some peaks of every CCD, five
to nine in a hundred of those listed. Of the 60 highest, 6 have such an excess, where moved stars give 1.4.

On the two CCDs of sector 19 the peaks also start near such stars: 0.120 and 0.156 of the 250 highest lie within 5 px of
one, where moved stars give 0.046 and 0.017. A null by shell leaves 0.096 and 0.112, so it does not cure this. Sector 45 has
0.056 against 0.040. This was read after the predictions, and a mask about bright stars is not tested.

## The 20 highest of each CCD

| | Sector 45 | CCD 4 | CCD 3 | Ranks 101 to 250 |
|---|---:|---:|---:|---|
| Far trial, under the bar once rescaled | 9 | 15 | 12 | 0.41, 0.45, 0.48 |
| Star on the path | 2 | 0 | 0 | 0.04, 0.10, 0.04 |
| Within 30 px of an edge | 0 | 0 | 2 | 0.00, 0.01, 0.01; 0.054 of all places |
| Little weight | 0 | 0 | 0 | 0.01, 0.00, 0.01 |
| None of these | 9 | 5 | 6 | 0.53, 0.45, 0.46 |

The classes are asked in this order and the first that holds is named. Of the 60 highest, 36 are far trials and 20 have none
of the causes tested. Three limits of this table:

- **The first class says little more than that a peak lies in the far shell.** 37 of the 60 do, and 36 of them fall under
  the bar. That the null is the cause rests on the searches with a null by shell above, and not on this class.
- **It hides stars.** Four of the far trials, three on CCD 4 and one on CCD 3, have a star excess of 2 or more too.
- **The third shell has a smaller share of the same cause.** Its null is 1.07 to 1.08 times the one used, and 14 of the 60
  highest lie there, most of them among those without a class.

## A peak that the lower bar of CCD 3 lets through

Exploratory, read after the verdicts. Under the null by shell one forward peak without a body on record stands over R: column
1552, row 85 of CCD 3, at the 30 au trial, 6.508 against 6.389 (6.197 under one null, where R is 7.167). The highest of a
forward list without bodies passes the highest of a reversed one in about half of all CCDs, so the peak is what chance
gives. The catalogs were not asked again for it.

## Limits

- The place of the first cause was known from CCD 3; that it holds on sector 45 was not.
- The star reading takes one radius and one magnitude limit, and a body of steady brightness as its model.
- The scales by shell kept here sample paths that serve several shells once, where the search samples them once in each
  shell. So they are not the search's own. Where a listed peak keeps its distance the rescaled score and the searched one agree
  to 0.001 in the median on each CCD and to about 0.01 for nine in ten ([rows](reading.txt)), a tenth of the effect or less.
  `surface_link.py` now samples as the search does; the tables are those of the earlier code.
- **No default changes here.** The variant V4-shell takes the null by shell. Whether it replaces V4 weighs a fall of R of
  0.33 and 0.78 on two CCDs against a rise of 0.29 on the third, and asks for a CCD that had no part in this.

## Commands

    "$PYTHON" surface_link.py passes FIELD BINNED STAGE2 WORK [CORES]     needs a card, as the next
    "$PYTHON" surface_link.py grid FIELD BINNED STAGE2 WORK [CORES]
    "$PYTHON" reversed_peak_causes.py stars CCD BINNED STAGE2
    "$PYTHON" reversed_peak_causes.py gather WORK V4_GRID7
    "$PYTHON" reversed_peak_causes.py report --check

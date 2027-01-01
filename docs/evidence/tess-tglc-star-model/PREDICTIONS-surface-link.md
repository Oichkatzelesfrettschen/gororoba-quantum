# Prediction for a linker on score surfaces

Recorded 2026-12-31T16:41Z, before the surface of any listed peak is computed, apart from the six bodies and peaks of
[peak-trace](peak-trace/joint.tsv). One core of sector 45 was run to time the pass; its log and the check that each
best trial has the listed score were read, and nothing else of it.

## Question

The linker keeps one motion of each peak and gives it a scatter of 1.05 arcsec a day. It loses 2003 UP292, whose score
hardly changes over 3 arcsec a day. A linker that reads both score surfaces along one orbit finds that body at 27.5 au.
How many chance pairs it lets in at the price of the bodies it gains is not known.

## Method

[surface_link.py](surface_link.py) keeps, for each listed peak, the best score in each square of 1 arcsec a day of
motion out to 12, as [faint_motion.py](faint_motion.py) does for planted bodies.

- **Lists.** The 250 highest forward and the 250 highest reversed peaks of CCD 4 of sector 19, and the 1,000 highest of
  each pass of sector 45. The linker of record read 250 of each. The peak of 2003 UP292 in sector 45 has rank 726.
- **Loss of a pair.** The two squared peak scores, less the largest sum of the two squared scores on one allowed orbit
  through both places. The orbits are those of [one_sector_set.py](one_sector_set.py), 29,029 pairs of distance and
  radial speed from 13.5 to 1,000 au, with errors of motion up to 12 arcsec a day a component.
- **The present linker** is read on the same orbits: its least chi-square, linked under 4.
- **Chance.** The three pairings with a reversed list, 750,000 pairs, hold no body.
- **Planted pairs.** The 512 moving bodies a sector of [PREDICTIONS-moving-bodies.md](PREDICTIONS-moving-bodies.md) are
  searched again, and the surface is now kept of every one found at 5 or more. Each of sector 19 is paired with each of
  sector 45, on the orbits of 2003 UP292 turned to their own motions. The orbits of the three other real pairs are read
  beside it.
- **Equal chance.** The bar of the surface linker is the loss under which as many chance pairs lie as the present linker
  links under 4. At that bar the two shares of planted pairs of score 5 to 6.5 in both sectors are compared.

## Known

- The 250 by 250 lists link 13 of the 187,500 chance pairs of CCD 4 and sector 45 under 4.
- Planted pairs of score 5.5 to 6.5 and 5.0 to 6.5 lose a median of 3.83, 0.95 of them under 11.2. The present linker
  refuses 0.16 of them. 2003 UP292 loses 6.44, 2003 VS2 0.33, Chaos 9.86.

## Predictions

- **SL-1.** The present linker links 25 to 100 of the 750,000 chance pairs, as the 13 of 187,500 promise.
- **SL-2.** A bar of 11.2, which would keep 0.95 of the planted pairs, lets in at least twice as many chance pairs as
  the present linker. A loss of 11.2 allows errors of about 2.9 arcsec a day where the present bar allows 2.1.
- **SL-3.** At equal chance the surface linker gains nothing that matters: its share of planted pairs lies less than
  0.05 above that of the present one. Against it: 0.05 or more.
- **SL-4.** At equal chance 2003 UP292 stays unlinked, and 2003 VS2 links.

**What follows.** The surface linker replaces the present one when SL-3 fails, and not otherwise. A gain at equal chance
is the only one that counts, since either linker keeps more bodies under a looser bar.

A share of planted pairs is no share of sky bodies: each pair joins two bodies planted apart, and all pairs share 512
bodies a sector, so its error is that of some hundred bodies and not of the number of pairs.

## Addendum: a joint bar, recorded 2026-12-31T23:49Z, before any pair of CCD 3 is formed

The first reading is in [reading.txt](surface-link/reading.txt). SL-3 failed by a gain of 0.0575 +- 0.0224, so the rule
above would replace the linker. An exploratory read of the same tables speaks against that: of planted pairs that both
score 6.5 or more, a loss under the equal-chance bar of 8.03 keeps 0.834 and the present linker 0.983, and Chaos, which
the present linker links, loses 9.80. A small error of motion costs a high score more, so one bar of loss is too strict
for bright bodies. The comparison of SL-3 covered scores of 5 to 6.5 alone.

**The joint bar** links a pair with a chi-square under 3 or a loss of at most 6.88. On the chance pairs of CCD 4 it links
42, as the present linker does; the bar of 6.88 was set for that. It keeps 0.870 of the planted pairs of 5 to 6.5 (0.810)
and 0.960 of those of 6.5 or more (0.983). It was chosen after these numbers were seen.

**Fresh chance pairs.** The 250 highest forward and reversed peaks of CCD 3 of sector 19 with the lists of sector 45:
three pairings with a reversed list, 750,000 pairs. Their surfaces exist and no pair of them has been read.

- **SL-5.** The present linker links 25 to 100 of them.
- **SL-6.** The joint bar links as many as the present linker: the two counts differ by at most twice the root of the
  number of pairs that one links and the other does not.

**What follows.** If SL-6 holds, lists with surfaces are read with the joint bar, and lists without them with the present
linker. If it fails with more chance pairs, the present linker stays for both. The planted shares are not fresh, and this
run does not test them.

## Second addendum: chance pairs that count, recorded 2027-01-01T00:19Z, before any of them is formed

Outcome of the first addendum: SL-5 fails and SL-6 holds without weight. The present linker and the joint bar link the
same 2 of the 750,000 pairs of CCD 3, where CCD 4 gives 42. Few allowed orbits join the sky of CCD 3 to that of sector 45.
Two pairs cannot tell two linkers apart, so the rule "if SL-6 holds" is not applied.

**Rolled pairs.** Each peak of CCD 4 keeps its place and takes the motion and the surface of the peak 125 ranks further in
the list of its own pass, around the end. The places keep the geometry of CCD 4, no motion belongs to its place, and so
all 1,000,000 pairs are chance pairs. The bars stay 4 for the present linker, and 3 and 6.88 for the joint bar.

- **SL-7.** The present linker links 35 to 85 of them; 42 of 750,000 promise 56.
- **SL-8.** The joint bar links as many: the two counts differ by at most twice the root of the number of pairs that one
  links and the other does not.

**What follows.** If SL-8 holds on at least 25 links of the present linker, lists with surfaces are read with the joint bar,
and lists without them with the present linker. If it fails with more chance pairs, the present linker stays for both. A
smaller number of links decides nothing, and the present linker stays.

## Correction, 2027-01-01

The first addendum says that the joint bar links 42 chance pairs of CCD 4. It links 41: the pair that the bar was set by
loses 6.8804, and 6.88 is that number rounded down. The equal-chance bar written 8.03 is 8.035. The bar stays as it was recorded, and every count uses it. The orbits
of the three other real pairs, which the method promises, were first read after a review asked for them.

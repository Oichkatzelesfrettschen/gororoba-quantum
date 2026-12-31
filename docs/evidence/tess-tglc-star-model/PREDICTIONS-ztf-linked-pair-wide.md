# Prediction for the wider ZTF stack along a linked pair

Recorded 2026-12-30T19:53Z, before any map, null cell, body or target of this run is computed. It succeeds the [first
run](PREDICTIONS-ztf-linked-pair.md), whose reading did not hold up.

## What was wrong with the first run

An outside reader showed that the first run searched the orbits with a chi-square under 4, the limit by which a pair
links, and drew its planted bodies from the same orbits. A pair links by the best orbit through it, 2.14 here. The
true orbit of a body lies above that by the errors of its motion, and with the scatter of the linker it passes 4 in 39
percent of cases. Those orbits were neither searched nor planted, so 63 of 64 recovered at r 22.2 says nothing of
them. The bodies had also one color, no body brighter than r 21.8 was planted, and each stood 1.06 arcsec from the
place where it was looked for.

## What changes

- **Orbits.** Chi-square under 9 at 1.05 arcsec a day: 4,395 tracks from 53.6 to 58.4 au. The places of the second
  peak are a grid and a ring of 48 arcsec, which closes a gap of the first grid.
- **Bodies.** Each is one that could have given the two peaks. Its places and motions are off by the errors that
  [faint planted bodies](PREDICTIONS-faint-motion.md) of score 5.5 to 6.5 show in the two sectors, and no limit is set
  on its chi-square, so that a body outside the searched orbits counts as lost. 64 at each of r 20.6, 21.4, 21.8 and
  22.2, every other one with g - r of 1.1 in place of 0.65 (seed 30502, index 6 of
  docs/evidence/anu_qrng/draw-2026-12-28T194132Z.json; the first run took 27736, index 5).
- **Refusals.** The target opens only with all images, all 164 null cells, all bodies, a passing control and every
  loaded file of the repository committed.
- **Kept.** Images, null cells, the radius of 24 arcsec and the rule: a share of the null of at most 0.01, the target
  counted.

## Predictions

- **W-1.** The largest null cell lies between 6.2 and 7.3; the first run had 6.46 with half the tracks.
- **W-2.** At least 58 of the 64 bodies pass at each of r 20.6, 21.4 and 21.8, and at least 50 at r 22.2. Under 58 at
  r 21.8 leaves the pair open.
- **W-3.** The target does not pass.
- **W-4.** 2007 XV50 passes on the orbits that join its own peaks.

## Known before this record

The target scored 5.43 on the narrower orbits and 6.374 in the widest search of the place, so W-3 is again no strong
test, and the planted bodies carry the reading. The first run's tables stay in
[ztf-linked-pair/narrow](ztf-linked-pair/narrow/reading.txt).

## A second draw of the bodies

Added 2026-12-30T21:35Z, after the target was opened and before any body of this draw is planted. The images, the
orbits searched, the null and the target do not change. An outside reader found two faults of the first draw. Its
errors of motion were smaller than the scatter of the linker, so no body fell outside the searched orbits, where 3 in
100 real ones would. And 4 of 256 bodies stood more than 24 arcsec from the place, where the target is not looked for,
and were counted as found.

- The four errors of motion have the scatter of the linker, 1.05 arcsec a day (seed 43638, index 7).
- A body counts only where the target is looked for.
- **W-5.** At least 58 of 64 bodies pass at each of r 20.6, 21.4 and 21.8, and at least 50 at r 22.2. Under 58 at r
  21.8 leaves the pair open.

The first draw is kept in [ztf-linked-pair/first-draw.tsv](ztf-linked-pair/first-draw.tsv).

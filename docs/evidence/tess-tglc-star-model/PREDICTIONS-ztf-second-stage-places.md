# Prediction for the ZTF stacks of the 97 new places

Recorded 2026-12-29T02:30Z, before any of the 97 places is searched. The question and the joint false-alarm rate are
those of [DESIGN-ztf-second-stage.md](DESIGN-ztf-second-stage.md); this record fixes what that text leaves open.

## Inputs

- The places are the 97 in reach that no earlier stack has read: every row of `depth-ccd3.tsv` and `depth-ccd4.tsv` in
  [ztf-second-stage](ztf-second-stage) with `in_reach` 1, less the first of each CCD.
- The images are difference-image cutouts along the forward tracks, sized by date by
  [ztf_second_stage_fetch.py](ztf_second_stage_fetch.py), under a ceiling of 70 GB. A file the archive lacks is
  recorded and left out.
- [ztf_second_stage_stack.py](ztf_second_stage_stack.py) runs the stack's own arithmetic. On the body of CCD 3 it
  gives every cell of the tracked table. Each night is divided by the spread its own map shows where that is above 1.
- The family of a place beyond 90 au runs to 1.45 times its trial distance. Against an end at 130 au that adds one
  orbit at two of 37 places and at most 3.2 arcsec of displacement.
- Each grid's weight floor is a quarter of the weight at its own center, one floor for the target and its nulls.

## Rule

- **Null.** The 80 offset cells of each place whose covering images carry at least half of the stack's weight, 10^(0.8
  maglimit). No cell is dropped for a catalogued body near its track: such a cell raises the bar.
- **Scale.** Each null cell is scaled by the mean and standard deviation of the other covered cells of its place, the
  target by those of all of them. All scaled null cells form one pool.
- **Bar.** A target passes when its share of the pool, itself counted, is at most 0.05 / 97 = 5.2e-4. At 80 cells a
  place the pool holds 7,760, so at most three of them lie at the target's score or above.
- **Places unlike the others.** A place with 7 or more cells over the pool's bar at 0.01, where 0.8 are expected, has
  a null of its own kind, and its target is unread. If more than 5 places are, the pool is refuted and no target is
  read.
- **Flag.** [places-flags.tsv](ztf-second-stage/places-flags.tsv) marks the 49 places whose TESS track over the sector
  comes within 2 px (42 arcsec) of a Gaia DR3 star of G 12 or brighter or of a 2MASS extended source of K 12 or
  brighter. The two classes are reported apart, and the flag changes no bar.
- **Depth.** Nine places take 64 injected bodies at r 21.4, 21.8 and 22.2: one in 12 of the 97, from the shallowest
  limit to the deepest.
- **Order.** `open` computes the target cells for the first time, and stops unless this record, the flags, the nulls
  and the bodies are committed as they stand.

## Predictions

- **S-1, the bar.** The pool puts 0.05 / 97 between 4.5 and 7.5 sd over a place's mean. The Gumbel law of the design
  gives 5.5, and leaving each cell out of its own scale widens that a little.
- **S-2, the pool.** At most 5 places have 7 or more cells over the bar at 0.01.
- **S-3, the depth.** At 7 or more of the 9 places the magnitude at which half of the bodies pass lies within 0.2 mag
  of the metadata limit moved to the place's own bar. A half beyond r 22.2 agrees when that limit is 22.0 or fainter.
  Against it: 6 or fewer.
- **S-4, the targets.** None of the 97 passes. The forward list shows no excess of places over the reversed one, and
  0.05 false passes are expected. Against it: one or more.
- **S-5, the targets as a group.** Between 4 and 17 targets lie over the pool's bar at 0.1, where noise gives 9.7.
  More would say that faint bodies or shared residuals sit under the bar; fewer, that the offset cells are no fair
  null.

A target that passes is no discovery. The five tests of the stack's discovery standard, its reversed track and a check
against the catalogued bodies follow under a further record.

## Known before this record

- No place of the 97 has been searched. The cutouts of the first were opened to check their size, noise and coverage,
  and its nightly maps were timed; no score was computed.
- The flag was counted. Exploratory: 48 of the 97 tracks pass a star of the flag's brightness, where the same tracks
  shifted by 400 to 1,400 arcsec give 45.7. The admitted peaks do not gather near bright stars.
- Two of the places on CCD 3, at (1559, 86) and (1552, 85), lie 7 TESS pixels apart, so some of their null cells share
  sky.

## Masked pixels in the cutouts, 2026-12-29T02:43Z

The null cells of the first three places (12, 25 and 30 of CCD 3) were searched under the record above and gave
nonsense: median S of 4.36, 5.21 and 10.90, and an expected S at r 21.8 of 170, 92 and 49 where the CCD 3 body's field
gives 15. No target cell was computed. The predictions and the rule stay as they are; the input changes.

- **Cause.** A quadrant codes a masked pixel as the integer -2147483647. The cutout service scales that integer like
  data, so masked pixels come back as numbers 0.5 wide in spread, and a block of them passes for a block of almost no
  noise.
- **Repair.** The band lies 4.5 or more below every true pixel of the quadrant, and the driver masks it again. On 100
  retained quadrants decoded the same wrong way it recovers the mask pixel for pixel. Of the 2,114 cutouts then held,
  2,112 carry such a band, of up to 71 percent of the image.
- **After it** the three places give an expected S of 14.6, 15.9 and 24.6 and null medians of 6.16, 6.57 and 6.96.

The cutout probe of 101 pixels had compared equal to its quadrant because it held no masked pixel.

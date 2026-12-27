# Result: the orbit contrast is not a unit normal, and noise peaks and sources lean to opposite orbits

Sector 19, 15 by 15 search (V4 background), camera 1 CCD 3, camera 1 CCD 4 and camera 3 CCD 2; for the injections
of camera 1 CCD 4 the 7 by 7 lists, by the amendment. Record and amendment: [PREDICTION.md](PREDICTION.md). Rows of
snr 5.5 or more: [tables/](tables/), `peaks-NAME.tsv`; statistics: [contrast.tsv](tables/contrast.tsv), which
`orbit_contrast.py table tables --check` recomputes. No card and no random input.

The record predicted, from Gaussian bins and a constant source, that the contrast c of the two orbit scores is a
unit normal variable for a noise peak and for a source alike, so that a split of the sector in time decides
nothing. The control holds, and five of the six predictions fail in the same direction: the assumptions do not hold
on these cubes.

## Registered outcomes

| | Prediction | Measured | Outcome |
|---|---|---|---|
| control | r equals its orbit parts to 0.002 on every row | every row of the four tables | holds |
| C1 | reversed peaks: mean within 0.2, sd 0.85 to 1.15 | mean +0.02, -0.32, -0.34; sd 1.45, 1.52, 1.56 | fails on every CCD |
| C2 | reversed peaks at 77.8 au and more: sd 0.80 to 1.20; 1.3 or more counts against | sd 1.46, 1.57, 1.73 | counts against on every CCD |
| C3 | injection peaks: mean within 0.25, sd 0.85 to 1.20 | mean -0.25, -0.24, -0.63; sd 1.18, 1.24, 1.23 | holds on CCD 3; fails on the other two |
| C4 | reversed against injections, Kolmogorov-Smirnov p above 0.05; under 0.01 counts against | p 0.016, 0.46, 0.009 | fails on CCD 3, holds on CCD 4, counts against on camera 3 |
| C5 | the cut at 2.5 keeps 97 percent of injections and removes 4 percent or fewer reversed peaks; the largest reversed peak passes | keeps 95.7, 95.5, 91.7 percent; removes 7.1, 10.5, 11.6 percent; the largest passes on each CCD | fails in its two shares; R does not move |
| C6 | the four forward peaks above R on camera 3 CCD 2 have a contrast within 2.5, and (213, 1966) within 1.5 | -1.47, +2.28, -0.15, +0.67 | holds |

The order of the CCDs in a cell is camera 1 CCD 3, camera 1 CCD 4 (15 by 15 for the reversed peaks, 7 by 7 for the
injections), camera 3 CCD 2. On the 7 by 7 lists of CCD 4 the reversed peaks give mean -0.31 and sd 1.46 (1.50 at
77.8 au and more).

One flaw of the record: the reversed pass runs the bins backwards, so its first orbit is the second orbit of the
sector and its contrast has the opposite sign in terms of the sector's orbits. C4 as registered compares the two
sets without that flip. The reading below uses e, the excess of the sector's first orbit: e = c on the forward and
injection passes and e = -c on the reversed pass.

## What the lists show (exploratory, read after the table)

| CCD | reversed peaks: mean e, sd | forward peaks: mean e, sd | injection peaks: mean e, sd |
|---|---|---|---|
| camera 1 CCD 3 | -0.02, 1.45 | -0.03, 1.49 | -0.25, 1.18 |
| camera 1 CCD 4 | +0.32, 1.52 | +0.29, 1.59 | (7 by 7) -0.24, 1.24 |
| camera 3 CCD 2 | +0.34, 1.56 | +0.39, 1.43 | -0.63, 1.23 |

- **Noise peaks are wider than sources.** The contrast of an injection peak has a standard deviation of 1.0 to 1.2
  (1.01 to 1.20 at snr 9 and more), and that of a reversed or forward peak 1.4 to 1.7, at snr under 6 as at snr 6
  and more. A maximum of the search draws its score from one orbit more often than a constant source does.
- **Noise peaks lean to the first orbit on two CCDs.** In the sector's own orbits the reversed and the forward
  peaks agree: +0.32 and +0.29 on camera 1 CCD 4, +0.34 and +0.39 on camera 3 CCD 2, and zero on camera 1 CCD 3.
  Two passes with opposite time order giving one sign is what an excess of noise in the first orbit gives, and not
  what a population of sources gives.
- **Sources lean to the second orbit.** Injections of constant flux read e of -0.25, -0.24 and -0.63. On camera 3
  CCD 2 the ratio e / r is -0.043 to -0.054 at each of the four injected distances and -0.031 to -0.062 at each of
  the four fluxes: a deficit of about a tenth of the flux in the first orbit, the same at 33 as at 80 au. The three
  catalogued bodies above R on CCD 4 read +0.26, -0.28 and -1.96.
- **A one-sided cut has some power and is not registered.** e above 1.5 holds 13 to 25 percent of the noise peaks
  and 5.5 to 8 percent of the injection peaks. It would remove the largest reversed peak of camera 3 CCD 2 (e
  +1.61) and the next (+2.42), and move R there from 6.825 to 6.604; on camera 1 CCD 3 and CCD 4 at 15 by 15 the
  largest reversed peak stays. The cut was chosen on these lists and tests nothing on them.

## Mechanism, as a hypothesis with its test

`pixel_variance` of the engine gives each pixel one variance for the whole sector (the scaled median absolute
deviation over all bins), and the matched filter weights every bin of a pixel alike. A pixel whose noise is larger
in one orbit, from scattered light, pointing or a stellar residual that changes, is then over-weighted in its noisy
orbit, and the maxima of the search collect such pixels: a wide contrast, and a lean to the orbit that is noisier
on that CCD. A variance per pixel and orbit removes that advantage. The test is a search variant with that
variance, read by the reversed threshold and the recovered faint injections of a CCD against the present ones,
under its own prediction.

The deficit of a constant source in the first orbit has no measured cause here. Candidates: a point-spread
function that differs between the orbits against one fitted for the sector, or a background step that removes more
of a source in one orbit. It bounds what any consistency test can ask of a real body: equal flux in the two orbits
is not what a constant source shows on camera 3 CCD 2.

## The forward peak at (213, 1966)

Its contrast is -1.47: the first orbit is short of its share, on the side where the injections of that CCD lie
(mean -0.63, sd 1.23) and away from the forward noise peaks (mean +0.39, sd 1.43). The two normal densities at
-1.47 stand at about 2 to 1 for the injection side, from sets chosen after the fact and with the peak inside the
forward set. The registered cut passes it, as it passes the largest reversed peak. The time split does not decide
this peak.

## Limits

- Two orbits, peaks of snr 5.5 and more, and lists of 200 peaks a core; the contrast of the bulk of tracks is not
  in the lists.
- The injection peaks are the largest listed peak within 2 px of each place, and 2 to 55 of 256 injections have
  none at 5.5 (two on camera 3 CCD 2, 24 on camera 1 CCD 3, 55 on the 7 by 7 lists of CCD 4).
- Every statement under "What the lists show" was read after the table and names its own test.

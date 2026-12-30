# Linking two sectors by one orbit: result

[Predictions](PREDICTIONS.md), [counts](links.tsv), [text](links.txt), `sector_link_control.py run`. The solver is
`gororoba_quantum/tess/sector_link.py`.

Judged with the published scatter of 1.05 arcsec a day, the linker joins 97 percent of the same-body pairs over 27 days
and all of them over three and four years. Two lists of false peaks link by chance in 1 pair of 2,500 at most, and in 1 of
1,300 when the second list lies where bodies move to. SL-1 and SL-3 hold, so by the rule of the record the linker is
usable for a second sector. That is a verdict on the solver: it proposes pairs, no field that sector 20 sees was
tested, and a link alone is no detection.

**These counts replace those of a first run, whose solver was at fault.** The first run linked 0.909 of the pairs of
sectors 19 and 20 and failed SL-1. Its solver walked to the orbit of least chi-square, which over 27 days is often one
that the limits refuse, and then reported no orbit although allowed ones lay beside it under the level. The fault was
found by a grid search after those counts were read, and separately by a reviewer. The repair followed with SL-1 in view.
It was tried first on every eleventh sector 20 pair, where a plain grid found no link that it missed; then came the
counts below, and then the denser search. It also widens the radial speeds searched toward the Sun. The limits on an
orbit are unchanged, and a pair counts as linked only on an allowed orbit found under the level, so a fault of the
search can lower a count and cannot raise it. That makes SL-1 safe, and it makes the counts of chance links in SL-3 lower
bounds. The first counts are in [first-run](first-run/links.txt).

| Sector 19 with | Scatter, arcsec a day | Same body, of 9,690 | Two bodies, of 1,406 | Two false peaks, of 62,500 |
|---|---:|---:|---:|---:|
| 20 | 1.05 | 9,401 (0.970) | 0 | 0 |
| 59 | 1.05 | 9,690 (1.000) | 0 | 16 (2.6e-4) |
| 73 | 1.05 | 9,690 (1.000) | 2 | 25 (4.0e-4) |
| 20 | 0.56 | 6,073 (0.627) | 0 | 0 |
| 59 | 0.56 | 8,370 (0.864) | 0 | 2 (3.2e-5) |
| 73 | 0.56 | 8,358 (0.863) | 0 | 3 (4.8e-5) |

| Id | Verdict | First run |
|---|---|---|
| SL-1, 95 percent of the same-body pairs link at the published scatter | holds, 0.970, 1.000 and 1.000 | refuted, 0.909 |
| SL-2, 75 to 92 percent link at the scatter of this search | refuted by sector 20, 0.627; sectors 59 and 73 read 0.86 | the same, 0.580 |
| SL-3, at most 1 false pair in 1,000 links in sectors 59 and 73 | holds, 16 and 25 of 62,500 | holds, 16 and 22 |
| SL-4, more false pairs link with sector 20 than with sector 59 | refuted, 0 against 16 | the same |

Both scatters judge the same pairs with the same errors, which are those of this search, 0.56. The scatter 1.05 is the
wider cut: it keeps more bodies and more chance links.

Han et al. (arXiv 2611.18452, section 2.4) report 18 links in 184,550 pairs with a control detection, 1.0e-4, and 10 in
13,038 pairs of different known objects, 7.7e-4.

## Checks added after the first run

- **A denser search.** [dense.txt](dense.txt) (`sector_link_control.py dense`) links a sample of pairs again from twice
  the starting distances, with three times the radial speeds and three times the steps. Of 2,499 pairs the same number links in
  each of the six sets, and no chi-square under 10 falls by more than 0.1. In 17 pairs of false peaks the denser search
  finds an allowed orbit where the solver reports none, none of them under 10. Both searches share their code.
- **A plain grid.** [grid.txt](grid.txt) (`sector_link_control.py grid`) shares the motions and the limits with the solver
  and none of its search. It links 0 of the 289 same-body pairs of sector 20 that the solver leaves out, and all 313
  sampled same-body pairs that link. Of samples of 122, 406 and 406 pairs of false peaks without a link it links
  0, 0, 0. None of about 400 still allows some 0.7 percent missed at 95 percent confidence, which is
  more than the rate of chance links itself, so the chance counts of the years-long pairs stay lower bounds.
- **Other pairings of the errors.** With the second error 1 or 37 places down the list in place of 7, sector 20 links
  0.974 in both, and sectors 59 and 73 at least 0.997.
- **False lists where bodies would be.** The two false lists share one patch of sky, while the bodies move on by a median of
  5.5 degrees of longitude to sector 59 and 7.1 to sector 73. With the second list moved on by that much and one entry
  for each pixel, 15 and 33 of 44,308 pairs link, 3.4e-4 and 7.4e-4. The second is nearly twice the rate of the table.
  The bound of SL-3 would be 44 of these pairs, and a count of 33 does not exclude a rate at that bound.

## Reading

- Over 27 days the errors of motion and the unknown place within a pixel together cost the pairs. [parts.txt](parts.txt)
  (`sector_link_control.py parts`, exploratory, 881 pairs) links 0.636 at 0.56 arcsec a day as run, 0.764 without the
  spread in the pixel and 0.984 without errors of motion. A spread of a pixel in both sectors is an error of 0.32 arcsec
  a day over 27 days and of 0.01 over three years, where leaving it out changes nothing.
- A 27-day arc hardly measures the radial speed. With the orbit limits lifted, half of the fits run to the largest
  speed the search allows, 1.05 of escape, and the share rises to 0.673 only. Over three and four years the median is
  0.1 of escape with the limits or without.
- SL-4 expected a short arc to constrain less. It constrains more: two places 27 days apart fix the motion between
  them, and two unrelated peaks of a wide field are seldom that close.
- Two lists of 250 false peaks give 16 to 33 chance links over years at the published scatter, and 2 to 7 at 0.56. A
  blind link between two such lists needs a third sector or a stack along the orbit before it counts as a body.

## Limits

- **The 38 bodies cannot be seen in sector 20.** (The detector counts, latitudes and the 42 percent below were computed
  apart with the TESS pointing model and the solutions of the fields, and no command here retains them.) They lie 5 to 18 degrees from the ecliptic, and the TESS pointing
  model puts none of them on a detector there, against 28 in sector 19, 17 in sector 59 and 24 in sector 73. The
  sector 20 row tests the solver on a 27-day arc. It does not test a field that both sectors see, such as camera 3 CCD 2
  of sector 19, which lies 53 to 66 degrees from the ecliptic.
- The inclination limit of 60 degrees refuses every orbit through a place beyond 60 degrees of latitude, 42 percent of
  that field.
- A false list of the second sector is that of another CCD of sector 19, with its trial distances and velocities read
  at the later date. A search of that date has other false peaks.
- The 9,690 pairs of a set repeat 38 bodies and 255 errors, so they are not independent trials.
- The errors belong to bodies planted on whole pixels at 0.91 e/s and more in one CCD, most of them well above the
  threshold. Fainter bodies have larger errors, and the share for them is not measured.
- Errors of column and row are added as east and north, without the turn of the detector.
- The search covers 13.5 to 1,000 au at the first sector.
- The tests compare the steps of the solver with a numerical integration and its motions with the Horizons tracks. A
  [second Lambert code](RESULT-lambert.md) gives the same orbits on the 38 bodies and the same links on two samples. At
  the limits it differs on some orbits, mostly over 27 days, and an integration sides with this solver.

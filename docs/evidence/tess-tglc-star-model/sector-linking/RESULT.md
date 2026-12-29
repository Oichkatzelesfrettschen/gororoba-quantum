# Linking two sectors by one orbit: result

[Predictions](PREDICTIONS.md), [counts](links.tsv), [text](links.txt), `sector_link_control.py run` (28 minutes on five
loaded cores). The solver is `gororoba_quantum/tess/sector_link.py`.

Between sectors three and four years apart the linker joins every pair of the same body and 1 false pair in 3,000 to
4,000. Between sectors 19 and 20, 27 days apart, it joins 91 percent and no false pair. The rule of the record asks for
95 percent in each sector pair, so **the linker does not pass as a whole**.

| Sector 19 with | Scatter, arcsec a day | Same body, of 9,690 | Two bodies, of 1,406 | Two false peaks, of 62,500 |
|---|---:|---:|---:|---:|
| 20 | 1.05 | 8,811 (0.909) | 0 | 0 |
| 59 | 1.05 | 9,690 (1.000) | 0 | 16 (2.6e-4) |
| 73 | 1.05 | 9,690 (1.000) | 2 | 22 (3.5e-4) |
| 20 | 0.56 | 5,618 (0.580) | 0 | 0 |
| 59 | 0.56 | 8,367 (0.863) | 0 | 2 (3.2e-5) |
| 73 | 0.56 | 8,357 (0.862) | 0 | 2 (3.2e-5) |

| Id | Verdict |
|---|---|
| SL-1, 95 percent of the same-body pairs link at the published scatter | refuted by sector 20, 0.909; sectors 59 and 73 read 1.000 |
| SL-2, 75 to 92 percent link at the scatter of this search | refuted by sector 20, 0.580; sectors 59 and 73 read 0.86, as normal errors give |
| SL-3, at most 1 false pair in 1,000 links in sectors 59 and 73 | holds, 16 and 22 of 62,500 |
| SL-4, more false pairs link with sector 20 than with sector 59 | refuted, 0 against 16 |

Han et al. (arXiv 2611.18452, section 2.4) report 18 links in 184,550 pairs with a control detection, 1.0e-4, and 10 in
13,038 pairs of different known objects, 7.7e-4.

## Reading

- The two shortfalls are those of the 27-day pair. An exploratory repeat on every eleventh pair (881) links 0.899 as
  run, 0.927 without errors of place and 0.998 without errors of motion, so the motion errors carry the loss.
- SL-4 expected a short arc to constrain less. It constrains more: two places 27 days apart fix the motion between
  them, and two unrelated peaks of a wide field are seldom that close.
- Two lists of 250 false peaks give 16 to 22 chance links over years at the published scatter, and 2 at 0.56. A blind
  link between two such lists needs a third sector or a stack along the orbit before it counts as a body.

## Limits

- A false list of the second sector is that of another CCD of sector 19, placed on the first field, with its trial
  distances and velocities read at the later date. A search of that date has other false peaks.
- The 9,690 pairs of a set repeat 38 bodies and 255 errors, so they are not independent trials.
- The errors belong to planted bodies of 0.91 e/s and more in one CCD. The share for fainter ones is not measured.
- The solver agrees with a separate integration of 24 orbits to 4e-13 in place. A second Lambert code has not been
  compared.

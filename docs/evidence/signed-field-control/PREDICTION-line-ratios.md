# Prediction: gas velocity spread and line ratios of the galaxies that agree under no fit

Written before any line ratio of the 40 galaxies is read. Script: [line_ratios.py](line_ratios.py).

## Mechanism

Shocks and winds broaden the gas lines and raise [N II] 6585 over H-alpha in the same places. Gas lit by young stars in an ordered disk is
narrow with a low ratio, and gas lit by old stars has a high ratio, a faint H-alpha (equivalent width below 3 Å) and a width near that of the stars. An axis
of the gas that differs from the stars' means less when the gas is a wind. Neither quantity gives an axis, so neither can assign T or D, and the three galaxies short
of H-alpha stay undecided whatever this run reads.

## Readings

A spaxel enters when H-alpha and [N II] both reach three times their error. The instrument's width is taken off. Errors count one point per 2.5 arcsec beam.

- **Galaxy-wide.** The width rises with [N II]/H-alpha when their rank correlation exceeds zero by 1.96 errors, on 8 beams or more.
- **Against the stars.** Spaxels whose gas moves 100 km/s or more against the stars are compared with the others, on 2 beams or more each. "Wider and
  higher" needs both quantities larger by 1.96 errors.

Rivals. Beam smearing widens lines at the center, where a weak nucleus raises the ratio, and gives the first reading without a shock. A faint line has a noisy width; the H-alpha
signal to noise of both sides is recorded for that. The 35 other galaxies measure how often either reading appears without a disagreement.

## Known before

The median gas widths of the five on their H-alpha spaxels (152, 0, 90, 86 and 272 km/s in the order of the table of [README.md](README.md)), their H-alpha spaxel counts, that the
H-alpha of 10213-6102 is mostly night sky, and the velocities of 10215-6101 by wedge.

| ID | Predicted | Against it |
|---|---|---|
| R-1 | of the 35 control galaxies at most 12 rise galaxy-wide, and at most 2 read "wider and higher" against the stars | more: the reading is common without a disagreement and says little |
| R-2 | 10213-6102 keeps under half of its 148 H-alpha spaxels, since a sky line has no [N II] beside it, and gives no reading | half or more, or a reading |
| R-3 | 10217-1902 and 10214-12704 have too few beams for either reading | a reading |
| R-4 | 10215-6101 has the beams for the split and does not read "wider and higher" | it does: the gas against the stars looks like a wind or a shock |
| R-5 | 10215-6101 has a median equivalent width below 3 Å, and most of its four-line spaxels lie outside the star-forming curve | either fails |
| R-6 | 10215-1902 does not rise galaxy-wide, as a displaced disk would; a one-sided wind would rise | it rises |

## Amendment after the first run and its reviews

The first run counted one independent point per beam everywhere. This is a repair on the same data and no fresh test.

- For the comparison of two regions the count is one point per two beams, the rule of noise_area.py. For the correlation of two maps it stays one point per beam, since there the product of the two autocorrelations enters (Bartlett).
- A split that complete separation could not pass gives no reading. The limits of 8 and 2 beams stay.
- The diagram is recorded for the gas with and against the stars, beside their shares of the H-alpha light.
- The width over the width of the stars is dropped, since the stellar width was not corrected for the instrument.
- [O I] 6302 over H-alpha by side and the width of the gas approaching at more than 50 km/s are recorded as exploratory readings, chosen after the maps were seen. So are the fluxes of [O I], H-alpha and [N II] summed by side without a cut on the line, and in the spaxels without H-alpha.

One reading changes: 10215-6101 read "not both" against the stars and now gives no reading. The 7 control galaxies that rise stay.

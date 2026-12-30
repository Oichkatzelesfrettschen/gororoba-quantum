# Predictions: the line-energy error on fresh draws, and one public count file

Written before the seeds of the fresh draws exist and before any count of the public file is read. `energy_scatter.py`,
`public_counts.py` and `gororoba_quantum/spectra/ogip.py` hold the rules and are committed with this file.

## The line-energy error

**What was known.** E1 divides the median stated error by the standard deviation of the energies and asks for 0.85 to
1.15. It reads 0.87 and 0.845 on the two opened seeds. On those same draws (exploratory):

| Error over standard deviation | record seed | pull seed |
| --- | --- | --- |
| median of the stated errors | 0.874 | 0.845 |
| root mean square of the stated errors | 1.015 | 1.008 |
| median of the errors from the profile of the statistic | 0.885 | 0.857 |

**Mechanism.** If every draw states its own right error, the variance of the energies is the mean of the squared errors.
The stated errors differ from draw to draw by 35 to 38 percent, because the fitted flux does, so their root mean square
lies above their median. The ratio of E1 is then below one for right errors. The rival is a stated error that is too
small because the statistic is no parabola; the profile of the statistic would then give a clearly larger error.

**Test.** 4000 fresh draws at the planted exposure and 2000 at four times that exposure, where the flux is better known
and the errors differ less. On the pull seed with 400 draws (exploratory) the median ratio is 0.68, 0.89, 0.95 and 0.99
at 0.5, 1, 2 and 4 times the exposure. At half the exposure the root-mean-square ratio is 0.88, so the stated errors
do fall short there; the fresh draws do not cover that regime.

| Item | Prediction | Counts against it |
| --- | --- | --- |
| S1, root mean square over standard deviation | 0.95 to 1.05 at both exposures | outside at either: the errors are wrong and not only spread |
| S2, median over standard deviation, planted exposure | 0.82 to 0.90 | outside |
| S3, the same at four times the exposure | 0.94 to 1.03, and at least 0.06 above S2 | outside, or a smaller rise: the spread of the errors is not the cause |
| S4, profile error, median ratio less that of the stated error | at most 0.03 at the planted exposure | more: the shape of the statistic matters |
| S5, coverage at both exposures | 0.64 to 0.71 | outside |
| S6, stated errors times 1.25 or 0.8 | the root-mean-square ratio leaves 0.90 to 1.10 | either stays inside |

The goal set for this quantity is a median error within 15 percent of the scatter. S2 straddles that line, so its pass
or failure on one seed says little; S1 is the like-for-like comparison. Both are reported.

## The public file

The Circinus galaxy, XMM-Newton observation 0111240101 (2001-08-06), pn camera, full-frame mode: source and background
spectra of the pipeline and the response file that the source header names, from the HEASARC archive. Archive policy text
of an [earlier announcement](https://heasarc.gsfc.nasa.gov/docs/xmm/ao8_policy/node49.html) states a proprietary period of one
year, after which the data are public; no license text was found on the archive pages that were opened. The files stay outside the
repository; `public_counts.py` holds their sha256. Only headers and the response were read before this file.

**Published value.** 6.400 +- 0.001 keV in the rest frame, from the 2001 spectrum of this observation
([Arevalo et al. 2014](https://arxiv.org/abs/1406.3345)); the text gives no confidence level. The paper fits 5 to 8 keV with a
power law, an iron edge and three Gaussian lines. The fit here takes one Gaussian over a straight continuum from 5.4 to 6.8 keV,
below the K-beta line and the edge.

**Width and frame.** A Gaussian fitted to the response at 6.4 keV has a width of 79 eV and a center within 0.1 eV of the
photon energy, so channel energies serve for this line. The width is held at 79 eV. The measured energy is multiplied by
1.001448, the galaxy's redshift, a change of 9 eV.

**Errors.** The nominal goal of the pn energy scale is 10 eV ([arXiv:1404.3561](https://arxiv.org/abs/1404.3561), which finds a
larger offset in another observation). The line of the same galaxy moves by 34 eV in a 2013 observation, which the paper lays to
calibration. The two statements below are kept apart.

| Item | Prediction | Counts against it |
| --- | --- | --- |
| F1, background scale | 2013300 / 2838400 = 0.7093, the two exposures being equal | another value |
| F2, rest energy against 6.400 | within the errors of both fits and 10 eV of energy scale, in quadrature | outside |
| F3, the same with the errors of the two fits alone | outside: the counting errors are near 1 eV, and the Compton shoulder below the line and the energy scale each move it by more | inside |
| F4, channel energies declared 50 eV high | F2 fails | F2 still holds, and the check has no force |
| F5, groups of 2 and 8 channels, and a window of 5.6 to 6.7 keV | each moves the energy by under 5 eV | more |
| F6, statistic over degrees of freedom | above 1.5: a straight line and one Gaussian leave out the shoulder and the shape of the response | 1.5 or less |

F2 cannot tell a rest-frame value from an observed one, since 9 eV is inside its error. No flux is compared, because no effective
area is applied.

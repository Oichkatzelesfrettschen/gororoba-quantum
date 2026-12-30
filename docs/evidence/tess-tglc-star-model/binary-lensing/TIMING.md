# V541 Cyg eclipse spacing across decades

Run [timing.py](timing.py) with Python 3.12 or later. The serial run
took 1.43 ms at best in three sets of ten on CPython 3.12.16.
[Predictions](TIMING-PREDICTIONS.md) test a retrospective split of
[Baroch et al. (2021)](https://doi.org/10.1051/0004-6361/202040004).
The [PDF](https://arxiv.org/pdf/2103.03140) supplies the inputs.

## Eclipse pairs

Use Table 6 with the authors' exclusions and section 4.3's assumed
0.0030 days for cycle 19, which lacked an error. Table 4 prints
24550817.9760 even in the PDF. Table 5 gives BJD 2450817.9760,
consistent with Sector 14 after 513 periods. Only cycle labels enter.
Table 4 gaps at 513 and 514 are 7.032672 +/- 0.000081 and 7.032794
+/- 0.000084 days. Each already subtracts dN times 15.3378992 days,
with dN = 1 and 0. Errors propagate individual eclipse uncertainties.

Fit six historical gaps by inverse variance with a free intercept.
The slope is 2.74485 +/- 0.11833 s per orbit. Each fixed slope below
uses its own historical intercept.

| Model | Seconds per orbit | Observed minus predicted at 513 and 514 (s) |
|---|---:|---:|
| Historical line | 2.74485 | -32.18, -24.38 |
| Constant | 0 | 1149.22, 1159.76 |
| Classical | 0.30081 | 1019.75, 1029.99 |
| Classical plus GR | 2.69829 | -12.14, -4.29 |

The historical line gives marginal residual errors 56.07 and 56.21 s.
Shared forecast covariance alone is 3101 s². Both pairs point to the
cycle 514 secondary. Individual minima from [CDS Table 3](https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=J/A%2BA/649/A64)
were unavailable for covariance reconstruction. Adding just 513 or 514
gives 2.6832 or 2.6982 s per orbit. Combining both with diagonal weights
gives 2.69018 +/- 0.04856. These formal errors omit correlations,
residual rescaling and historical systematics. The paper quotes a
smaller slope error. This replay cannot establish its error model.

A quadratic clock offset identical within each pair cancels. A delay
changing between eclipses can survive. The 22 days of two-minute TESS
sampling span only 3.87 s of predicted secular drift, less than either
individual gap uncertainty.

## Physical comparison

Use Torres et al. parameters from Tables 1 and 5. Approximate 89.83 deg
as edge-on. For f = 90 deg minus 262.72 deg, differentiate the Keplerian
gap using dM/df at f and f + 180 deg. The local tangent gives 7674 s
per degree. This replaces the paper's inclination and eccentricity
expansion. Equations 1 and 2 with e = 0.4684, masses 2.335 and 2.260
solar and the theoretical total rate for the period correction give
0.00031242 deg per orbit. The classical term comes from Table 9.
Fixed-slope errors condition on those inputs. Orbital fits can share
historical data.

Table 9 reports 0.000352(4) observed minus 0.0000392(17) classical,
or 0.000313(4), versus GR 0.0003124(12) deg per orbit. This checks
published results. V459 Cas shows a trend in section 4.4, but the
authors exclude it and V501 Mon from the gravity comparison because
stellar characterization limits the classical correction.

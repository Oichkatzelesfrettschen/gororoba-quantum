# The cross-survey stack statistic: results

The joint statistic meets P1 to P5 of [PREDICTION.md](PREDICTION.md) on the synthetic world at both seeds and P7 at the second. P6 holds at
both and carries little weight, since no count from 0 to 14 fails it. The AB309 fluxes show no significant inconsistency under Q. The code is
[cross_survey_stack.py](cross_survey_stack.py) and the outcomes are [tables/controls.tsv](tables/controls.tsv).

## Controls

The record is committed and pushed before the first run. That first run reuses the registered CCD 3 null seed
([table](tables/controls-reused-seed.tsv)). It stops with a broadcasting error between the per-survey N arrays
and scalar D values before any statistic exists; the repair changes no input, stream or threshold. The second
read takes a QRNG value of its own under the amendment of the record ([table](tables/controls.tsv)), committed and
pushed before the run, with P1 to P6 unchanged and P7 added.

| prediction | predicted | first read, reused seed | second read, own seed | verdict |
|---|---|---|---|---|
| P1 mean, sd of z_J with the source | 4.950 within 0.15; 1.0 within 0.1 | 4.942; 0.984 | 4.901; 1.033 | holds |
| P2 mean, sd of z_J without it | 0 within 0.15; 1.0 within 0.1 | -0.062; 0.983 | 0.047; 0.997 | holds |
| P2 mean of Q | 1.0 within 0.2 | 1.033 | 0.954 | holds |
| P3 share of Q above 6.635, common source | under 0.04 | 0.005 | 0.005 | holds |
| P4 share of Q above 6.635, source in B alone | 0.920 to 0.984 | 0.948 | 0.948 | holds |
| P5 excess share above 4.5 of z_J over either survey | at least 0.4 | 0.478 (0.653 against 0.175 and 0.133) | 0.513 (0.663 against 0.150 and 0.150) | holds |
| P6 tail estimate at z_J = 4.0 over 160,000 pairings (weak: no lower falsifier) | 1.07e-5 to 9.6e-5, or the floor 6.25e-6 | 1.25e-5; 401 | 1.87e-5; 401 | holds |
| P7a share of null trials at level 1/11, scales (1, 1) | 0.0848 to 0.0970 | not registered | 0.0912 | holds |
| P7b share at the all-pairings value 1/101, scales (1, 1) | 0.020 to 0.045 | not registered | 0.0279 | holds |
| P7c the same, scales (1, 0.1) | 0.05 to 0.09 | not registered | 0.0705 | holds |

P4 rests on the derived share 0.952. The interval 0.55 to 0.90 proposed before the derivation excludes it, so
the derivation replaces that interval in the record.

The world has D_A = 169.7 and D_B = 15.9 per unit flux at unit noise, so survey B runs at noise variance
0.0150 to hold both expected z at 3.5 with c_B = 0.4.

P6 has no lower falsifier: every count of pairings at or above 4.0 from 0 to 14 meets it, so a function that
counts none also passes. It also reads the share over all pairings, which is no level. Its values are 2 and 3 over
160,001, where the normal tail of 3.2e-5 expects about five pairings, and 400 controls a survey resolve a level
near 1/401. P7 is the test of the level: the level matched by index reaches its smallest value 1/11 in 9.1 percent
of null trials, against 9.1 percent nominal, while the all-pairings value reaches 1/101 in 2.8 percent of trials at
equal scales and 7.05 percent at scales (1, 0.1), against 0.99 percent nominal.

Of the three lines of P7 only P7a is a derived interval (1/11 within three binomial standard errors). The intervals of
P7b and P7c were written around shares that a simulation of the review had already given (0.030 and 0.070 on its
own draws), so those two lines replicate that simulation on a registered seed and are no blind predictions. The code
of P7 also existed one commit before the amendment and ran on the fifth stream of the reused seed, where it gives
0.09135, 0.0286 and 0.07105 (held by a test); the history cannot show that no such share was read before the intervals were written.

## Limits

- The scales c_s are fixed and known here. A body's flux changes with distance, phase and rotation, its color
  sets the scale between bands, and scale_scan applies no trials factor over the scanned scales.
- The noise of the synthetic world is white and Gaussian, with a Gaussian PSF and an exact track. Residuals of
  star subtraction, masked pixels and astrometric error break Var(N) = D, so on data the level comes from
  controls.
- Selection: when a peak of the wide survey chooses the orbit family, control translates of the wide survey that
  are not chosen the same way are not exchangeable with the chosen peak. The noise of the sharp survey is
  independent of that choice, so its own statistic on the chosen family, against its own control translates, is
  the valid test. The joint z then serves the flux estimate and Q, not the level, unless every control passes the
  same trigger.
- A sigma that is a calibration or color systematic is not a noise draw. The model takes every input sigma as
  Gaussian noise of known variance and every c_s as known, so z_J, Q and the Bayes factor of two real surveys whose
  errors are dominated by a flux-scale systematic (the ZTF value of the AB309 table) compare fluxes under that
  sigma and are no likelihood of the data.
- The matched level resolves 1 / (K + 1). The tail share over all pairings is an estimate at a fixed value and no
  level.

## AB309 combination

The per-survey values are known before the record, so this is arithmetic and not a blind test
([inputs](tables/ab309-inputs.tsv), [all four](tables/ab309.tsv), [TESS alone](tables/ab309-tess.tsv)).

| set | F_hat (e/s) | z_J | Q | degrees of freedom | upper tail of Q |
|---|---|---|---|---|---|
| TESS sectors 43, 44, 59 and ZTF | 0.290 +- 0.071 | 4.11 | 2.60 | 3 | 0.46 |
| TESS sectors alone | 0.289 +- 0.149 | 1.93 | 2.60 | 2 | 0.27 |

The sector 43 flux of 0.94, about three times the ZTF value, is not a significant inconsistency under this
test: Q is 2.60 at tail probability 0.46 with ZTF and 0.27 without it.

The ZTF sigma is a 0.3 mag flux-scale systematic and not a noise error, so ZTF's z of 3.6, z_J = 4.11 and
ln B = 6.49 state how the fluxes compare under that sigma and are not a detection significance.

## Commands

~~~
python cross_survey_stack.py controls tables [--check]
python cross_survey_stack.py controls tables --reused-seed [--check]
python cross_survey_stack.py combine tables/ab309-inputs.tsv tables/ab309.tsv [--check]
python cross_survey_stack.py combine tables/ab309-tess-inputs.tsv tables/ab309-tess.tsv [--check]
python cross_survey_stack.py need tables [--check]
~~~

[tables/need.tsv](tables/need.tsv) is a table of the two-stage formula, not a measurement.

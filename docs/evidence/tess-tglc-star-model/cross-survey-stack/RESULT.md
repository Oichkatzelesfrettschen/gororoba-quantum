# The cross-survey stack statistic: results

The joint statistic meets every prediction of [PREDICTION.md](PREDICTION.md) on the synthetic world, and the
AB309 fluxes show no significant inconsistency under Q. The code is
[cross_survey_stack.py](cross_survey_stack.py) and the outcomes are [tables/controls.tsv](tables/controls.tsv).

## Controls

The record is committed and pushed before the first run. That first run stops with a broadcasting error
between the per-survey N arrays and scalar D values before any statistic exists; the repair changes no input,
stream or threshold.

| prediction | predicted | outcome | verdict |
|---|---|---|---|
| P1 mean, sd of z_J with the source | 4.950 within 0.15; 1.0 within 0.1 | 4.942; 0.984 | holds |
| P2 mean, sd of z_J without it | 0 within 0.15; 1.0 within 0.1 | -0.062; 0.983 | holds |
| P2 mean of Q | 1.0 within 0.2 | 1.033 | holds |
| P3 share of Q above 6.635, common source | under 0.04 | 0.005 | holds |
| P4 share of Q above 6.635, source in B alone | 0.920 to 0.984 | 0.948 | holds |
| P5 excess share above 4.5 of z_J over either survey | at least 0.4 | 0.478 (0.653 against 0.175 and 0.133) | holds |
| P6 level of z_J = 4.0 over 160,000 pairings | 1.07e-5 to 9.6e-5, or the floor 6.25e-6 | 1.25e-5; bound 401 | holds |

P4 rests on the derived share 0.952. The interval 0.55 to 0.90 proposed before the derivation excludes it, so
the derivation replaces that interval in the record.

The world has D_A = 169.7 and D_B = 15.9 per unit flux at unit noise, so survey B runs at noise variance
0.0150 to hold both expected z at 3.5 with c_B = 0.4.

The P6 level is 1.25e-5, which is 2/160,001: one pairing reaches 4.0, where the normal tail of 3.2e-5
expects about five. The 400 controls per survey resolve a level near 1/401, so the value meets the registered
factor of 3 and measures the tail coarsely.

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
python cross_survey_stack.py combine tables/ab309-inputs.tsv tables/ab309.tsv [--check]
python cross_survey_stack.py combine tables/ab309-tess-inputs.tsv tables/ab309-tess.tsv [--check]
python cross_survey_stack.py need tables [--check]
~~~

[tables/need.tsv](tables/need.tsv) is a table of the two-stage formula, not a measurement.

# Predictions: the EPTA release read by PINT

Recorded on 2027-01-02 UTC, before any fit with the noise of the release was made.

## Question

Does [epta.py](../../../gororoba_quantum/spectra/epta.py) return the published timing of the 25 pulsars of EPTA DR2 (`DR2full`, Zenodo 8300645)? No scan for a period comes before this holds.

## Seen before

The scatter of the residuals under the published parameters without any noise model: in 24 pulsars it lies between 0.99 and 1.82 times the `TRES` of the parameter file, and no arrival lies more than 12 errors and 30 microseconds away. With the phase flag applied in the opposite sense 20 of 24 fail that by hundreds of microseconds. J1024-0719 did not load for a comment with a leading space.

## Predictions

| Id | Prediction | Counts against it |
|---|---|---|
| E1 | All 25 load, and the number of arrivals is within 1 percent of `NTOA` in each | a pulsar outside |
| E2 | After the noise of the release and the timing parameters are fitted together, the weighted scatter of what stays is within 10 percent of `TRES` in at least 22 of 25, and in J1022+1001 | fewer, or J1022+1001 outside |
| E3 | The chi-square of that fit over its degrees of freedom is 0.8 to 1.2 in at least 22 of 25 | fewer |
| E4 | The fitted parameters move from the published ones by at most one published error in the median over all parameters | more |

The degrees of freedom are the arrivals less the timing parameters; the noise columns count through their prior. `TRES` is a weighted scatter whose noise treatment the release does not state, so E2 tests that reading too.

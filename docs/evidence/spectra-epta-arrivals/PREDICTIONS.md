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

## Second part: the other version of the release

Recorded on 2027-01-02 UTC, after `DR2full` was scored and before any pulsar of `DR2new` was loaded. On `DR2full` E1 and E3 held and E2 and E4 failed. In seven pulsars looked at afterwards the published scatter and parameters are mostly those of a fit of the timing parameters alone, with the errors of the files and no noise model: the scatter agrees within 3 percent in five and misses by 10 and 28 percent in two. That reading is now tested on `DR2new`, which holds the modern receivers alone and has parameter and noise files of its own. J1738+0333 also showed arrivals split over two turns, which the reader now rejoins.

| Id | Prediction for `DR2new` | Counts against it |
|---|---|---|
| F1 | All pulsars load, with the arrivals within 1 percent of `NTOA` in each | a pulsar outside |
| F2 | After a fit of the timing parameters alone the scatter is within 10 percent of `TRES` in at least 8 of 10 pulsars, and in J1022+1001 | fewer, or J1022+1001 outside |
| F3 | With the noise of the release the chi-square over the degrees of freedom is 0.8 to 1.2 in at least 9 of 10 | fewer |
| F4 | In the fit of F2 the parameters move by at most one published error in the median | more |

The commit that was to fix this second part before the run was refused by a lint rule on the test file, and the run started in the same script. So the text was written before the run and committed after it, and no commit proves that order.

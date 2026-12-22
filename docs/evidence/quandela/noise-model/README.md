# A one-number model of the Belenos mesh error

[`noise_model.py`](noise_model.py) puts one independent random error on every coupler, or on every heater, of a served mesh and compares it with
three measurements of the retained runs; `--check` recomputes [`result.json`](result.json). Exploratory: the runs were read before the model
was written.

| Quantity | Measured | Coupler error 0.044 rad, fitted on row 1 | Coupler error 0.060 rad, fitted on row 2 |
|---|---:|---:|---:|
| 1. Spread over seeds within a circuit, BDSC diagnostic (8 degrees of freedom) | 0.0210 +- 25 % | fit | 0.028 |
| 2. Spread over seeds of the half blocks, mode-swap runs | 0.0515 +- 9 % | 0.0383 | fit |
| 3. Mean distance of the extreme blocks from their ideal, mode-swap runs | 0.0201 | 0.0105 | 0.0188 |

- The half blocks respond to the error in first order and the extreme blocks in second order. One size, 0.060 rad, gives both within 7 %, which is
  the test of the model inside one family of runs.
- The diagnostic runs give a smaller error. Its prediction for row 2 is 26 % low against a combined error of 27 %, and for row 3 it is half
  the measured value. The two families agree on the size to about one standard error and no better.
- A heater error fits the same way (0.030 and 0.046 rad), so the runs do not tell the two kinds apart. The measured rows also hold dark counts and
  leaked photons, which the model leaves out.
- For the size of a new design take 0.060 rad on every coupler, the larger value.
- The error belongs to a mesh and recurs over 51 hours ([seed recurrence](../seed_recurrence.json)), so settings that repeat a seed share it.

## Wrong routing is another fault

At 0.060 rad mesh 29dc6ef8 loses 0.029 of the light from its two bright modes in the mean, and the share of one bright mode spreads by 0.060. The wrong
routing states of the [opening-state record](../opening-states/README.md) lie at distances of 0.62 to 0.90. The review of this record drew 50,000 random errors of
that size and found none above 0.272, and a worst case of 0.38 when every coupler errs by at most 0.060 rad (reader's computation, not
retained). Mesh error of the measured size does not produce those states.

## Simulators

The model runs locally. sim:belenos uses no QPU time (300 s a job, about 13 to 14 s a setting), yet it compiles other meshes than the chip and
returns the ideal one ([strategy](../../../notes/quandela/strategy.md)), so it checks a request and cannot supply this error. Perceval's source and
detector noise is in `scripts/qd_live_noise_sim.py`.

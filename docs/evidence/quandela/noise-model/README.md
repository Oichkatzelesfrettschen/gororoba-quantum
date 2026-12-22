# A one-number model of the Belenos mesh error

[`noise_model.py`](noise_model.py) fits one random error on every coupler of a served mesh to one family of retained runs and tests it on
another; `--check` recomputes [`result.json`](result.json). Exploratory: both families were read before the model was written.

| Quantity | Measured | Coupler error, 0.054 rad | Heater error, 0.037 rad |
|---|---:|---:|---:|
| Spread of a half share within a state, BDSC diagnostic (the fit) | 0.0257 +- 20 % | 0.0257 | 0.0257 |
| Spread of the half blocks over seeds, mode-swap runs (test) | 0.0515 +- 9 % | 0.0469 | 0.0416 |
| Mean distance of the extreme blocks from their ideal, mode-swap runs (test) | 0.0192 | 0.0156 | 0.0116 |

- The coupler model meets both tests within the 20 % error of its fit. The heater model stays 19 % and 40 % low. The two
  families do not separate a coupler error from a mixture of both, so the coupler error stands for the whole mesh error.
- The measured extreme distance also holds dark counts and the leak of other photons, which the model leaves out, so 0.0156 is a floor.
- For the size of a new design take 0.054 to 0.060 rad, the values that match the fit and the test.
- The error is a fixed property of a mesh: it recurs over 51 hours ([seed recurrence](../seed_recurrence.json)). Settings that repeat one seed
  share it, and replicate seeds sample it.

## What it decides for the opening-budget case

At 0.060 rad the first-order total variation distance of mesh 29dc6ef8 from its ideal is 0.048, and 0.120 when every mode moves by two
standard deviations at once. Healthy settings read 0.078 to 0.158, which includes detector efficiencies. Failing openings read 0.62 to
0.87. Random mesh error of the measured size therefore does not produce a failing opening, and the limits 0.20 and 0.50 of the
[case](../../../design/belenos-opening-budget-case.md) lie clear of it.

## Simulators

The model runs locally. sim:belenos uses no QPU time (300 s a job, about 13 to 14 s a setting), yet it compiles other meshes than the chip and
returns the ideal one ([strategy](../../../notes/quandela/strategy.md)), so it can check a request and cannot supply this error.
Perceval's source and detector noise is in `scripts/qd_live_noise_sim.py`.

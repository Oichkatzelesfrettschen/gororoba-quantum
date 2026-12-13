# Sector 39 control review

The T3 brief asks whether the foreground solver, path geometry, background
selection, amplitude statistic, control sampling and reversal justify a
recovery. A failed inversion, unequal solver output or failed negative
control counts against the pilot. The shared-source test isolates the fit.

| Reader | Finding | Resolution |
|---|---|---|
| In-session review | The historical prediction bytes remain unavailable. | 2765c5013 freezes a separate prediction. c3643029c specifies the estimator before scoring. |
| Neon high, partial before timeout | Forward masking creates unequal controls. Apparent coordinates differ from the catalog convention. | 8b8ae5d1e gives every trajectory its own mask. The matched score misses the threshold. Both coordinate results remain visible. |
| Sonnet high, fallback on b9f80133e | Control patches overlap and reversal shares the target field. Mean and median differ. | Four of 84 historical mean controls reach the forward amplitude, 15 reach its absolute size. Matched counts are 3 and 12. These counts do not give calibrated probabilities. Retain both summaries. |
| Sonnet high | Solver precision and RSS need a platform boundary. | NumPy 2.5.5, SciPy 1.18.1 and Astropy 8.0.3 supply the local comparison. The int16 gelsy probe returns float64. Tree RSS counts shared pages. |
| Muse on 8b8ae5d1e | The matched control invalidates a robust recovery claim. The evidence copy lacks the raw comparison arrays. | The run reproduces all 1020 matched rows. The stock routines and candidate share inputs and subtraction. Keep the blind stage closed. |

The 305 warning-fatal star-model tests pass after the matched change. The
sample count ranges from 105 to 143 for the historical apparent forward
group and from 101 to 118 after matching the tube. Exact common cadence
support, a localized peak and independent orbit provenance remain untested.
The next independent field needs a frozen astrometric convention.

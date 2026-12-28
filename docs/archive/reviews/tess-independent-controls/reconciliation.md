# Survey control review

The T3 brief asks for independent checks of clipping, holdout membership,
shared image support, velocity uncertainty, angular units, calibration
digests, replay and the attainable one-percent rank against c9b489a2d.

The acting review at 20fb1fe2b separates site and exposure counts, valid
and unavailable fits, the one green exposure, and late aperture injections.
Gemini 4 Neon high returns partial findings before timeout on that head.
The detached checkout remains clean. Concurrent changes affect other
branch tracking entries. OpenCode Go Beam high and Iceman contributor
time out on 6a802533f. Those attempts supply no verdict.

## Findings and dispositions

- The original coverage conditions on convergence. The counts now include
  every bright detection, scheduled case, boundary and evaluation limit.
  The four rank-one failures motivate an explicit projected-flux check.
- The band zenith model loses its registered local stellar comparison.
  The report now gives that comparison and the unsupported exposure folds.
- The first stellar digest matches the original grid after removing the
  exploratory member. The replay now checks that identity directly.
- Per-frame scaling enters before clipping. The equation and the partial
  saturation misses now distinguish both effects.
- The partial grid permits touching annuli. The buffered experiment
  verifies separation and fits amplitude for both models. It keeps
  the shared-image and post-mask limitations.
- A rank floor and a calibrated false-alarm probability require different
  evidence. The report gives the zero-event upper limit and sample size.
- The sky offsets define a linear grid in right ascension and declination,
  with the cosine evaluated at the center. They specify control coordinates.
  The central prediction has zero offset. The measured detector separation
  uses the projected centers. Exact great-circle spacing remains untested.

NVIDIA Nemotron 3.5 Super VL 120B independently checks the public numerical
brief, including the third validation. Its adverse verdict addresses
inference from 15 sites. The acting reconciliation accepts the limit.
The 95% lower bound is 81.9% even under ideal independent sampling.
The earlier 45/53 result fails, and 67 complete controls cannot establish
a one-percent rank. The latest result meets the observed fractions only.
The reader verifies the arithmetic and post-mask scope of the archival test.

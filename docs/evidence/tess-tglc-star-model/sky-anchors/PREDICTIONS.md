# Calibration decisions on December 28, 2026

The working record uses UTC. The initial questions precede opening
the new comparisons. Later probes on opened data are sensitivity tests.

| Time | Inputs and prediction | Failure or amendment |
|---|---|---|
| 20:48 | Use matched Gaia positions, guarded spatial cells and training-only registration. Require median error below 0.1 pixel, improvement on a centroid and a response to a one-pixel shift. | A 99th percentile peak cut leaves 34 and 32 training matches against 40 required. |
| 20:48 | Recover every prior control from the full nominal MPC snapshot. Require accurate ephemerides before a veto. | A lost control defeats coverage. Uncertain trajectories cannot clear candidates. |
| 20:48 | For three MaNGA disks reverse the line-of-sight pole and depth. Expect identical projected velocity. | A measurable velocity difference refutes the symmetry. Require independent depth for pole selection. |
| 20:48 | Keep the eight-season CCD 4 orbit fixed. Require fresh usable images and a held-out detection. | Reject duplicate times and unsupported positions. |
| 20:48 | Reduce F51 and I41 training spans with later positions fixed. Expect first-season failure or error above one arcsecond and full medians below one. | Require rank six and agreement within 0.01 arcsecond between 35 and 50 au starts. |
| 20:50 | Unconstrained trials enter unbound states. Repeat the opened cuts with a velocity below escape speed. | Retain the failed attempt. Require full medians within 0.01 arcsecond of the earlier measurements. |
| 20:54 | All ten controls miss the two-pixel tolerance. Request TESS ephemerides for all six additional distant objects. | Require complete support and a formal three-sigma major axis below five arcseconds. The implemented quadrature bound is conservative for a positive semidefinite covariance in angular coordinates. |
| 20:55 | Lower the stellar peak screen to the median with positive local excess. Compare 9- and 5-pixel centroids on bins 124, 95, 42 and 155. | Exploratory medians span 0.396–0.448 and 0.132–0.140 pixel. Both miss the threshold. |
| 20:55:47 | Fit a fixed-width core and plane plus sinusoidal phase correction on bins 11 and 177. | Keep 0.1 pixel, report the 95th percentile and disclose repeated stars. The centroid comparisons across bins remain exploratory. |
| 20:56 | Compare the central CCD 4 score to displaced tracks. Require positive signal with inclusive upper rank fraction at most 0.01. | Shared visits restrict interpretation to a spatial comparison. |
| 20:58 | Reflection about array centers misses sky closure by 0.707 arcsecond. Drop row and column zero on the even grids. | Reject a reflected pair sum of 0.05 arcsecond or larger. |
| 20:59 | Compare offline Aer and NumPy at fixed inputs. Anticipate a gain from batching and the lowest time for direct multiplication. | Require error at most 1e-12 and reversed-bit error above 0.1. Native instructions supersede a proposed compilation comparison. |
| 21:04 | After opening the score require leave-one-night scores above 2.5 and positivity on complete exposures. | Check reversed support and report the local maximum separately. |
| After opening the arcs | Compare normalized constant and linear directions with both long-arc fits on the same held-out data. | An equal or smaller median for either baseline would weaken the dynamical interpretation. |
| 21:17 | On opened data, reverse signs of whole nights with fixed weights. Predict a top 5% central rank and compare with the maximum over complete translations. | A higher fraction at the center defeats the prediction. Both ranks reuse the images. |
| 21:18 | Check all 273 columns with a batched statevector transform after measuring the ranks. | Require all 139,776 values within 1e-12 and identical inclusive counts of 3 and 13. |
| 21:21 | Refit 5- and 9-pixel positive-light centroids on opened bins 11 and 177. | Require larger medians and a majority of paired wins for the core. Record training attrition and check every earlier core value. |
| 21:34 | Freeze calibration on the opened bins. Keep unmatched held-out references as infinite error. Exchange Horizons columns in a negative control. | Require a median below 0.1, above 0.4 after shifting by 0.6, and rejection of swapped columns without changing original bounds. |

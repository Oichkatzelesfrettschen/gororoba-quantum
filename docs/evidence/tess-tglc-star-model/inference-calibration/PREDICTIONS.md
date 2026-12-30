# Direction, noise and selection

Base b08975614. Inputs stay separate. The signed-field replay uses 8e4c2b153
and its original draw indices 0 through 99. The comparisons use c7425176c
(older derivatives), c8ff86626 (guarded velocity), adf456361 (selection)
and f4bbaeed2 (propagation). The [survey controls](../survey-response/INDEPENDENT_CONTROLS.md)
supply baselines. These are opened samples. A replay tests mechanism only.

1. Disk direction. Project correlated noise through the weighted Jacobian
   including nuisance columns. Compare diagonal errors, the scalar area
   and a residual autocorrelation sandwich. Predict 58 through 80 one-sigma
   hits per 100 for each contiguous, bar and dust mask and Student t with
   three degrees of freedom. Test linearized shifts separately from refits.
   Reject the faint-pixel account if cutting below 0.001 of peak convolved
   light fails to double the repaired angle error on either disk 1 or 93.
   Predict smaller median axial distance to NSA photometry for the measured
   frame than its reflection on 40 pairs. A spectral sign requires another
   observation. Count boundary fits separately.
2. Moving sources. Compare equal independent weights to normalized innovations
   with correlation 0.95 per cadence and spatial covariance. Reject transfer
   if median velocity error fails to improve or nominal 95% velocity coverage
   falls below 90% on at least 29 disjoint second-sector sites per flux.
   Reject zero flux, active bounds and rank loss before reporting ellipses.
3. Selection. Cross 16 sites, two fluxes, two phases and six distance-rate
   pairs before subtraction. Compare empirical and matched profiles, count
   detection and path hits separately and check known movers. Reject a
   flux-only model for systematic distance or rate residuals. Reject bright
   switched recovery below 95%. Rank whole searches against 199 exchangeable
   null maxima. A 95% upper limit of 1% requires 299 independent zero-flag
   trials. Shared exposures and repeated plants do not supply these trials.
4. Geometry. Require equivalent origins to agree within 0.001 pixel. Compare
   independent Lambert and Gauss solutions on PO175 and XV50 to arc errors.
   Compare median and sum stamp separation from reversed maxima and test
   masked scattered light on the ramp segment. A tie rejects improvement.
5. Astrometry. Compare shared-reference GLS and heavy-tailed residuals on
   withheld CCD 4 visits. Reject zero shift for a predictive gain from
   field-star color at fresh green visits with distinct observing geometry.
   A shared reference or a reused visit cannot establish independence.

Run the adjacent drivers with the repository interpreter and pinned input
files. Use two workers, one BLAS and OpenMP thread each, optional static
TLS 4096, 2 GiB cgroup and 600 seconds per pilot. Record time and peak RSS
with the output. A timeout or memory kill leaves the sample incomplete.
No prior timing exists for the combined operators. Check dense identities,
rank failures and finite tails with sh ci/pr_checks.sh tests on the
calibration tests. Keep numerical experiments separate from survey claims.

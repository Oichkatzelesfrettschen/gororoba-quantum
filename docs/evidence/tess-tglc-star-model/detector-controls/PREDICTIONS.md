# Which measurements can anchor a direction?

Base e3a9be444. Preserve the [previous tests](../inference-calibration/RESULT.md).
Use two workers and one BLAS and OpenMP thread, 2 GiB per scope,
600 seconds per run. Record missing data and all eligible sites.
The smallest test that can refute each claim follows.

1. Detector. Compare maxima over all supported pixels on Sector 19
   camera 1 CCD 4 in forward and reversed time with identical masks.
   Expect a larger forward peak on real sky. Neither sign is a certified
   empty sky. Require a fixed threshold and at least 299 independent,
   representative whole searches with zero flags before reporting a
   one-sided 95% upper limit of 1%. Reject duplicate trials.
2. Stellar response. Compare phase-matched, isolated, background-subtracted
   stellar stamps with the sampled 0.8 pixel Gaussian. Reserve disjoint
   stars by detector location before template construction. Predict lower
   median squared shape error on held-out stars. Reject for a tie or worse.
3. Movers. Test simultaneous sky positions in the detector frame against
   a two-pixel radius. Require an exact catalog replay to veto a known
   track and a displaced control to survive. Missing epochs withhold
   clearance. A partial catalog permits a positive match only.
4. Orbit. Compare predictions from MPC elements at epoch K2669 with
   JPL Horizons astrometric directions as seen by TESS for 2007 XV50
   and 2018 PO175. Predict errors below one TESS pixel at every matched
   epoch with light time. Separate external ephemerides from observations.
5. Signed velocity. Read the three 19-fiber samples with interior gas
   fits (10213-1902, 10215-1902, 10217-1902). Split spectra on the fitted
   axis using celestial WCS. Predict redder H-alpha on the fitted receding
   side. Demand agreement with a direct Doppler measurement and reversal
   on swapping sides. Record weak lines separately. The near side of the
   disk remains unknown.
6. Color. Use new native ZTF green and red pairs on September 25, 27,
   29 and October 4, 8, 11, 13 of 2022. Exclude October 6. Compare
   field-star green minus red offsets near the CCD 4 orbit against zero
   on held-out nights. Predict smaller east RMS with a color and zenith
   model. Require a full-rank training fit. Record detector orientation.
   Existing differences use these visits. A common camera or a reused
   epoch cannot establish independent target astrometry.

Run the neighboring measurements and sh ci/pr_checks.sh tests on the
detector tests. Expect the checks to reject bad support, time mismatches,
degenerate designs and repeated controls. None of these probes modifies
the survey pipeline or licenses an observation submission.

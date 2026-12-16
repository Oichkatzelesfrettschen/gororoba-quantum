# Predictions: TESS shift-and-stack recovery of 2026 ED138 (known-answer control for the TESS TNO-2 search)

Status: exploratory pilot, scratch only. Written 2026-12-10T17:08:54Z before any TESS data is fetched.

## Inputs
- Orbit: JPL SBDB 2026 ED138, orbit_id 2, solution date 2026-10-29, epoch JD 2461200.5 (a 42.9 au, e 0.142, i 24.5 deg).
- Ephemeris: JPL Horizons, observer TESS (spacecraft code -95), at each FFI mid-exposure time.
- Images: TESScut cutouts, 140 x 140 pixels around the path, sectors 12, 39, 66, 93, 104 (Camera 1 per Han et al. 2026a).
- Star model: TGLC (version pinned at install) Gaia DR3 model with a fitted ePSF and planar background.
- Static residuals: per-pixel median over frames 1.5-3 d earlier and later, masking 3 px around the path.
- Photometry: forced ePSF flux at the predicted position; inverse-variance weights from 84 control tracks offset
  8-48 px sideways; sector S/N = weighted flux / scatter of the same combination over the control tracks.

## Baseline (published, Han et al. 2026a, arXiv:2610.40106, Fig. 1, read in the PDF)
S12 9.9 sigma, S39 5.1, S66 14.6, S93 20.0, S104 20.7; combined 34.0.

## Predictions
- P1 (full pipeline with TGLC): every sector's S/N lies in [0.6, 1.4] x published; combined >= 20 sigma.
- P2 (running median only, no star model): per-sector scatter 1.5-2.7 x higher than P1 (Han et al. 2026a, Sec. 2),
  so the S/N ratio P1/P2 lies in [1.3, 3.0] in each sector.
- P3 (null controls): the S/N over the 84 offset control tracks has standard deviation in [0.8, 1.25]; the path
  traversed in reversed time gives |S/N| < 3 in every sector.
- P4 (injection): 20 copies injected at ED138's measured flux per sector are recovered at a median 80-110% of flux.

## Counts against
- Any sector of P1 below 0.6 x published: a pipeline deficit; localize it (star model, median, weights) before the
  TNO-2 stage. It is not a claim about the published result.
- P3 failure: the noise model is wrong, and no S/N from this pipeline is usable.
- P4 outside 80-110%: the flux scale is biased; P1 is then read through the injection ratio.

## Budget
- Downloads capped at 60 GB on the workstation (stop and report at the cap); time one sector before the rest.
- The TESS TNO-2 stage gets its own prediction, written after this control's result.

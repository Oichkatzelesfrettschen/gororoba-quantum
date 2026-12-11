# TGLC ePSF star model, vendored

The TESS moving-object pilot subtracts a star model from full-frame cutouts before shift-and-stack. It called tglc 0.8.1,
whose metadata pins Python below 3.13, NumPy below 2 and astropy below 6.2. The routines the pilot calls now live in
`gororoba_quantum/tess/`, and `scripts/tess_tglc_equivalence.py` checks them against stock tglc 0.8.1.

## Provenance

- Source: tglc 0.8.1 sdist, sha256 `9879602a0fe017b4f3b562d63d31c9b99a2466c963ab7ddfe83295f5ad2b9c41`, MIT license, Copyright (c) 2022 Te Han. The license text is `gororoba_quantum/tess/LICENSE-tglc`.
- Left out: fit_lc, fit_lc_float_field, bg_mod, _detrend_flux, _aperture_portion, every network client, plotting, pickling and the wotan import. wotan serves only the light-curve detrend.

| Vendored function | tglc 0.8.1 source | Lines | File here |
|---|---|---|---|
| build_pixel_mask | tglc/pixel_quality.py | 7-36 | tess/pixel_quality.py |
| MODEL_CATALOG_HALO | tglc/astrometry.py | 18 | tess/astrometry.py |
| _numeric_column | tglc/astrometry.py | 21-24 | tess/astrometry.py |
| propagate_catalog_positions | tglc/astrometry.py | 27-74 | tess/astrometry.py |
| in_model_catalog | tglc/astrometry.py | 77-84 | tess/astrometry.py |
| persistent_bad_pixels | tglc/astrometry.py | 87-96 | tess/astrometry.py |
| _source_pixel_mask | tglc/effective_psf.py | 8-25 | tess/effective_psf.py |
| _fit_linear_model | tglc/effective_psf.py | 28-39 | tess/effective_psf.py |
| _psf_axis_samples | tglc/effective_psf.py | 42-54 | tess/effective_psf.py |
| _target_psf_model | tglc/effective_psf.py | 62-73 | tess/effective_psf.py |
| bilinear | tglc/effective_psf.py | 89-100 | tess/effective_psf.py |
| get_psf | tglc/effective_psf.py | 103-194 | tess/effective_psf.py |
| fit_psf | tglc/effective_psf.py | 197-240 | tess/effective_psf.py |
| Source_cut.select_sector (mask and Gaia table to model catalog) | tglc/ffi_cut.py | 340-345, 349-402 | tess/star_source.py |

`tess/star_subtract.py` is original code: the frame loop (through `parallel.ordered_map`), the model subtraction and the median ePSF grid of the pilot's `starlib.py`.

### Edits to vendored code

1. `get_psf`: the `_is_full_frame_source` branch (6 background terms for `tglc.ffi.Source`) is removed and the 3-term branch of `tglc.ffi_cut.Source_cut` stays, since the vendored source is a Source_cut analogue. The unused parameter `c` (a mutable numpy default) is removed with its docstring lines.
2. `fit_psf`: `0.8 * np.median(flux[usable])` becomes `_low_flux_threshold(flux, usable)`, which returns `flux.dtype.type(np.float64(0.8) * np.median(flux[usable]))`. On a float32 cube, NumPy 1 formed the product in float64 and demoted it to float32 at the comparison; NumPy 2 (NEP 50) rounds 0.8 to float32 first. The helper keeps the tglc 0.8.1 value.
3. `select_sector` becomes `model_catalog` and `source_from_arrays`: the arrays come from the caller, the transient injection is left out, `in_frame` is a NumPy boolean array in place of a list, and `StarModelSource` replaces the `Source_cut` instance. The per-row loop (its unused designation variable becomes an index), the WCS call per row and the Gaia-to-TESS magnitude polynomial keep their order.
4. Imports: `from tglc.pixel_quality` and `from tglc.astrometry` become relative imports; `wotan` and `tglc` are not imported.
5. astropy is absent from `requirements.txt`. `tess/astrometry.py`, `tess/star_source.py` and the test import astropy at the top, nothing else imports them, and the test skips through `pytest.importorskip("astropy")` where astropy is missing.

6. Formatting: `ruff format` rewrites quotes, wrapping and spacing of every vendored file; the arithmetic and operation order stay as in tglc.

## Equivalence test

`scripts/tess_tglc_equivalence.py` builds one synthetic cutout from `--seed` (a 40 x 40 pixel, 60 frame float32 cube; 150 Gaia-like rows with one NaN G, one G of 26, one NaN BP, two NaN proper motions and one NaN epoch; a TAN-SIP WCS; a persistent bad pixel, one transient NaN pixel, saturated pixels; frame 17 all NaN and frame 41 all zero). `reference` runs stock tglc `Source_cut` (network clients replaced by stubs that return the synthetic tables and HDU list), `get_psf` and `fit_psf`. `candidate` runs the vendored module. `compare` checks the arrays below.

The seed is value 1 of `docs/evidence/anu_qrng/draw-2026-12-10T023335Z.json` (6764): `--seed qrng:docs/evidence/anu_qrng/draw-2026-12-10T023335Z.json#1`. The ledger row of `docs/evidence/qrng_seeds/allocations.json` that consumes it is not added (see open decisions).

### Thresholds and prediction (recorded before any comparison)

| Array | Threshold |
|---|---|
| fail mask (frames with a non-finite ePSF row) and persistent_bad_pixels | exactly equal |
| Gaia model positions | max abs dx, dy at most 1e-6 pixel |
| tess_flux_ratio | relative difference at most 1e-12 |
| design matrix A, fitted e_psf (fitted frames) | relative L2 difference at most 1e-5 each |
| star-subtracted cube, unmasked and unsaturated pixels (finite, below 80000 e-/s, not persistently bad, fitted frames) | per pixel abs difference / max(abs cube, 1), maximum at most 1e-5 |

Prediction: every row passes. The vendored arithmetic copies tglc 0.8.1 operation for operation, so differences stay at floating-point and LAPACK-build scale (about 1e-12 or below for A, 1e-9 or below for e_psf). The prediction fails if the inputs digest differs between environments (the generator stream changed with NumPy), if the fail masks differ, or if any threshold is exceeded; each is then a finding with the first diverging operation. No threshold changes after the first comparison.

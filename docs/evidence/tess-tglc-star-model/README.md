# TGLC ePSF star model, vendored

The TESS moving-object pilot subtracts a star model from full-frame cutouts before shift-and-stack. It called tglc 0.8.1,
whose metadata pins Python below 3.13, NumPy below 2 and astropy below 6.2. The routines the pilot calls now live in
`gororoba_quantum/tess/`, and `scripts/tess_tglc_equivalence.py` checks them against stock tglc 0.8.1.

The [survey response](survey-response/RESULT.md) measures selection, archive coverage, nightly scores and far-track controls.
The [sky transfer controls](sky-transfer/RESULT.md) test signed searches, frame registration and catalog screening.
The [median covariance trial](survey-response/median-covariance/README.md) holds the reduction fixed and tests frozen cutoffs on sector 111.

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
2. `fit_psf`: `0.8 * np.median(flux[usable])` becomes `_low_flux_threshold(flux, usable)`, which forms `np.float64(0.8) * np.median(flux[usable])` and, for floating flux, casts the product to the flux dtype (Edit 7). On a float32 cube, NumPy 1 formed the product in float64 and demoted it to float32 at the comparison; NumPy 2 (NEP 50) rounds 0.8 to float32 first. The helper keeps the tglc 0.8.1 value.
3. `select_sector` becomes `model_catalog` and `source_from_arrays`: the arrays come from the caller, the transient injection is left out, `in_frame` is a NumPy boolean array in place of a list, and `StarModelSource` replaces the `Source_cut` instance. An explicit `size` must be a real, non-Boolean number equal to the side of the cube; a fractional, complex or Boolean value is refused in place of truncated or accepted by equality. The per-row loop (its unused designation variable becomes an index), the WCS call per row and the Gaia-to-TESS magnitude polynomial keep their order.
4. Imports: `from tglc.pixel_quality` and `from tglc.astrometry` become relative imports; `wotan` and `tglc` are not imported.
5. `requirements.txt` pins astropy (8.0.3). `tess/astrometry.py`, `tess/star_source.py` and the test import astropy at the top, and nothing else imports them.
6. `build_pixel_mask`: a scalar limit compares with the flux in `saturation_compare_dtype(flux.dtype, limit)`, the dtype NumPy 1 value-based promotion chose. A scalar whose kind category (boolean, integer, inexact; float and complex share the third, as in NumPy 1) exceeds the flux's keeps its own dtype; any other scalar counts as `np.min_scalar_type(limit)`, and an unsigned minimal type whose value also fits the signed type of its width promotes as that signed type (the small-unsigned rule of NumPy 1). `np.min_scalar_type` picks a float type by magnitude alone, never by precision: for a Python float or a float64 scalar it returns float16 below 65000 (so `100.000000001` counts as float16), float32 from 65000 up to below 3.4e38 and float64 from there to the top of the float64 range (NumPy 1.26.4 `core/tests/test_dtype.py` brackets that transition at 1.7e308); a typed float16 or float32 scalar never widens beyond its own dtype (`np.float16(65504)` stays float16), and a longdouble scalar beyond that transition returns longdouble (measured in NumPy 1.26.4 and 2.5.4). An integer widens at 256, 65536 and 2**32. NEP 50 gives each typed scalar its own dtype, which moves the mask at a pixel within half a float32 step of a typed float64 limit; the mask at the pixel 2**24 against `np.int32(2**24 + 1)` is False in both NumPy versions, and only the cast of 73dd98e7f moved it. An integer flux against an integer limit skips the cast: both NumPy versions compare such a pair exactly (measured on 1650 flux and limit pairs below), including int64 flux against a uint64 limit above 2**63 - 1, whose promoted dtype is float64. A Python integer beyond the `uint64` range fails the finiteness check before the comparison, as in stock tglc. The next subsection holds the cases measured.
7. `fit_psf`: a floating flux array raises its weights with `flux.dtype.type(power)`, which keeps the NumPy 1 float32 weights for a typed `np.float64` power. `_low_flux_threshold` returns the float64 product for integer flux, as the stock expression does, and the product in the flux dtype for floating flux (float32 for the pilot's cubes, float64 for a float64 cube).
8. `model_catalog`: a non-finite G magnitude (the stock test is `np.isnan`) leaves the row out, so `-inf` no longer reaches the flux normalization, and the step raises `ValueError` when the maximum TESS flux of the modeled rows is not finite and positive, in place of dividing by it. A row whose exponent `-tess_mag / 2.5` is at or above log10 of the float64 maximum (which rounds up, so the power at equality is infinite) takes an infinite flux before the power runs, so that error arrives without an overflow warning.
9. Formatting: `ruff format` rewrites quotes, wrapping and spacing of every vendored file; the arithmetic and operation order stay as in tglc.
10. `_fit_linear_model` passes `cond = max(m, n) * eps` of the precision SciPy solves in, for the m finite rows and n columns, to `scipy.linalg.lstsq` in place of the default `cond = eps`; the driver (`gelsy`) and the full-rank solve are unchanged. The section "Rank cutoff of the linear fit" below holds the measurements that fix the value.

### Saturation limit promotion

Prediction recorded before the first table was printed: the mask of stock `build_pixel_mask` under NumPy 1.26.4 (CPython 3.11.18, tglc 0.8.1) equals the mask of the vendored function under NumPy 2.5.4 (CPython 3.14.10) in every case; one differing case refutes the rule. Both ran on the compute workstation under `-W error`, at zero dilation, on a 3 x 4 image of ones whose leading pixels hold the listed values (row-major mask, 1 for masked). The 25 cases of the first table, the integer and float32 rows that test a float limit against integer flux (int16, uint16 and int32 flux against `100.000000001` and `99.999999999`, float32 flux against `100.000000001`), the uint64 and int64 rows (limits `2**53 + 1` and `2**63 + 1`, typed and untyped) and int8 and uint8 flux against typed and untyped integer limits beyond their range make 47 cases; row 23 uses a 2**-40 step, since the 2**-60 step of the first table vanishes in longdouble at 80000. Measured at commit f0b2f9bc1 (exploratory: the cases were run before this table was written): all 47 cases are equal.

| Flux dtype | Leading pixels (the rest are 1) | Limit | Stock mask, NumPy 1.26.4 | Vendored mask, NumPy 2.5.4 |
|---|---|---|---|---|
| float32 | `[2**24, 2**24 + 2]` | `np.int32(2**24 + 1)` | `010000000000` | `010000000000` |
| float32 | `[2**24, 2**24 + 2]` | `np.int64(2**24 + 1)` | `010000000000` | `010000000000` |
| float32 | `[2**24, 2**24 + 2]` | `2**24 + 1` | `010000000000` | `010000000000` |
| float32 | `[65534, 65535, 65536]` | `np.uint16(65535)` | `011000000000` | `011000000000` |
| float32 | `[0.5, 1, 2]` | `np.int64(1)` | `011111111111` | `011111111111` |
| float32 | `[0.5, 1, 2]` | `np.int16(1)` | `011111111111` | `011111111111` |
| float32 | `[79999, 80000, 80001]` | `80000` | `011000000000` | `011000000000` |
| float32 | `[79999.9, 80000.0, 80000.0078125]` | `80000 + 1 / 512` | `011000000000` | `011000000000` |
| float32 | `[79999.9, 80000.0, 80000.0078125]` | `np.float64(80000 + 1 / 512)` | `011000000000` | `011000000000` |
| float32 | `[79999.9, 80000.0, 80000.0078125]` | `np.float32(80000)` | `011000000000` | `011000000000` |
| float32 | `[np.finfo(np.float32).max, 1e30]` | `3.4028236e38` | `000000000000` | `000000000000` |
| float32 | `[np.finfo(np.float32).max, 1e30]` | `np.float64(1e100)` | `000000000000` | `000000000000` |
| float32 | `[np.finfo(np.float32).max, 1e30]` | `np.finfo(np.float32).max` | `100000000000` | `100000000000` |
| float16 | `[59968, 60000, 60032]` | `np.float64(60016.0)` | `001000000000` | `001000000000` |
| float16 | `[60000, 65504]` | `80000.0` | `000000000000` | `000000000000` |
| float16 | `[1000, 1000.5, 1001]` | `1000.3` | `011000000000` | `011000000000` |
| float16 | `[60000, 65504]` | `np.int32(65536)` | `000000000000` | `000000000000` |
| float64 | `[79999.99999, 80000.0]` | `np.float32(80000)` | `010000000000` | `010000000000` |
| float64 | `[79999.99999, 80000.0]` | `80000.0` | `010000000000` | `010000000000` |
| float64 | `[2**24, 2**24 + 1]` | `np.int32(2**24 + 1)` | `010000000000` | `010000000000` |
| float64 | `[np.finfo(np.float64).max, 1.0]` | `np.longdouble(np.finfo(np.float64).max) + np.ldexp(np.longdouble(1), 969)` | `000000000000` | `000000000000` |
| longdouble | `[79999.9, 80000.0, 80000.0078125]` | `np.float64(80000 + 1 / 512)` | `001000000000` | `001000000000` |
| longdouble | `[80000, np.longdouble(80000) + np.ldexp(np.longdouble(1), -40)]` | `np.longdouble(80000) + np.ldexp(np.longdouble(1), -40)` | `010000000000` | `010000000000` |
| int32 | `[79999, 80000, 80001]` | `80000.0` | `011000000000` | `011000000000` |
| int16 | `[29999, 30000, 30001]` | `np.float32(30000)` | `011000000000` | `011000000000` |
| int16 | `[99, 100, 101]` | `100.000000001` | `001000000000` | `001000000000` |
| uint16 | `[99, 100, 101]` | `100.000000001` | `001000000000` | `001000000000` |
| int32 | `[99, 100, 101]` | `100.000000001` | `001000000000` | `001000000000` |
| int16 | `[99, 100, 101]` | `99.999999999` | `011000000000` | `011000000000` |
| uint16 | `[99, 100, 101]` | `99.999999999` | `011000000000` | `011000000000` |
| int32 | `[99, 100, 101]` | `99.999999999` | `011000000000` | `011000000000` |
| float32 | `[99, 100, 101]` | `100.000000001` | `011000000000` | `011000000000` |
| uint64 | `[2**53, 2**53 + 2]` | `np.int64(2**53 + 1)` | `010000000000` | `010000000000` |
| uint64 | `[2**53, 2**53 + 2]` | `2**53 + 1` | `010000000000` | `010000000000` |
| int64 | `[2**53, 2**53 + 2]` | `np.uint64(2**53 + 1)` | `010000000000` | `010000000000` |
| int64 | `[2**53, 2**53 + 2]` | `np.int64(2**53 + 1)` | `010000000000` | `010000000000` |
| int64 | `[2**63 - 1, 2**62]` | `np.uint64(2**63 + 1)` | `000000000000` | `000000000000` |
| int64 | `[2**63 - 1, 2**62]` | `2**63 + 1` | `000000000000` | `000000000000` |
| int8 | `[100, 127]` | `200` | `000000000000` | `000000000000` |
| int8 | `[100, 127]` | `np.int64(200)` | `000000000000` | `000000000000` |
| int8 | `[100, 127]` | `np.int16(1000)` | `000000000000` | `000000000000` |
| int8 | `[100, 127]` | `np.uint8(200)` | `000000000000` | `000000000000` |
| int8 | `[126, 127]` | `127` | `010000000000` | `010000000000` |
| uint8 | `[200, 255]` | `300` | `000000000000` | `000000000000` |
| uint8 | `[200, 255]` | `np.int64(300)` | `000000000000` | `000000000000` |
| uint8 | `[200, 255]` | `np.int32(70000)` | `000000000000` | `000000000000` |
| uint8 | `[254, 255]` | `255` | `010000000000` | `010000000000` |

Two grids extend the table (measured, exploratory). The dtype grid pairs 15 flux dtypes with 147 limits (Python and typed integers around the integer type boundaries, Python and typed floats around the float16 and float32 ranges, longdouble) and compares `np.result_type(array, limit)` of NumPy 1.26.4 with `saturation_compare_dtype` under NumPy 2.5.4: 2205 pairs, 0 differ. The mask grid runs stock and vendored `build_pixel_mask` on 12 flux dtypes against 144 limits, with the flux values placed at the limit and one step either side: 1650 pairs hold a value to place, and 0 differ. A first helper without the integer-pair exception differed in 4 pairs (int64 flux against a limit of 2**63 or 2**63 + 1, typed and untyped, where it promoted to float64 and masked the first pixel); stock compares those exactly, which fixed the exception of Edit 6.

The function of 007e3cdac, which casts only floating flux, also agrees with stock in all 47 cases and all 1650 mask grid pairs under NumPy 2.5.4: NumPy 2 compares an integer flux with an integer limit exactly, as NumPy 1 does, so the uint64 flux against `np.int64(2**53 + 1)` divergence predicted for that function does not reproduce, and the rows pass on both functions. `test_saturation_limit_masks_like_numpy_1` carries the 47 masks and `test_saturation_compare_dtype_is_the_numpy_1_result_type` carries 165 dtype cases (153 real limits drawn from the grid above and 12 complex limits outside it); the second fails on 007e3cdac at import, since that file defines no helper.

## Equivalence test

`scripts/tess_tglc_equivalence.py` builds one synthetic cutout from `--seed` (a 40 x 40 pixel, 60 frame float32 cube; 150 Gaia-like rows with one NaN G, one G of 26, one NaN BP, two NaN proper motions and one NaN epoch; a TAN-SIP WCS; a persistent bad pixel, one transient NaN pixel, saturated pixels; frame 17 all NaN and frame 41 all zero except a NaN at pixel (12, 7)). `reference` runs stock tglc `Source_cut` (network clients replaced by stubs that return the synthetic tables and HDU list), `get_psf` and `fit_psf`. `candidate` runs the vendored module. `compare` checks the arrays below.

The seed is value 1 of `docs/evidence/anu_qrng/draw-2026-12-10T023335Z.json` (6764): the default of `--seed` and the module constant `SYNTHETIC_CUTOUT_SEED` of `scripts/tess_tglc_equivalence.py`, which the test imports; `--seed qrng:docs/evidence/anu_qrng/draw-2026-12-10T023335Z.json#1` spells the same value. An allocation row of `docs/evidence/qrng_seeds/allocations.json` binds the constant to the draw and index.

### Thresholds and prediction (recorded before any comparison)

| Array | Threshold |
|---|---|
| fail mask (frames with a non-finite ePSF row) and persistent_bad_pixels | exactly equal |
| Gaia model positions | max abs dx, dy at most 1e-6 pixel |
| tess_flux_ratio | relative difference at most 1e-12 |
| design matrix A, fitted e_psf (fitted frames) | relative L2 difference at most 1e-5 each |
| star-subtracted cube, unmasked and unsaturated pixels (finite, below 80000 e-/s, not persistently bad, fitted frames) | per pixel abs difference / max(abs cube, 1), maximum at most 1e-5 |

Rows added after the first comparison, with their thresholds and prediction recorded in commit 579e3a5a7, before the first run of the extended comparator:

| Array | Threshold |
|---|---|
| fit pixel mask of every frame (pixels excluded from the fit; see below) | exactly equal |
| tess_mag of the model rows | max abs difference at most 1e-12 mag |
| subtracted cube of the reference-failed frames | all NaN in both stacks |
| residual selection | exactly equal in both stacks and nonempty |

The fit pixel mask of each stack is formed from that stack's own `_source_pixel_mask` (persistent mask, saturation with dilation, nonfinite and zero pixels) and its own low-flux expression (`0.8 * np.median(flux[usable])` under NumPy 1 for the reference, `_low_flux_threshold` for the candidate), joined as `fit_psf` joins them; a frame without a usable pixel excludes every pixel. The harness spells the join, so the row checks the helpers' output and leaves `fit_psf`'s own join to the e_psf row. Prediction for the added rows: every row passes, with tess_mag differences at or below 1e-15 mag, since tess_flux_ratio agrees at 3e-16 relative.

Changes to the comparison after the run 2 results, reported as findings of the review of 1c04033be: the position row tests each axis for a finite difference (the Python `max` of `0.0` and NaN returned `0.0`); the flux-ratio row fails when a reference ratio is zero, since the relative difference is undefined there; the subtracted-cube row takes the intersection of both stacks' residual selections where it took the reference's alone, and fails on an empty selection. The five thresholds of the first table keep their values and formulas.

Rules added after the review of 953bfaff6, recorded before their first run on the run archives (no threshold changes): the four masks (fail, persistent, fit pixel mask, residual selection) of both archives must have Boolean dtype and the shapes of the input cube, namely frames, rows by columns, frames by rows times columns, and the cube's own shape, with the subtracted cube and both input cubes of that shape and the cube three-dimensional and nonempty; any other layout is a FAIL row that ends the comparison, since an integer mask of equal values passes an equality test and then indexes frames by value, and an empty mask pair is equal and says nothing. Each relative L2 row is NaN, which fails, when the reference is empty or has zero norm, the shapes differ or a value is non-finite.

The residual selection is the set of pixels that are finite, below 80000 e-/s and not persistently bad in a fitted frame, evaluated from each stack's own persistent mask on the shared cube; it admits pixels that the saturation dilation and the low-flux cut exclude from the fit, so the subtracted-cube row covers a wider pixel set than the fit used.

Rule added after the review of 181bbda9a, recorded before its first run on the run archives (no threshold changes): after the layout row, every numeric array of both archives carries the dtype the harness writes (float64 for the Gaia model positions, tess_flux_ratio, tess_mag, A and e_psf; float32 for the subtracted cube and the input cube), and any other dtype is a FAIL row that ends the comparison. A pair of binary16 design matrices divides in binary16, where the quotient of `[195.5, 0]` against `[195.5, 1/512]` is 1.0014e-5 and fails, and the Python-float quotient of 9.990e-6 passes. Prediction: the run 3 archives keep every row passing with one added PASS row, and a planted pair of float16 design matrices exits 1 on the dtype row.

Rule added after the review of 73dd98e7f, recorded before its first run on the run archives (no threshold changes): the inputs digest of each archive must be a scalar string of 64 lowercase hexadecimal characters, the form the writer emits, and the two must be equal; a matching pair of integers, of another length or of other characters is a FAIL row of the digest row. Prediction: the run 3 archives keep every row passing, and a pair of archives that holds the integer 7 in place of the digest exits 1 on the digest row.

Rule added in 6253a698d, recorded before its first run on the run archives (no threshold changes): after the dtype row, the input cube of the reference archive and of the candidate archive must be equal byte for byte, and any difference is a FAIL row that ends the comparison. The archives hold one input array, the cube; the inputs digest covers the declared inputs (cube, time, quality, catalog, header), and a digest written beside a changed cube stays equal, so the digest alone does not certify the cube both stacks fitted. Prediction: the run 3 archives keep every row passing with one added PASS row, and a candidate archive of the run 3 pair with one finite cube pixel changed and the digest kept exits 1 on that row.

Prediction: every row passes. The vendored arithmetic copies tglc 0.8.1 operation for operation, so differences stay at floating-point and LAPACK-build scale (about 1e-12 or below for A, 1e-9 or below for e_psf). The prediction fails if the inputs digest differs between environments (the generator stream changed with NumPy), if the fail masks differ, or if any threshold is exceeded; each is then a finding with the first diverging operation. No threshold changes after the first comparison.

## Synthetic comparison result

Environments (`uv pip freeze`, sorted as printed):

- Reference, CPython 3.11.18, `uv venv --python 3.11` then `uv pip install tglc==0.8.1`: astropy==6.1.7, astropy-iers-data==0.2026.12.7.0.34.41, astroquery==0.4.7, backports-tarfile==1.2.0, beautifulsoup4==4.15.0, certifi==2026.11.20, cffi==2.1.1, charset-normalizer==3.5.3, contourpy==1.3.3, cryptography==51.0.1, cycler==0.12.1, fonttools==4.69.1, html5lib==1.1, idna==3.22, importlib-metadata==10.2.0, importlib-resources==7.1.0, jaraco-classes==3.4.0, jaraco-context==6.1.2, jaraco-functools==4.6.0, jeepney==0.9.0, keyring==25.7.0, kiwisolver==1.5.1, lazy-importer==0.1.0, llvmlite==0.50.0, matplotlib==3.11.2, more-itertools==11.2.1, numba==0.68.1, numpy==1.26.4, oauthlib==4.0.1, packaging==26.4, pandas==3.0.6, pillow==13.0.0, pycparser==3.12, pyerfa==2.0.1.5, pyparsing==3.3.3, python-dateutil==4.0.0, pyvo==1.10.0, pyyaml==6.0.4, requests==2.34.2, scipy==1.17.1, seaborn==0.13.2, secretstorage==3.5.0, six==1.17.0, soupsieve==4.1.4, tglc==0.8.1, threadpoolctl==3.8.0, tqdm==4.70.1, typing-extensions==4.16.0, tzdata==2026.6, urllib3==2.8.0, webencodings==0.6.1, wotan==1.10, zipp==4.1.2.
- Candidate, tests and compare, CPython 3.14.10, `uv venv --python 3.14` then `uv pip install numpy==2.5.4 scipy==1.18.1 "astropy>=8.0,<8.1" pytest==9.2.0` (ruff 0.17.4 and mypy 2.4.1 added for the style checks): ast-serialize==0.13.1, astropy==8.0.3, astropy-iers-data==0.2026.12.7.0.34.41, iniconfig==2.3.1, librt==0.17.0, mypy==2.4.1, mypy-extensions==1.2.0, numpy==2.5.4, packaging==26.4, pathspec==1.1.1, pluggy==1.7.0, pyerfa==2.0.1.5, pygments==2.21.0, pytest==9.2.0, pyyaml==6.0.4, ruff==0.17.4, scipy==1.18.1, typing-extensions==4.16.0.

Commands, run on a compute host from a tree holding the committed files, with `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 GOROROBA_WORKERS=1` (the worker guard of `parallel.py` gives each pooled worker one BLAS thread; a larger value multiplies threads by workers):

```
SEED=qrng:docs/evidence/anu_qrng/draw-2026-12-10T023335Z.json#1
python3.11-env  scripts/tess_tglc_equivalence.py reference --out ref.npz  --seed $SEED
python3.14-env  scripts/tess_tglc_equivalence.py candidate --out cand.npz --seed $SEED
python3.14-env  scripts/tess_tglc_equivalence.py compare ref.npz cand.npz
```

Run 2 (the harness before the comparator fixes), exit 0, thresholds unchanged, run with 4 BLAS threads and 4 workers:

| Array | Difference | Threshold |
|---|---|---|
| inputs sha256 (cube, time, quality, catalog, header) | equal | equal |
| fail mask | equal (2 frames, 17 and 41) | exact |
| persistent_bad_pixels | equal (1 pixel) | exact |
| Gaia model position max abs dx, dy | 0, 0 | 1e-6 pixel |
| tess_flux_ratio max relative | 3.139e-16 | 1e-12 |
| design matrix A relative L2 | 2.744e-18 | 1e-5 |
| e_psf relative L2 (fitted frames) | 5.776e-16 | 1e-5 |
| subtracted cube, scaled max | 0 | 1e-5 |

The prediction held: every row passes at floating-point scale.

Run 1 finding (harness defect, fixed before run 2): the first harness left pixel (12, 7), meant as the persistent bad pixel, finite in the all-zero frame 41, so `persistent_bad_pixels` returned an empty mask in both paths and the control did not exercise it. The fix sets that pixel NaN in frame 41. Run 1 passed every other row at the same magnitudes (A 2.744e-18, e_psf 5.776e-16, flux ratio 3.139e-16).

Run 3 (the harness at commit af9a35771; later commits to the harness file `scripts/tess_tglc_equivalence.py` change the comparator alone, by the rules recorded above, and leave the arrays its producers write as they were; commit 1845c4cb9 changes the candidate's rank cutoff, and the regenerated candidate archive keeps the run 3 digest (section "Rank cutoff of the linear fit"); extended comparator, thresholds of the first table and of the added rows as recorded before this run), exit 0, one BLAS thread and one worker, reference in CPython 3.11.18 and candidate in CPython 3.14.10 as above:

| Row | Difference | Threshold |
|---|---|---|
| inputs sha256 | equal | equal |
| fail mask | equal (2 frames) | exact |
| persistent mask | equal (1 pixel) | exact |
| fit pixel mask | equal (46215 excluded pixels in 60 frames) | exact |
| Gaia model position max abs dx, dy | 0, 0 | 1e-6 pixel |
| tess_flux_ratio max relative | 3.139e-16 | 1e-12 |
| tess_mag max absolute | 0 | 1e-12 mag |
| design matrix A relative L2 | 2.744e-18 | 1e-5 |
| e_psf relative L2 (fitted frames) | 5.955e-16 | 1e-5 |
| failed-frame subtracted cube | all NaN in both (2 frames) | all NaN |
| residual selection | equal (94255 pixels), 92656 in both stacks and fitted frames | equal, nonempty |
| subtracted cube scaled max | 0 | 1e-5 |

The prediction held: every row passes. The e_psf difference moved from 5.776e-16 (run 2, 4 threads and 4 workers) to 5.955e-16 (run 3, 1 thread and 1 worker). Between the archives of run 2 and run 3 the candidate's fitted e_psf differs by at most 3.6e-11 absolute (5.781e-16 relative L2) and the reference's by at most 3.6e-11 (5.799e-16), while every other shared array of the candidate (A, subtracted cube, positions, flux ratio) is bitwise equal across the two runs (measured on the archives below). A candidate run of head 8096e5f0b at 4 threads and 4 workers (CPython 3.14.7, the pinned CI interpreter in place of the 3.14.10 of the earlier runs; peak resident size of the script process 158 MB) reproduces the run 2 candidate e_psf bitwise, differs from the run 3 candidate by the same 3.6e-11 absolute, and compares against the run 3 reference at 6.211e-16 with every row passing. The shift of the comparison row appears in both stacks alike. Run 2 and its rerun differ from run 3 in thread count and worker count together, and the rerun also changes the Python patch version, so these records leave the cause of the shift open; a run that changes one setting alone would separate the thread count, the worker count and the patch version. The archives record neither thread counts nor the host, so the settings of run 2 rest on this README. The candidate of the reviewed head (1c04033be), rerun at one thread and one worker under CPython 3.14.7 (the archive in the table below; it holds no fit pixel mask, which a later change added), is bitwise identical to the candidate of run 3 in every shared array and differs in the recorded Python patch version alone (measured): the shared arrays agree across the two trees and the two Python patch versions together, which does not separate the effect of the edits from that of the patch version.

The numbers above come from these archives, kept outside the repository (about 10 MB each); the planted candidates are derived from the run 3 archives by the edits named in the controls:

| Archive | sha256 |
|---|---|
| run 1 reference | `8164ca13d679e98fea3043f2eecc5c033c204bde5f2e3906854065a00db16852` |
| run 1 candidate | `5db6c446df43689ecab45046d3ea9cafdcc1cd8296baaf802b4275577444737f` |
| run 2 reference | `ac3519e03db1f59f48b513e277b03a856296a42ee34d872d749ecf46ccdf8f3a` |
| run 2 candidate | `30cb427200c166f56537ec761fdd1ad0c33fd51b11871164875bc87100e59368` |
| run 3 reference | `1936154817c3b7c9d78671d306372ebed34eb58653d2ec62fc130350c0654df4` |
| run 3 candidate | `a5d75fb4392d40a9eb3e3e18a0f98e73a4fa927fe6393d5064bf9628aef0dbd4` |
| candidate of head 8096e5f0b, 4 threads and 4 workers | `50b4a7d1a3fa0647cf3d821a2a145ddb7a597528bac86726f256516a4cfd7ddf` |
| candidate of head 1c04033be, 1 thread and 1 worker (rerun) | `951a0a641c4d58c819acfbba2d1c6945986dbc66e437a979e00425fabaf372fd` |
| plant: `gaia_y` NaN | `f654700720a76688fe5b58a0a887895d08bce76099a929e621f04745276b9193` |
| plant: residual selection emptied | `f53be6e2b331db638293aa862e6c423e8e09be7b56e39c479a39aa7e7c7da783` |
| plant: `tess_mag` plus 1e-6 | `9c9d540b63244b01814f54cf943c8a315f9dbf8b9ac2ab44a10e876c29f5035c` |
| plant: `valid` as uint8 with one residual of a late fitted frame raised by 1 | `ed2651cad38fea34bcc3432c5b612cdc9c5f429e0865c4544a1390decfc839ba` |
| plant: `fit_mask` as uint8 | `bc08117fa199dd55d57f0b2f5e76f40c48156c7d48a1e87c798d3a4e9b4cf7ea` |
| plant: empty `fit_mask`, reference | `725747414c088dbde99d24fd50bc2d072bd952bcabdc79416e967f3a013189d2` |
| plant: empty `fit_mask`, candidate | `105bc2f52fbfd419528d382f27e52dd9f3b5d99246944c85d4a29eaed4093b05` |
| plant: `gaia_y` as float16, reference | `dc1181ffadab3e2f52dce5a1b58ad3786030371fabd631c1c4795893b982e6dc` |
| plant: `gaia_y` as float16, candidate | `cb9313d99651792139b242bd645ea098697c62d6230bfd3bab9ec8565723c676` |
| plant: `tess_flux_ratio` as float32, reference | `254713664a6a8163fbaf170d74f992110c8e96e3e13ad1873e8e3231a17984be` |
| plant: `tess_flux_ratio` as float32, candidate | `ec44b1f40182277d6bebd1a54e731f8a24a446919f4a6cfd2da2e62cdaa6251c` |
| plant: inputs digest as the integer 7, reference | `281dee38af94afef587e1e43aaf152176fe5e2344a29f8ddffd86114f7ad65ff` |
| plant: inputs digest as the integer 7, candidate | `f98710f8337cbbc7907284bde0cd6fd7c88fb9e1c9d5e6e09c613e24faf7dc32` |
| plant: float16 `A` of `[195.5, 0]`, reference | `4fedc266ebe7695ca7116e8c1c6d188155455b259194cc403305040190015671` |
| plant: float16 `A` of `[195.5, 1/512]`, candidate | `6540e0e963d08a08389eb04ac88a419ed85d1fb94bfce590e9fbab101dfd0ce3` |
| plant: cube pixel raised by 1.0, candidate | `0ea751aac6588e1446caa70ef98b8b03f31c3638c0690a122e86297ae570c3cc` |

Controls on the verdict tool, on the run 3 archives:

- `compare ref ref` and `compare` of the run 3 reference against the run 3 candidate exit 0 with 16 PASS rows (the 14 rows of head 8096e5f0b, the dtype row and the input cube row); the 14-row comparator of head 8096e5f0b exits 0 on the run 3 pair.
- Six planted candidates exit 1, each with its failing row printed (the first three come from the run 3 archives): one NaN in `gaia_y` (`gaia model position max |dx|, |dy|: 0, nan`), the residual selection emptied (`residual selection nonempty: 0 pixels`, with the equality and subtracted-cube rows failing beside it), one `tess_mag` changed by 1e-6 (`tess_mag max absolute: 1.000e-06`), the fit pixel mask stored as uint8 with equal values, the residual selection stored as uint8 with one late-frame residual raised by 1, and an empty fit pixel mask in both archives (each: `masks Boolean and shaped by the nonempty cube`). The comparator of head 953bfaff6 exits 0 on the uint8 fit mask plant and the empty plant, and exits 1 on the uint8 residual selection plant only through a NaN that the integer index drags in from frames 0 and 1 of this cutout, so the new row carries that case for any archive.
- A seventh plant pair holds the design matrix of both run 3 archives as float16, `[195.5, 0]` in the reference and `[195.5, 1/512]` in the candidate, with every other array unchanged: the comparator of this head exits 1 with the single FAIL row `numeric arrays carry the written dtypes: A float16/float16`, while the comparator of 181bbda9a divides in Python floats, reports `design matrix A relative L2: 9.990e-06` and exits 0 with every row passing, and the comparator of 953bfaff6 reports 1.001e-05 and exits 1 (both measured).
- Three further plant pairs of the run 3 archives (head aae04aeba, every other array unchanged) each exit 1 with one FAIL row: `gaia_y` as float16 in both archives (`numeric arrays carry the written dtypes: gaia_y float16/float16`), `tess_flux_ratio` as float32 in both (`... tess_flux_ratio float32/float32`) and the inputs digest as the integer 7 in both (`inputs sha256 equal: 7`, which the comparator of 181bbda9a accepts as equal). The run 3 pair exits 0 with 15 PASS rows at head aae04aeba and 16 at the head with the input cube row, `compare ref ref` exits 0, and the NaN `gaia_y` plant exits 1.
- An eighth plant keeps the run 3 reference and takes the run 3 candidate with the cube pixel (frame 1, row 3, column 3) raised by 1.0 and the inputs digest unchanged: the comparator of this head exits 1 with the single FAIL row `archived input cube bytes equal: 96000 values`, and the comparator of 007e3cdac exits 0 with every row passing (both measured). `test_compare_fails_on_a_changed_input_pixel_under_a_stale_digest` carries the plant.
- The comparator of the reviewed head (1c04033be) exits 0 on the NaN `gaia_y` plant, since `max(0.0, nan)` is `0.0` in Python: the control separates the two comparators.
- The unit tests (302 passed in about 22 s at one thread, under `filterwarnings = ["error"]`; the suite of 007e3cdac holds 103 tests) include the same plants and a zero reference flux ratio, which fails closed. Three baselines apply. The suite of 181bbda9a holds 56 tests, and 20 of them fail against the tree of 953bfaff6 (whose own suite holds 35 tests): the three saturation-limit range cases, the flux-overflow case, three fractional sizes, four integer masks, one integer-mask pair, four wrong or empty fit masks, the empty cube, two zero-norm references and the empty design matrix; seven of those 20 (the three saturation-limit range cases, the flux-overflow case, the two zero-norm references and the empty design matrix) return the same values or exit statuses on 953bfaff6 and separate it only through the `RuntimeWarning` that `filterwarnings = ["error"]` in `pyproject.toml` turns into a failure. Against the tree of 1c04033be, the all-NaN median grid and the zero flux ratio separate under the same configuration alone, each returning the same NaN and exit status there. Of the 103 tests of 007e3cdac, 33 fail against the tree of 181bbda9a (measured): the float16 design matrix pair, fourteen dtype plants, eight digest plants, one size of `40+0j` (two spellings), one Boolean size (two spellings), five saturation limit cases and the overflow-cutoff row. Two of the 33, the overflow-cutoff row and the saturation case of a float32 limit on float64 flux, pass under `-W default` and fail through `filterwarnings = ["error"]` alone (each returns the stock value there and raises a `RuntimeWarning`). Seven mutations of the vendored code fail their targeted tests: the NumPy 2 threshold expression, a median that ignores `usable`, a zero median grid, a mean in place of the median, proper motion off, a zero cubic term and a zero quadratic term of the magnitude polynomial. Reversing the sign of the `y` weight of `bilinear` still fails `test_interpolation_matches_independent_kernel`.

Scope of the claim: one synthetic cutout of 40 x 40 pixels and 60 frames on one host and one pair of library stacks, with a TAN-SIP WCS and 147 modeled stars. The fit pixel mask row compares the helpers of both stacks as the harness joins them, the e_psf row covers `fit_psf`'s own join, and the residual selection is wider than the fit mask (above). The real sector-39 comparison, a larger Gaia cone, the stock `Source_cut` path with network answers and a pooled run of the subtraction are not run.

## Rank cutoff of the linear fit

Observation (measured). The hosted `tests (core)` run at commit debfc11ea failed `test_linear_fit_returns_nan_unless_the_system_has_full_rank` on the exactly proportional 3 x 2 matrix: `gelsy` at the default `cond = eps` returned rank 2, and the same test passed on the next head with no code change. For an exactly dependent matrix the incremental condition estimate `gelsy` compares with `cond` (next paragraphs) is roundoff of the order of eps, and the default cutoff `cond = eps` sits on that value, so the verdict follows the BLAS kernel that OpenBLAS selects at run time. The table shows rank 2 returned in rows whose trailing diagonal ratio lies below eps (the proportional matrix under Prescott, Haswell and Zen; the identical columns under the default dispatch and SkylakeX), so the diagonal ratio shows the size of the roundoff and does not decide the rank.

Method (measured, exploratory, before any edit). `scipy.linalg.lstsq` with `lapack_driver="gelsy"` at the default `cond` for each small matrix, and the diagonal ratio |R_nn| / |R_11| of `scipy.linalg.qr(mode="r", pivoting=True)`, under each `OPENBLAS_CORETYPE`, one thread (`OPENBLAS_NUM_THREADS=1`), NumPy 2.5.4, SciPy 1.18.1, OpenBLAS as bundled with the wheels, on an x86-64 workstation with AVX-512.

| Kernel | Proportional [[1,2],[2,4],[3,6]]: rank, diagonal ratio | Identical columns [[1,1],[2,2],[3,3]]: rank, diagonal ratio | Full-rank control [[1,0],[0,1],[1,1],[2,1]]: rank, diagonal ratio |
|---|---|---|---|
| default dispatch | 1, 1.094e-16 | 2, 2.187e-16 | 2, 0.5 |
| Prescott | 2, 1.327e-16 | 2, 2.654e-16 | 2, 0.5 |
| Haswell | 2, 1.327e-16 | 2, 2.654e-16 | 2, 0.5 |
| SkylakeX | 1, 1.094e-16 | 2, 2.187e-16 | 2, 0.5 |
| Zen | 2, 1.327e-16 | 2, 2.654e-16 | 2, 0.5 |

The proportional matrix is judged full rank under Prescott, Haswell and Zen, which reproduces the hosted failure; the identical-column matrix is judged full rank under all five, which the earlier README recorded for the default dispatch. The diagonal ratio is the quantity of the first measurement; `gelsy` decides with another one (next paragraph), so the margins below restate the measurement in `gelsy`'s terms.

Criterion. `DGELSY` takes the rank k of the largest leading block of the pivoted QR factor whose incremental condition estimate (LAPACK `DLAIC1`) compares the estimated smallest singular value with `cond` times the estimated largest. The diagonal ratio |R_nn| / |R_11| is neither this estimate nor the singular value ratio sigma_min / sigma_max of the matrix, so a margin stated in diagonal ratios does not bound the estimate.

Measurement in `gelsy`'s terms (measured; prediction written before the first run: all 58 matrices keep full rank at sqrt(eps) under every kernel, the smallest largest-full-rank cond lies between 1e-7 and 3e-5, the smallest sigma_min / sigma_max lies between 1e-7 and 1e-4). Head e3c715824, one thread, one worker, the interpreter and libraries above. Inputs: every matrix `fit_psf` hands `_fit_linear_model` on the synthetic cutout of the equivalence harness, after the nonfinite rows are dropped, and `scipy.linalg.lstsq(..., lapack_driver="gelsy")` with an explicit `cond`. The largest full-rank cond of a matrix is the largest `cond` at which `gelsy` still returns rank 532, found by bisection on log10(cond) to 0.1 percent; the table takes the smallest of the 58 (a matrix whose `gelsy` rank stays full above the running smallest value is not bisected further), so it reports extrema over the 58 matrices and no per-matrix values. The singular values come from `scipy.linalg.svdvals`.

| Kernel | Matrices of full rank (532) at cond = 1.490e-8 | Smallest largest-full-rank cond | Smallest sigma_min / sigma_max | Largest sigma_min / sigma_max |
|---|---|---|---|---|
| default dispatch | 58 of 58 | 2.429e-5 | 2.159e-5 | 2.389e-5 |
| Prescott | 58 of 58 | 2.429e-5 | 2.159e-5 | 2.389e-5 |
| Haswell | 58 of 58 | 2.429e-5 | 2.159e-5 | 2.389e-5 |
| SkylakeX | 58 of 58 | 2.429e-5 | 2.159e-5 | 2.389e-5 |
| Zen | 58 of 58 | 2.429e-5 | 2.159e-5 | 2.389e-5 |

The prediction held. The five kernels agree to the digits shown (the singular value ratios agree to 12 digits). The same bisection on the three small matrices gives the largest full-rank cond in `gelsy`'s terms: 9.782e-17 (proportional, default dispatch and SkylakeX) or 2.461e-16 (proportional, the other three), 2.475e-16 or 2.587e-16 (identical columns, by the same split of kernels), and 0.382 (control, every kernel). Under every kernel the proportional and identical-column matrices return rank 1 at cond = 1.490e-8.

Cutout dimensions (measured on the same 58 matrices). Each design matrix holds the usable pixel rows of its frame and the 529 regularization rows of `get_psf`, and has 532 columns. The row counts run from 1378 to 1396 and total 80467, so the pixel rows total 80467 - 58 x 529 = 49785, which equals 60 x 1600 - 46215, the usable pixels of the 60 frames after the 46215 excluded fit-mask pixels; the equality holds because the two failed frames (17 and 41) contribute no usable pixel.

Cutoff. `cond = max(m, n) * eps` of the precision SciPy solves in, for the m finite rows and n columns of the system: the default `rcond` of `numpy.linalg.lstsq` (documented: "The default uses the machine precision times ``max(M, N)``", NumPy 2.5.4 docstring), where `scipy.linalg.lstsq` defaults to `cond = eps` (`np.finfo(a1.dtype).eps`, SciPy 1.18.1 source). `scipy.linalg.lstsq` solves in the common type of the matrix and the values (single precision for float16, float32 and complex64, whose components have at most 32 bits; double precision for float64, complex128 and integers), and the cutoff takes the eps of that component precision; the pilot's design matrices are float64. `DGELSY` takes as rank the order of the largest leading block R11 of the pivoted QR factor "whose estimated condition number is less than 1/RCOND" (documented, LAPACK `dgelsy.f`, Purpose), and its loop accepts a column when `SMAXPR*RCOND.LE.SMINPR` (same file). The cutoff is a roundoff tolerance: it separates exact dependence from roundoff and leaves every conditioning judgment to the caller, as stock does.

Roundoff side (measured, prediction recorded before the run). `rank_cutoff_measure.py` in this directory, modes `m2gen` and `m2`: 152 matrices of known rank (rank-deficient up to the roundoff of their products: the proportional and identical-column 3 x 2 matrices and 150 products and column copies seeded by `DEPENDENT_MATRIX_SEED`, m from 3 to 2449 and n up to 526, built without a forced kernel), and for each the bracket of the largest `cond` at which `gelsy` still returns a rank above the known rank (bisection on log10(cond) to 0.002 decades), under the default dispatch, Prescott, Haswell, SkylakeX and Zen, one thread, NumPy 2.5.4 and SciPy 1.18.1 wheels on an x86-64 workstation with AVX-512. The largest upper bracket over all matrices is 0.388 of `max(m, n) * eps` (the identical-column 3 x 2 matrix under Prescott, Haswell and Zen, 2.587e-16 against 6.66e-16); the default dispatch and SkylakeX reach 0.372. A first run on a fixed seed and a coarser bisection gave the same maxima, set by the 3 x 2 matrices. Output: `rank-cutoff-m2.jsonl` (every row whose upper bracket exceeds 0.2 and the per-kernel maximum). Under a forced Haswell kernel NumPy's bundled OpenBLAS (the 64-bit-integer build) ended the process with a segmentation fault inside a matrix product, so the script builds the matrices in an unforced process and the forced processes call SciPy's `gelsy` alone. The ARM kernels of the hosted runners are tested by the test file alone.

Real-scale side (measured, prediction recorded before the run). Mode `m1`: synthetic cutouts seeded by `CUTOUT_SEED`, of side 40 and 150 at the harness's star density (150 and 2109 stars), sky backgrounds 5, 100, 1000 and 5000 e-/s (and the harness's 60), weight powers 0.8 and 1.4, the weighted design matrix of frame 0 as `fit_psf` hands it to `_fit_linear_model`; the cutouts carry no planted masks, saturated pixels or bleed trails. The smallest lower bracket of the `gelsy` estimate over the 17 matrices is 1.631e-5 (side 40, background 5, power 0.8); every matrix is full rank at `cond = eps`, at `max(m, n) * eps` (at most 3.6e-12) and at sqrt(eps), and every estimate lies at least 6.5e6 times above `max(m, n) * eps`. The estimate rises with the background (side 150, power 1.4: 1.84e-5 at 5 e-/s, 9.34e-5 at 5000 e-/s), against the recorded prediction that it falls; the usable pixel rows grow with it (12072 to 15823 at side 150), and hypothesis: the low-flux threshold excludes fewer pixels when the background dominates the scene. Zeroing the center ePSF column, whose regularization entry is 0, gives rank 531 at `cond = eps`, so a frame whose data leave that node unconstrained returns NaN in stock and here alike. Two runs give the same output bytes. Output: `rank-cutoff-m1.jsonl`.

Margin (measured values against `max(m, n) * eps`): the dependent matrices lie at most 0.388 of it under every kernel measured (a factor 2.6 below), and the cutout matrices lie at least 6.5e6 times above it. The roundoff margin is the narrowest; it is measured on five x86 kernels, and the ARM and macOS legs of the hosted checks give one run each of the test file's three small matrices.

Change from stock (documented, tglc 0.8.1 `tglc/effective_psf.py` lines 28-39 of the sdist above, read in the installed copy of the same version). Stock calls `lstsq(..., lapack_driver='gelsy', check_finite=False)` at the default `cond = eps` and returns NaN parameters whenever `gelsy` reports a rank below the column count; the vendored function differs by the cutoff alone, `cond = eps` becoming `cond = max(m, n) * eps`. A system whose `gelsy` estimate lies between eps and `max(m, n) * eps` fits in stock and returns NaN here; that band is roundoff, where the stock verdict follows the kernel, and none of the 58 harness matrices or the 17 real-scale matrices lies near it. A system that stock declares rank deficient stays deficient.

Full-rank path. The driver, the QR factorization and the solve are the same calls; only the rank decision changes. The candidate archive regenerated at 1845c4cb9, the commit that changes the cutoff, and again at 002c3d40f (seed and environment of run 3, one thread, one worker), has sha256 `a5d75fb4392d40a9eb3e3e18a0f98e73a4fa927fe6393d5064bf9628aef0dbd4`, the digest of the run 3 candidate archive in the table above, so every value of the run 3 archives stays bit for bit, and the comparator on the run 3 pair exits 0 with 16 PASS rows. The test file passes under the default dispatch and under each forced kernel above at e3c715824 (289 tests), and under the default dispatch and Prescott at 002c3d40f (302 tests). The candidate regenerated under `cond = max(m, n) * eps` (same seed, environment, thread and worker count) has the same sha256 `a5d75fb4...`, its comparator run exits 0, and the test file passes under the default dispatch, Prescott and Haswell (302 tests).

## Pilot contract

The initial model and proposed tests precede the sector 39 measurements below. The pilot uses frame slices and the measured choices below.

- Earlier whole-source memory model. For a cutout of side s with N float32 cadences and the default oversampling (23 x 23 samples, 532 parameters), the cube costs C = 4 N s^2 bytes and the design matrix A costs M = 8 (s^2 + 529) 532 bytes, which is 23 MB and 9.1 MB at s = 40, N = 3600, and 324 MB and 98 MB at s = 150. Write F = C + M, W for the workers, K = `WORKER_CACHE_SIZE` = 4 and q for the cutouts a run takes in sequence. `fit_cube` maps a `partial` that holds A and the whole source through `parallel.ordered_map`, so one pickled callable `payload` is about F. The copy counts follow from `ordered_map`, `_run_chunk`, and CPython 3.14.10 (the workstation interpreter) `concurrent/futures/process.py` and `multiprocessing/queues.py`:
  - Parent. The caller holds the cube (C) and A (M), and `ordered_map` holds one `payload` (F). Each `pool.submit(_run_chunk, key, payload, chunk)` stores the same `payload` object in its `_WorkItem` (`ProcessPoolExecutor.submit`), and `_ExecutorManagerThread.add_call_item_to_queue` wraps it in a `_CallItem` that references that object, so 4 W pending chunks add no payload copy. The call queue is `_SafeQueue(max_size=W + EXTRA_QUEUED_CALLS)`, which bounds the number of calls in the queue and says nothing of copies; its feeder thread (`Queue._feed`) pickles one call at a time with `_ForkingPickler.dumps` and sends it with `send_bytes`, so one serialized call (F) exists in the parent at a time. The parent holds at most C + M + F + F = 3 F.
  - Each worker, receive phase. `Queue.get` holds the serialized call (F) from `_recv_bytes` while `_ForkingPickler.loads` builds the second payload (F), and the lock around the read is released before the unpickling, so workers overlap in this phase. The cache of an earlier chunk adds min(q, K) callables (F each), and this holds from the second chunk of the first cutout on. The receive peak is R = (2 + min(q, K)) F.
  - Each worker, solve phase. `_run_chunk` (`parallel.py:221-228`) keeps its `payload` argument (F) for the whole chunk and has two sub-phases that do not overlap. Load: `pickle.loads(payload)` builds the callable (F) while the cache holds the callables of earlier cutouts, min(q - 1, K) of them since this cutout's key is absent, so the load peak is (2 + min(q - 1, K)) F, at most R. Fit: `_worker_cache` pops its oldest entry once it holds K and then stores the new callable, so the cache holds min(q, K) callables, and a fit adds about 3 M (the weighted copy of A, the finite-row copy and the solver workspace, from the reading of `fit_psf`); the fit peak is S = (1 + min(q, K)) F + 3 M. A worker peaks at max(R, S). S exceeds R only when 3 M exceeds F, which fails at both sizes above (294 MB against 422 MB at s = 150; 27 MB against 32 MB at s = 40), so R sets the worker term.
  - Mask. The estimate assumes a source without a cube-shaped mask: `StarModelSource.pixel_mask` (`star_source.py:35`) is None as `source_from_arrays` leaves it, and `mask` is two-dimensional. A Boolean `pixel_mask` of the cube's shape, which `_source_pixel_mask` accepts, adds N s^2 bytes (81 MB at s = 150, N = 3600) to every copy of the source, and so to F and C wherever they appear.
  - Bound. B(W, q) = 3 F + W max(R, S). It adds the parent's peak to every worker's peak, which need not coincide in time, so it overstates the process tree, and it holds when each worker takes a chunk of every cutout, which 4 W chunks per cutout make the usual case. It leaves out the interpreter and library imports of each process, the allocator's retained free memory, and the chunk items and results (frame indices for `fit_cube`).
  - Figures. At s = 150, N = 3600 and W = 4, F = 422 MB and M = 98 MB, so R = (K + 2) F = 2.532 GB and S = (K + 1) F + 3 M = 2.404 GB per worker once q reaches K. B is 6.3 GB for one cutout (q = 1), 8.0 GB for q = 2, 9.7 GB for q = 3 and 11.4 GB for q of 4 or more, since the cache fills at K = 4 and R stops growing. With a cube-shaped mask (F = 503 MB) B is 13.6 GB from q = 4. The earlier count of 4 W queued payloads does not follow from the executor and the queue source and is withdrawn.
  The deciding measurement samples the resident size of the whole process tree (parent and workers read together at each sample, summed) for one cutout and for four cutouts in sequence at one and at W workers, and replaces B as the authority. The sum of the per-process `VmHWM` values stays an upper bound at most, since each process peaks at its own time. Before it runs, set `GOROROBA_WORKERS` so that B stays under the host memory. Sending per-frame slices in place of the whole source removes the cube terms, the pattern `subtract_star_model` already follows.
- Failed WCS inversions (boundary, stock behavior kept). `model_catalog` calls `wcs.all_world2pix` per row. A non-finite pixel coordinate leaves the row out through `in_model_catalog`; an astropy `NoConvergence` from a non-invertible SIP polynomial propagates and ends the catalog step. The deciding test is a two-row WCS stub: one row returning NaN and one finite asserts one surviving row, and a stub raising `NoConvergence` asserts either the exception or a row-level drop, whichever the pilot adopts.
- The default fits quality-flagged frames. The pilot rejects them before binning. With `reject_flagged=True`, a flagged frame keeps a NaN parameter row. The subtraction includes the three plane terms. The finite flagged frame and the plane-only scene in `tests/test_tess_tglc_star_model.py` check both decisions.
- Subtraction parallelism. `subtract_star_model` maps (image, ePSF row) items of the fitted frames through `parallel.ordered_map` at the default `MIN_PARALLEL_ITEMS`, so a run of fewer than 64 fitted frames or one worker stays serial and returns the per-frame bits of the stock loop; a test pickles the per-frame callable. The harness reference path maps its stock fits through `parallel.ordered_map` (`min_items = 8`, as `fit_cube`) and its subtraction at the default threshold, as `subtract_star_model`; `parallel.py` holds only standard-library code, so the stock environment imports it, and every numerical call of the reference stays stock tglc's or the harness's own.
- Retain the stock refusal of invalid peak flux and allow a zero ratio from underflow. The pilot also rejects any nonfinite ratio in the modeled footprint. The real color range below tests the extent of extrapolation.
- Rank detection (boundary, stock behavior changed). `_fit_linear_model` declares a system rank deficient when `gelsy` returns a rank below the column count at `cond = max(m, n) * eps` (Edit 10). Stock tglc and the first vendored version used the default `cond = eps`, where an exactly dependent column returned a kernel-dependent rank (section "Rank cutoff of the linear fit" above). With the explicit cutoff the 152 matrices of known rank measured return a deficient rank under each of the five x86 kernels, and the test file covers the proportional, identical-column, sum-column, one-row and full-rank cases and the cutoff of each working precision and finite-row count. A system whose estimate lies between eps and `max(m, n) * eps` fits in stock and returns NaN here; the real-scale matrices measured lie at least 6.5e6 times above that band.
- Integer flux. `_low_flux_threshold` returns the float64 product of the stock expression. `build_pixel_mask` compares an integer flux with an integer limit exactly and with a float limit in the dtype of `saturation_compare_dtype`: the NumPy 1 value-based result, in which a float limit outranks integer flux in kind and keeps its own dtype (float64 for a Python float), then promotes with the flux dtype (an int16 flux against `100.000000001` compares in float64, so the pixels 99, 100 and 101 give the mask 0, 0, 1; an int16 flux against a typed float16 limit compares in float32; an int64 flux against a typed float32 limit in float64). FITS flux in the pilot is float32.

## Open decisions

- `requirements.txt` pins `astropy==8.0.3`, so the hosted `tests` check runs `tests/test_tess_tglc_star_model.py` and the file imports astropy unconditionally. The other lock files (`docs/notes/gq-max.lock.txt` and the provider environments) are untouched.
- `docs/state/hypercomplex-libraries/libraries.json` is regenerated under the pinned CI venv extended with astropy: astropy and erfa map to the astropy and pyerfa rows. `tess` is the in-tree package `gororoba_quantum/tess/`, which the generator reads as an empty import root, since it records the stems of tracked `.py` files and no package directory; `tglc` stays an empty key because only the reference harness imports it. The regeneration also refreshed the role text of four rows (httpcore2, httpx2, mcp-types, truststore) from the installed metadata.

## Sector 39 replication inputs and checks

The predictions in `sector39-predictions.toml` at 2765c5013 precede acquisition.
The scoring clarification in `sector39-scoring.toml` at c3643029c follows input
inspection and precedes residuals and scores. The historical predictions are
unavailable. The replication has its own verdict.

Run `python3 sector39.py` in the directory of six raw inputs named by SHA-256
in that script. The file names of the four MAST Tesscut archives give the RA
of each tile. The tiles cover camera 1 CCD 2 in sector 39. Their 84-pixel
sides overlap by 22 pixels. Cadences, times, flags and finite overlaps agree.
The 146-pixel mosaic loses three pixels on each edge. Gaia DR3 comes from
ESA TAP. JPL Horizons supplies hourly 2026 ED138 coordinates at TESS
(observer 500@-95) from 2021 May 25 through June 26.

* Of 3,879 exposures, 2,991 have zero quality flags and finite time. Only
  these enter 168 nonempty three-hour bins. A zero bin flag records this
  selection. It does not certify every pixel. Raw accepted flux spans
  24.8072 to 92,073.66 electrons/s with median 461.815. The first-frame
  FLUX_BKG median is zero on each tile. These checks establish a positive
  input floor. They cannot establish the upstream sky treatment.
* A pixel reaching 80,000 in any contributing exposure masks that bin
  and seven vertical neighbors on either side. The 168 saturated bin-pixels
  expand to 2,520. Longer trails can survive. The fit also applies the
  persistent mask and its saturation logic.
* TAP returns 480,434 rows, matching a separate count. Of 253,887 modeled
  stars, 214,931 have finite BP minus RP, spanning -3.432 to 6.099 mag.
  Missing colors use G minus 0.430. All model ratios are finite, from
  3.017e-8 to 1. This checks arithmetic, leaving the color calibration at
  the extremes uncertain. The two-row WCS test keeps the finite coordinate,
  drops a NaN coordinate and propagates a solver exception.
* In bins 0, 84 and 167, gelsy reports rank 532. The largest tested full-rank
  cutoff divided by the working cutoff, using 12 geometric bisections up to
  one, is 491649, 502964 and 511003. Adding 1,000 electrons/s and raising
  the saturation threshold equally increases the margins to 698458, 694015
  and 721100. Admitted rows including regularization increase from 17700,
  17130 and 17695 to 20107 each. Holding the original 17700 rows in bin 0
  gives 858840 after the addition. Weight changes suffice there. The
  increase cannot be attributed solely to admitting more pixels.

### Synthetic memory check

The seed 6764 fixture has 60 frames of 40 by 40 pixels. Four sequential
cutouts vary the first matrix entry by multiples of 1e-10. The serialized
callable shrinks from 9,490,817 to 9,075,780 bytes. The removed float32 cube
alone accounts for 384,000 bytes. The same cutout yields identical fit
hashes across modes. Peak RSS sums the parent and children every 20 ms.

| Workers | Cutouts | Whole source (bytes) | Frame slices (bytes) |
|---:|---:|---:|---:|
| 1 | 1 | 143462400 | 143532032 |
| 1 | 4 | 143462400 | 145694720 |
| 4 | 1 | 714199040 | 594857984 |
| 4 | 4 | 872153088 | 733335552 |

The forecast holds at four workers and four cutouts. One worker shows a
small increase. One trace counts shared pages per process and may miss
short peaks. The large-cube model above remains an extrapolation.

### Fit comparison and track scores

The reference uses the PyPI tglc 0.8.1 sdist
`9879602a0fe017b4f3b562d63d31c9b99a2466c963ab7ddfe83295f5ad2b9c41`.
The extracted effective_psf module omits the unused wotan import and
light-curve functions beginning at fit_lc. On the shared source, masks and
power 1.4, get_psf gives identical 20129 by 532 designs. Both fit_psf
implementations yield 168 finite rows with maximum absolute difference
zero. Applying the same subtractor gives identical failure flags and zero
relative residual difference. This isolates the fitting routines. Catalog
building and subtraction have no independent stock comparator here.

The primary apparent path runs from (105.580,70.777) to (37.836,72.592)
in zero-based pixels. In `sector39-tracks.csv`, column 5 selects apparent
coordinates and 3 selects ICRF. Each group starts with the unshifted path.
Compute (amplitude minus median control) / (1.4826 times control MAD).
Every group retains all 84 controls.

| Coordinates | Aggregation | Forward | Time reversal | Row reversal |
|---|---|---:|---:|---:|
| Apparent | Mean | 3.0663 | 0.2995 | 0.1853 |
| Apparent | Median | 5.8462 | 0.4568 | 0.3950 |
| ICRF | Mean | 4.5206 | 0.1605 | 0.0708 |
| ICRF | Median | 11.6866 | 0.8577 | 0.3550 |

The primary contrast barely clears 3 with 105 bins forward and 97 in
reverse. Both conditions hold for the separate replication. The score
depends strongly on position convention and aggregation. Nearby control
patches overlap, reversal retraces the same field, and the cleaning mask
follows the forward path. A static WCS, approximate time conversion, and
the crowded SPOC field limit comparison to TICA. The contrast has no
calibrated Gaussian tail probability. It cannot settle the earlier verdict
or identify a new object.

| Sector | Han et al. reported S/N | Replication contrast |
|---|---:|---|
| 12 | 9.9 | Earlier reversed control failed. Outside this run. |
| 39 | 5.1 | 3.0663 |
| 66 | 14.6 | Unmeasured |
| 93 | 20.0 | Unmeasured |
| 104 | 20.7 | Unmeasured |

The published comparisons use arXiv:2610.40106v1 and the pipeline
description in arXiv:2611.18452v1. The sector 19 blind search requires
its own forecast. The sector 39 result gives it neither a detection nor
an exclusion.

### Matched background sensitivity

The primary pass under the frozen recipe fails a robustness check. The
pilot keeps the blind search closed. The initial cleaner masks only the
forward tube when computing background medians. Control patches therefore
see different missing pixels. The target keeps 105 time bins while many
parallel tracks keep more. Motion reversal alone cannot diagnose this bias.

The exploratory replay gives every path its own three-pixel tube, including
the reversed and offset tracks. Both sides must supply each background
pixel. The forward amplitude stays at 5.14595e-6. The control center changes
from -6.57328e-7 to -2.95136e-7 and the robust scale from 1.89261e-6 to
2.14670e-6. The numerator shrinks and the denominator grows. Together these
changes lower the apparent-coordinate mean score from 3.0663 to 2.5346.
Time reversal gives -0.2607. Both directions retain 105 bins and 84 controls.

The matched ICRF mean gives 4.3002 forward and -0.2090 reversed. The
corresponding median scores are 4.4924 forward in apparent coordinates and
8.9606 in ICRF. Choosing a convention by its result would change the test.
The matched rows live in `sector39-matched.csv`. Run `sector39.py` to print
both methods. Future sectors need an external astrometric calibration and
a fixed path-symmetric procedure before opening scores.

The replay driver selects the input digests, sector geometry and Horizons
columns. The shared path photometry module accepts arrays and a WCS.
It maps offsets through the ordered worker pool and keeps a missing value
at each rejected exposure. The two-worker replay on the retained fits
reproduces all 1,020 original and 1,020 matched rows exactly, including
offset order and counts. Both comparisons reuse the sector 39 source.

The [paired field measurements](paired_fields.md) cover time support,
detector exclusions and the four additional ED138 sectors. The
[review record](../../archive/reviews/tess-paired-support/record.md)
describes the boundary tests and the limits of the comparison.

[The detector-bounded ED138 refit](support-refit.md) retains both aperture rules and five-sector scores.

[The ED138 calibration protocol](ed138-calibration.md) defines the next controlled comparison and keeps blind scoring closed.
[Gaia calibration support](gaia-calibration.md) records the catalog veto before photometry.
[Remote-template calibration](remote-template-calibration.md) replaces isolated-star injection templates with remote-crop ePSFs for crowded fields.
[Remote-template field selection](remote-field-selection.md) freezes the selection computation and records its outcome. [Remote-template field photometry](remote-field-photometry.md) freezes the photometry stages and the per-field PRF forecast.

[TESS TNO-2 forced recovery](tno2-forced-recovery.md) identifies TNO-2 as 2010 WD81, scores its forced recovery along the JPL orbit, and derives the complete-support rate limit and the flux depth of the matched cleaner.

[GLS-Walsh scores](gls-walsh-results.md) score the GLS patch photometry of 2010 WD81 and ED138 against PREDICTIONS-gls-walsh.md: the IVW standard errors understate the offset scatter by 3 to 13 times, ED138 calibrates, and 2010 WD81 reaches calibrated 5.17 and 3.36 in sectors 19 and 73, the three-sector combination is void (unnormalized ePSF grids mix amplitude units), and its rank readings against the 84 offset tracks bound no p-value below 8/85 over the 8 looks (exploratory, spent sectors).

[GLS window ablation](gls-window-results.md) reruns the GLS photometry with 1.5 to 3.0 day background lags against PREDICTIONS-gls-window.md: 2010 WD81 stays above 3 in sectors 19 and 73 (4.51 and 4.49), which the prediction reads as the weights carrying the gain, while low-variance bins at the edge of an orbit gap carry the ED138 sector 66 reverse (4.06) and part of the sector 73 forward score (exploratory, spent sectors).

[Detector falsification](detector-falsification.md) tests the claim that the moving-object detector is optimized: the sensitivity and the Gaussian noise model are refuted by measurement, the common-mode remedy by derivation, and its outcome section scores each resolution.

[Robust amplitude](gls-robust-results.md) scores the Huber M-estimate against PREDICTIONS-robust-amplitude.md: offset scatter falls to 1.3 to 2.6 times the formal error, 2010 WD81 rises to 9.89, 5.89 and 5.42, and held-out ED138 sector 104 favors IVW (RB-5b fails).

[Flux unit](gls-flux-results.md) scores the unit-response kernel against PREDICTIONS-flux-unit.md: the three sectors agree on one flux (chi-square 0.26); the combined 12.66 restates spent per-sector scores.

[Per-bin amplitudes](gls-bins/README.md) hold the arrays behind the GLS, window, robust, flux and gap tables, with a replay of each table.

[Bin-order predictions](PREDICTIONS-bin-order.md) fix three nulls that keep the order of the bins and the leading
component of the offset tracks before ED138 sectors 12 and 104 are read; [bin_order.py](bin_order.py) scores them.
[Bin-order results](bin-order-results.md): blocks of 8 bins hold the offset scatter that single-bin signs understate
1.6 to 2.4 times, the bins within 1.5 days of a segment edge hold 0.78 to 1.05 of the offset variance, and one
pre-gap bin carries 25.8 of the 72.2 raw S/N of ED138 in sector 104.

[Post-gap carrier predictions](PREDICTIONS-post-gap-carrier.md) name what carries the offset excess after the orbit
gap of sector 59 before [post_gap_patches.py](post_gap_patches.py) writes its per-bin patch tables under four
background windows. [Post-gap carrier results](post-gap-carrier-results.md): the excess is in the frames after the
gap and stays at 0.81 and 0.73 of standard under a 0.5 day lag and a later-side background, and the quadratic
surface fitted to the whole square carries none of it. Exploratory, after the table was read: three pairs of columns that brighten after the gap lie
beside the track at 8 to 10 percent of the raw background level, the offset tracks share their columns, and their
medians under the fit's weights give 0.78 to 1.03 of the excess in three windows; the prediction of that share
fails one clause, for the bins before the gap under a later-side background.

[Strap distance predictions](PREDICTIONS-strap-distance.md) state what the strap-column reading of that excess
predicts before [strap_distance.py](strap_distance.py) places the ED138 tracks on the detector and the raw
profiles of sectors 19 and 73 are read. [Strap distance results](strap-distance-results.md): the distance rule
fails on the ED138 windows (a bias 23.6 columns from every listed column, and none on a track 0.08 columns from
one), and neither sector reaches the background level the raw-flux clauses ask, so the reading keeps sector 59 as
its one sector.

[Fresh field predictions](PREDICTIONS-post-gap-fresh-fields.md) fix 14 unread fields of sector 59, a screen and a
share band before [post_gap_fresh_fields.py](post_gap_fresh_fields.py) fetches a pixel.
[Fresh field results](post-gap-fresh-fields-results.md): the first field, 160 rows from the read square on the same
columns, has an offset median of -17.02, and the ten bins after the orbit gap hold 0.986 of it.

[Strap or scatter predictions](PREDICTIONS-strap-or-scatter.md) fix a scan of that bias across the columns of one
square, a field 52 columns from every listed column and three remedies with a planted source, before
[strap_or_scatter.py](strap_or_scatter.py) reads a pixel. [Strap or scatter results](strap-or-scatter-results.md): the
strap columns give the bias one signed profile on three strap groups and none 52 columns away, and the
offset tracks scatter 3 to 85 times their formal error after the gap over the whole area, strap or not. Scaling each bin's error by the offset tracks sets a planted source 8.61 scatters apart on an unread field, against
1.32 without it; a common sign below every strap group is refuted by field 2.
[Bin error scaling predictions](PREDICTIONS-bin-error-scaling.md) test that scaling against no remedy, a dropped window
and a shifted control on three fields off that CCD, by a contrast computed without a planted source and linear in the
flux at fixed pixel variance and background. [Bin error scaling results](bin-error-scaling-results.md): all three fields
tie, so the choice stays undecided there; exploratory checks find the shifted control of sector 66 aliased.
[Offset tails predictions](PREDICTIONS-offset-tails.md) test it on ED138 sectors 12 and 104 with the standard deviation as
scatter, whose jackknife error [offset_scatter_calibration.py](offset_scatter_calibration.py) finds right to 11 percent on the
three scored fields with their registered control, and to 23 percent with a scatter of its own on each side.
[Offset tails results](offset-tails-results.md): scaling wins its contrast and shortens the tails in both; the hypothesis
about the jackknife bias fails in sector 12.

[Frame halves predictions](PREDICTIONS-after-gap-frame-halves.md) ask whether that scatter is reproduced by disjoint
cadences of the same bins, with a level test and column moves, before [after_gap_frame_halves.py](after_gap_frame_halves.py)
reads a tile. [Frame halves results](after-gap-frame-halves-results.md): 89 to 95 percent of the variance in a half bin
comes back, local on the detector and growing with the background level. The rest is noise at 1.5 to 35 times the formal
variance. Equal pixel weights keep the pattern on the far field and field 2, so the GLS weights are not its main source there. A pixel
response error, a star model residual and a background shape up to about 12 pixels wide stay unparted.

[Second sector predictions](PREDICTIONS-after-gap-second-sector.md) ask whether that pattern stays on the same pixels under other stars, before
[after_gap_second_sector.py](after_gap_second_sector.py) reads a tile. [Second sector results](after-gap-second-sector-results.md): in sector 67 a part
of it returns, against the prediction, with correlations of 0.20 and 0.35 on two squares; exploratory, that part is as narrow as single pixels and holds 0.05
to 0.10 and 0.18 to 0.27 of the variance of sector 59.

[Plant predictions](PREDICTIONS-plant-before-subtraction.md) put a source into the frames before
[plant_before_subtraction.py](plant_before_subtraction.py) fits the stars. [Plant results](plant-before-subtraction-results.md): the star model takes 1.2 to
1.3 percent at the median and up to a third on tracks that cross the wings of a bright star, and scaling the bin errors still ties with dropping bins. A first run failed its
control because one cutout began a column away.

[Gap variance](gls-gap-results.md) scores the four-sample rule and the 0.1 floor against PREDICTIONS-gap-variance.md: the ED138 gap bin leaves its track, and small-sample variances do not explain the understated formal error (GV-3 fails).

[Sector 19 blind search, stage 1](blind-s19-results.md) scores the frozen robust shift-and-stack against PREDICTIONS-blind-s19.md: 2010 WD81 ranks first among 771 forward peaks at 0.22 px from its JPL track, injections at 2x are recovered 16 of 16 times, and no other peak clears the reversed null.

[Cayley-Dickson bridges](cd-bridge-results.md) records each Cayley-Dickson structure as a detector input: the sign tables reduce to the Walsh family, the tree stack is not worth building, and box kites, sand mandalas and A_5 have no entry point.

[Sector 19 blind search, stage 2](blind-s19-ccd-results.md) scores the whole of camera 1 CCD 4 against PREDICTIONS-blind-s19-ccd.md and PREDICTIONS-blind-s19-ccd-flux.md: no new object; 2003 VS2 and 2010 WD81 clear the reversed null, Chaos sits below it, and the flux-calibrated injections recover 95, 54 and 0 percent at 2, 1 and 0.5 times 1.43 e/s.

[Sector 19 blind search, stage 3](blind-s19-ccd-stage3-results.md) reruns the CCD with 30 temporal modes removed and an empirical random-path null (R3 = 7.013): the blind grid recovers Chaos, as a regression, beside VS2 and WD81 (WD81 at 10.77, Han et al.'s 10.1), the flux injections recover 100, 60 and 56 percent, a crossed flux-by-distance grid shows 1x completeness falling from 94 percent at 33 au to 44 percent at 80 au, and one uncatalogued peak at 7.078 stays a candidate below the discovery standard ([vetting probe](blind_s19_ccd_vet.py)).

[V4 on CCD 4](blind-s19-ccd4-v4-results.md) runs the V4 background over camera 1 CCD 4 against [its prediction record](PREDICTIONS-blind-s19-ccd4-v4.md): threshold 7.268, the three bodies V2k30 finds (84922, 2010 WD81, Chaos) and no other peak above it, which lets the known-body gate read blind finds for all 18 scored usable bodies of both CCDs; completeness by injection is unmeasured there.

[Background variants on CCD 3](blind-s19-ccd3-variants-results.md) scores four stage 3 backgrounds on camera 1 CCD 3 against [their prediction record](PREDICTIONS-blind-s19-ccd3-variants.md): V4, V4k3 and V4k10 each recover 18 to 23 more of 192 grid tracks than V2k30, within the V4 family the forced amplitude of an 80 au copy over a 33 au copy falls from 1.016 to 0.844 as temporal modes rise from 0 to 10, the CCD 4 shape cut does not transfer, and one uncatalogued peak at core 5,7 stays a candidate ([shape probe](blind_s19_ccd3_shape.py)).

[Vetting of the CCD 3 peak at core 5,7](PREDICTIONS-blind-s19-ccd3-candidate-vetting.md) fixes the catalogued-body, segment, stationary-source and off-track checks of that peak before the run of [its probe](blind_s19_ccd3_vet.py); [the results](blind-s19-ccd3-candidate-vetting-results.md) find no catalogued body, stationary source or off-track structure behind it, while the segment rule passes 59 of 64 null maxima and so carries no weight.

[The empirical null at the CCD 3 core 5,7 peak](PREDICTIONS-blind-s19-ccd3-null-scale.md) fixes, before [its probe](blind_s19_ccd3_null_scale.py) runs, whether the peak's snr excess over R survives fresh and larger random-track draws of the null scale at that pixel and at the three largest reversed peaks; [the results](blind-s19-ccd3-null-scale-results.md) find the scale stable to under 2 percent and the excess intact, since core 5,7 carries a lower null scale than the cores that set R.

[The CCD 3 core 5,7 peak in sectors 59 and 73](PREDICTIONS-blind-s19-ccd3-cross-sector.md) fixes, before any pixel of those regions is fetched, the orbit family's footprint ([census](blind-s19-ccd3/cross-sector/family-census.tsv)), a joint two-sector statistic with an offset-track null, injections one at a time, and the noise prediction with its discovery standard. [Its results](blind-s19-ccd3-cross-sector-results.md) score the peak as noise (J = 4.514, p = 0.985 against 1,000 null realizations over 79.6 million members) and fail both power predictions: injections recover 0, 0 and 1 of 16 at p 0.01 for 0.45, 0.68 and 0.91 e/s (J-1 needs 12 at 0.68 e/s) and 0 of 16 at p 0.001 at 0.91 e/s (J-3 needs 12), so the record bounds nothing at or below 0.91 e/s; the [evidence](blind-s19-ccd3/cross-sector/narrow/) holds the score, null maxima and injections.

[The CCD 3 core 5,7 peak in ground-based ZTF images](PREDICTIONS-blind-s19-ccd3-ztf-stack.md) fixes, before any ZTF pixel is fetched, a stack of difference images along the peak's track with [its code](blind_s19_ccd3_ztf_stack.py), nulls, injections, a control and a discovery standard; [the results](blind-s19-ccd3-ztf-stack-results.md) refute the noise prediction and [identify](blind_s19_ccd3_ztf_identity.py) the peak as the trans-Neptunian object 2018 PO175 (V 22.0, 39.4 au).

[2018 PO175 in Pan-STARRS1 images of 2010 to 2015](PREDICTIONS-po175-ps1-stack.md) fixes, before any Pan-STARRS1 pixel is fetched, a stack along the body's JPL track with [its code](po175_ps1_stack.py), a null, injections and a control; [the results](po175-ps1-stack-results.md) find the body at its predicted place (S 24.0 against 5.8 in 48 null cells), so a telescope independent of ZTF holds it three to eight years before the first observation its orbit uses.

[The CCD 4 core 0,7 peak in ground-based ZTF images](PREDICTIONS-blind-s19-ccd4-ztf-stack.md) fixes, before any ZTF pixel of its field is fetched, the same stack for the candidate at raw (117, 1901), with [the same code](blind_s19_ccd3_ztf_stack.py), its own seed and its own brightness and noise predictions. [Results](blind-s19-ccd4-ztf-stack-results.md): the peak is a moving body at 34.4 au, S 12.86 against 9.02 for the largest null cell; no list read holds it, and it rests on one season.

[The seasons beside it](PREDICTIONS-blind-s19-ccd4-seasons.md) and [Pan-STARRS1 images of 2010 to 2014](PREDICTIONS-blind-s19-ccd4-ps1.md) test that body with [an orbit sampler](blind_s19_ccd4_seasons.py) and [a stack along its orbits](blind_s19_ccd4_ps1_stack.py), each predicted before its pixels were fetched. [Results](blind-s19-ccd4-seasons-results.md): both confirm it (S 24.66 against 5.05 and 19.82 against 5.58), [an integration beside the giant planets](blind_s19_ccd4_resonance.py) holds all 60 orbits of one narrow sample in Neptune's 3:2 resonance for 10 million years, and [stars of the same cutouts](ps1_star_calibration.py) bring the two surveys' brightness into agreement.

[Its place in each season from 2021 to 2025](PREDICTIONS-blind-s19-ccd4-astrometry.md) is predicted before any image of those seasons is fetched, with [its code](blind_s19_ccd4_astrometry.py). [Results](blind-s19-ccd4-astrometry-results.md): the body stands in all five (S 9.9 to 15.7 against null maxima of 3.7 to 5.0) one orbit fits eight seasons, by two codes, and all 200 orbits drawn from it stay in the 3:2 resonance for 10 million years; two of seven tests, on the filters read apart and on the Pan-STARRS1 places, fail as written.

[The body on single nights](PREDICTIONS-blind-s19-ccd4-nights.md) is predicted before its place on any night is read, with [its code](blind_s19_ccd4_nights.py). [Results](blind-s19-ccd4-nights-results.md): three of six nights exceed their null cells where five were predicted; over all 571 ZTF nights the orbit reads S 39.3 against 2.2 for the largest of 80 moved orbits, and 136 nights show it moving.

[The body in SDSS images of 2005](PREDICTIONS-blind-s19-ccd4-sdss.md) and [one orbit from every image](PREDICTIONS-blind-s19-ccd4-joint-orbit.md) are predicted before each reading, with [their](blind_s19_ccd4_sdss.py) [code](blind_s19_ccd4_joint_orbit.py). [Results](blind-s19-ccd4-sdss-results.md): S 8.73 at the predicted place against 3.81 in 51 null places; a = 39.387 +- 0.002 au from 1,374 images; no satellite, probe or debris fits the distance, motion and brightness.

[The CCD 4 core 6,7 peak near 80 au in ground-based ZTF images](PREDICTIONS-blind-s19-ccd4-far-ztf-stack.md) fixes the same ZTF stack for the peak at raw (1629, 1859), before any image of its field is fetched. [Its results](blind-s19-ccd4-far-ztf-stack-results.md) read noise on both tracks the peak has, with 63 and 64 of 64 planted bodies recovered at r = 21.8.

[The whole 3 sigma region of (2015 AB309) in ZTF images](PREDICTIONS-ab309-ztf-region.md) fixes, before any value of the region outside the box already read exists, a family of 922,317 tracks over the orbit covariance, two control bars, injections and a read armed once by [its rules](ab309-ztf-region/rules.md); [the results](ab309-ztf-region-results.md) find one track above the controls, the known hit (16.64 on the member of the cataloged orbit, 4.90 left after its veto), where injected sources of r 21.6 to 23.1 are recovered at 0.99. [Its code](ab309_ztf_region.py) replays the read from the fetched cutouts (`replay --arm-region --check`), and [its test](../../../tests/test_tess_ab309_ztf_region.py) holds each mechanism on synthetic frames.

[The same body in Pan-STARRS exposures of 2010 to 2013](PREDICTIONS-ab309-ps1-warps.md) asks whether the ZTF source is the published body: the two orbits part by 87 arcsec in 2010. [The results](ab309-ps1-warps-results.md) read 9.95 on the ZTF orbit against a control bar of 5.08, and stay above it with any one night left out. [Where the images come from](IMAGE-SOURCES.md) lists the archives, which of them need an account, and the tools, with measured times.

[The same body in single Subaru exposures of 2016](PREDICTIONS-ab309-hsc-frames.md) asks whether one frame shows it, and on which of two orbits 12 arcsec apart. [The results](ab309-hsc-frames-results.md) show it in all 21 exposures that hold its place, by fits made after the registered read within 0.1 arcsec of the ZTF orbit, and nothing at the catalogued place. Two of six predictions of that read fail where a bright star is masked. One orbit holds the published places and these, and predicts each exposure of either month from the other month within 0.09 arcsec.

[The same body in seven later ZTF seasons](PREDICTIONS-ab309-ztf-seasons.md) asks an orbit of data before 2020 for a place a season. [The results](ab309-ztf-seasons-results.md) show a body at each of the seven, and the orbit through all of them is locked to Neptune as Pluto is.

[findings.tsv](findings.tsv) lists what the records here found: one line a finding, with its record, line, status, decisive numbers and what it leaves open. A new results record adds its lines; `tests/test_tess_findings_ledger.py` fails without them, and when a number of a line does not stand within three lines of the place it names.

[The same peak at any distance the sector 19 arc allows](PREDICTIONS-blind-s19-ccd3-cross-sector-wide.md) replaces the search grid's distance band and bound-orbit cut with a family the sector 19 track admits (15 to 80 au, up to twice the escape speed, within 1 px of the peak's track), read from full-width row strips of the calibrated images through [tess_ffi_strips.py](tess_ffi_strips.py), which takes two HTTP range reads per frame from the public archive.

[The wide family's pattern-class census](PREDICTIONS-blind-s19-ccd3-wide-pattern-census.md) bounds, before any wide score, the gain of a pattern-stack scorer over gathers by the member-weighted class size K_w, estimated by [a lattice sample](blind_s19_ccd3_pattern_census.py) calibrated on the narrow family; [the results](blind-s19-ccd3-wide-pattern-census-results.md) bound the gain of any mix of per-pattern images and gathers at 8.3 (the upper end of its interval) while the merged scorer's terms outside the gather already exceed what a 7-day score on slabs 1 to 5 allows (corrected from a needed gain of 125), so the wide record returns to the owner before any score. [The fused scorer timing units](blind-s19-ccd3-wide-fused-scorer.md) replace the merged scorer with CUDA kernels for the bin sum and the track geometry, reproduce the retained narrow null within 2.6e-6, and project the wide score at the census member count past the 7-day line, with host box splitting and per-member geometry as the binding terms; the owner closed the wide record at the narrow null on 2026-12-23. [The member count](blind-s19-ccd3-wide-member-count-results.md) settles why the continuum sizing undercounts wide slabs 1 to 4 by 2.1 to 3.45 times: two lattice axes span under two planes there, the lattice keeps their center plane alone, and the plane-by-plane count reproduces the census on every slab. [The cost decomposition](blind-s19-ccd3-wide-decomposition.md) (proposed) splits that projection into its irreducible computations and names eight candidate cuts, each with its falsifier.

[The outer grid, radial sheets, slab 6 model and trailed kernel](PREDICTIONS-roadmap-r01-r05.md) register four roadmap items on synthetic inputs; [the results](roadmap-r01-r05-results.md) hold two predictions and reject two, the gain of five radial sheets at 12 au (0.076 against 0.08) and the trailed kernel's gain at 4 px (0.135 against 0.25).

[The cross-sector scorer](blind_s19_ccd3_cross_score.py) builds the narrow and wide orbit families of those two records (`family`), times one null realization (`null-timing`), and holds the commands the scoring run uses (`null`, `inject`, `score`: the leave-one-out standardized joint statistic over members tested in both sectors, the exclusion of carrying offset pairs, the shape rule); [its test](../../../tests/test_tess_blind_s19_ccd3_cross_score.py) checks it on a synthetic world, and a seed enters only as `--seed=qrng:<draw>#<index>`.

[The cross-survey stack](cross-survey-stack/RESULT.md) ([prediction](cross-survey-stack/PREDICTION.md), [probe](cross-survey-stack/cross_survey_stack.py)) combines the shift-and-stack sums of several surveys along one orbit into a joint z, a flux, a chi-square consistency Q = sum z_s^2 - z_J^2 and a Bayes factor: on a two-survey synthetic world the six registered predictions hold on a reused and on a fresh seed, and the three of the amendment on the matched level and the all-pairings value hold on the fresh one, with a source in one survey alone raising Q above its 0.99 line in 95 percent of draws against 0.5 percent for a common source; applied to known fluxes of 2015 AB309 it gives 0.29 +- 0.07 e/s, an error dominated by the 0.3 mag flux-scale systematic of the ZTF value, and Q = 2.6 on 3 degrees of freedom, so the sector 43 excess is no significant inconsistency.

[Candidate follow-up](blind-s19-candidate-null-structure-results.md) tests the stage 3 candidate at raw (117, 1901): the reversed cube holds 19 peaks at or above 5 within 64 px of it against 28.7 expected (p = 0.98), so no static structure raises the neighborhood ([prediction](PREDICTIONS-blind-s19-candidate-null-structure.md)), and [blind_s19_candidate_family.py](blind_s19_candidate_family.py) propagates its two-body orbit family to the later sectors that revisit its sky. A [point-source shape test](blind-s19-shape-test-results.md) ([prediction](PREDICTIONS-blind-s19-shape-test.md)) separates the reversed null maxima from score-matched injections (ROC area 0.77 against a 0.75 bar) through a null tail wider than the ePSF, and calls the candidate point-like at a likelihood ratio of about 1.9. The family lands on sector 59 camera 1 CCD 4 for all 243 members and splits across CCDs 3 and 4 in sector 73 ([census](blind-s19-candidate/family-census.tsv)); the [cross-sector prediction](PREDICTIONS-blind-s19-candidate-cross-sector.md) fixes the sector 59 search and the sector 73 follow-up before any pixel is fetched.

[Cross-sector results](blind-s19-candidate-cross-sector-results.md) search the candidate's 1.9-million-member orbit family in sector 59 and follow the peaks into sector 73: 0.72 e/s injections clear R59 in 11 of 16 against the 12 X-1 requires, so the result bounds rather than tests the candidate; no sector 73 member track reaches a single-track p below 0.040, the registered p73 standard could fail on one peak at most, and the follow-up confirms 4 of 16 tracks at 0.72 e/s; the [evidence](blind-s19-candidate/cross-sector/) holds the peaks, injections, follow-ups and digests.

The [sector 20 prediction](PREDICTIONS-blind-s19-cam3-ccd2-cross-sector.md) fixes the read of a second peak, the forward maximum of camera 3 CCD 2 at raw (213, 1966) and 77.8 au, before any sector 20 pixel is requested: a family that keeps the peak's sky rate against TESS at every bound distance (67.3 to 89.7 au) and so stays one bundle of tracks, one TESScut cutout of 126 by 77 pixels on camera 3 CCD 4, a forced read of the bundle ranked among the same statistic at every integer offset up to 24 px, forward and time reversed, injections one track at a time, and the outcomes unread, structure, survives and not seen. A [rehearsal on sector 19 pixels](blind-s19-cam3-ccd2/sector20-rehearsal/README.md) sets its power prediction: a bundle shaped like sector 20 recovers 41 of 48 injections at 0.50 e/s and 28 of 48 at 0.40 e/s. The [sector 20 results](blind-s19-cam3-ccd2-cross-sector-results.md) read the one cutout: the peak is not seen (rank p 0.24 forward, 0.35 reversed, among 1,312 places), the cutout recovers 12, 10 and 5 of 16 injections at 0.50, 0.40 and 0.26 e/s at the registered places, and on 48 orbits drawn from the family the rule's three in four is passed at 0.70 e/s, at 0.60 by the bare count alone, and not at 0.50; two exploratory controls at the family's own place exclude no flux read. A [masked read](blind-s19-cam3-ccd2-sector20-masked-results.md) of the same cutout, with 939 pixels masked (232 above 1,000 e/s, grown by 2 px), holds its four predictions by their written rules: the peak is not seen (rank p 0.136 forward, 0.048 reversed, threshold 0.005), and test places clear of masked pixels recover 7, 13 and 15 of 16 injections at 0.26, 0.40 and 0.50 e/s, so the cutout does not test 0.26 e/s; the mask changes the whole score map (correlation 0.14 with the unmasked map). [Between the members](blind-s19-cross-between-results.md) of the stand-in grids the read finds as many injected bodies as on them, 183 and 183 of 240, and the midpoint rank stays inside its predicted range in both time directions ([prediction](PREDICTIONS-blind-s19-cross-between.md)). [At the gaps of the real family](blind-s19-cross-gaps-results.md) a body between members loses nothing in the sum over bodies either, the 34 loosest of 3,000 orbits (0.51 to 1.05 px) included, and the read finds 31, 39 and 45 of 48 such bodies at 0.50, 0.60 and 0.70 e/s ([prediction](PREDICTIONS-blind-s19-cross-gaps.md)). The [ZTF stack of that peak](PREDICTIONS-blind-s19-cam3-ccd2-ztf-stack.md) reads noise ([results](blind-s19-cam3-ccd2-ztf-stack-results.md)); it recovers planted bodies of r 21.4 and few of r 21.8, so the peak stays undecided.

The [saturated-column rehearsal](PREDICTIONS-offset-rehearsal.md) separates the original placement rule from an exploratory joint assignment. The [review brief](../../archive/reviews/tess-distance-profile/brief.md) and [reconciliation](../../archive/reviews/tess-distance-profile/reconciliation.md) cover retained trajectories, mask checks and placement collisions.

[A ZTF stack as the second stage](DESIGN-ztf-second-stage.md) is a design that fetches and scores nothing: with N TESS places under their bar and a per-place false-pass chance p, the independent part of the false joint detections is N p; one place's rank bar gives p at most 1 / 81, a rank bar pooled over places after standardizing reaches 0.05 / N with 20 or more null cells a place if standardized places are alike, a fitted tail is an extrapolation that sets no bar alone, a depth predictor from image metadata lands within 0.1 mag of the measured half-recovery on two places and misses by 1.1 mag where one night holds most images, and five checks on retained data precede a request for images. [Four of them have run and one waits on a color](ztf-second-stage-results.md): two fitted tails stand at p = 0.01 over 573 null cells of one place, one season reaches r 21.8 at 99 of 119 places by the predictor, standardized null cells of three places are not told apart, a pool must leave each cell out of its own scale, 24 cells a place do not hold a bar steady to 10 percent, the shell score lists 119 forward against 156 reversed places at 6.0, the depth predictor needs a cap on a night, and at the two stacked places cutouts of one size cost more than whole quadrants. The stacks of the 97 new places in reach, [predicted](PREDICTIONS-ztf-second-stage-places.md) before one was searched, let no target of the 93 readable places pass: the highest lies 3.40 sd over its place's null cells, where the bar is 6.58. The depth from metadata, by which the 99 places count as in reach, agrees with injections at 5 of 9 places where 7 were predicted, and is withdrawn as a statement on one place. [Bodies planted on the targets' own sky](ztf-second-stage/SKY.md) ([predictions](PREDICTIONS-ztf-second-stage-sky.md), [reader](ztf_second_stage_sky.py)) at 14 places, the five with the widest nulls among them, pass as often as those beside it: 0.92 to 1.00 at r 21.4 and 0 to 1 at r 21.8 by place.

[Forward against reversed maxima](PREDICTIONS-forward-reverse-asymmetry.md) predicts, before reading the per-core values, that the forward and time-reversed per-core maxima of the CCD 4 stage 3 and CCD 3 V2k30 passes differ by chance: 24 to 40 of 64 cores with the forward maximum higher.

[Prior search methods](prior-search-methods.md) reads six papers and four packages against the search: the segment agreement test and edge veto of Han et al. (2026), a low-rank scattered-light model, a trajectory metric that sets grid spacing, a catalog search in stages, an efficiency function in the form survey simulators read, and Lambert linking, each as a proposed use with its refuting test.

[Propagator models](propagator-models/RESULT.md) compares six hand-written two-body solvers and the two frame models with an n-body path: the solvers agree to 1e-9 pixel; a heliocentric orbit carried from sector 19 to 73 misses by 2.2 to 2.5 pixels at 36.3 au; the narrow cross-sector families absorb that to a median of 0.02 to 0.03 pixel and below 0.5 pixel in an even sample of their boxes, and miss by up to 2.78 (CCD 4) and 2.31 (CCD 3) pixels an orbit that falls inward at the escape limit on the near, eastward edge ([prediction](propagator-models/PREDICTIONS.md)).

[Injections with a moving Sun](injections-moving-sun/RESULT.md) plants bodies on n-body paths in both cross-sector searches: on CCD 3 the family follows them to 0.34 pixel and the joint score does not drop; on CCD 4 the retained sector 73 follow-up cannot tell, and one that [ranks the best member](injections-moving-sun/PREDICTIONS-best-member.md) bounds the loss at 1.0 e/s, for bodies spread evenly over the family, to 12.5 percent on chip 3 (95 percent limit) and 3.3 percent on chip 4 (97.5); an orbit at the edge of each box has no member near it ([prediction](injections-moving-sun/PREDICTIONS.md)).

[Propagator throughput](propagator-throughput/RESULT.md) times the orbit solver as an isolated kernel, idle and busy: constants in place of divisions gain 1.8 times a thread, and with the vector unit and the loop order 7.5 in all, and single precision on a card errs by 0.001 pixel. The production searches were not profiled ([prediction](propagator-throughput/PREDICTIONS.md)).

[Detection budget](detection-budget.md) decomposes the robust track score into signal, ceiling, null width and threshold: per-pixel residuals keep a lag-one correlation of 0.6, which widens the null by 2.2 to 2.5, and Han et al. (2026) reach local S/N 10.1 on 2010 WD81 in the same CCD with a spatial background and an empirical normalization.

The [registration census](registration-support.md) gives the check-star
ceilings for all five fields. The [review](../../archive/reviews/tess-calibration/record.md)
separates the replay from the prospective calibration.

The [historical control verdict](pilot-verdict.md) scores the recovered
forecasts against the retained pilot report. The [field selection review](../../archive/reviews/field-selection/record.md)
separates the null and injection checks from the recovery decision.

[Fast-mover trailing table](fast-movers/trailing-table.tsv) ([probe](fast_mover_trailing.py)) tabulates, for 2 to 30 au at opposition and quadrature, the apparent rate, trail length in pixels per 30 min and 3 h cadence, the S/N a point or trail-matched kernel keeps, and the 25-day track curvature; [PREDICTIONS-fast-movers-s19.md](PREDICTIONS-fast-movers-s19.md) fixes a fast-mover search of sector 19 camera 1 CCD 4 from it before any run: beyond 15 au a 3 h bin keeps at least 0.88 of the S/N, and the cut-out margins of [margins.tsv](fast-movers/margins.tsv) ([probe](fast_mover_margins.py)), the largest shift any velocity-grid track reaches from its core center, run from 104 columns and 24 rows at 30 au to 432 and 152 at 9 au; at 30 au the rim tracks reach 97.7 columns against stage 3's 80.

[The Cayley-Dickson shuffle null](cd-shuffle-null/README.md) builds null realizations of the search from the Cayley-Dickson sign table (the reversed pass is its unsigned top unit at 2^k bins), with exact checks of the sign table and of the sedenion zero-divisor two-term combinations, and a pilot that compares its core maxima with the reversed pass on CCD 3 V4.

[The joint fit](joint-fit/RESULT.md) ([prediction](joint-fit/PREDICTION.md), [probe](joint-fit/joint_fit.py)) searches 110 to 440 au with an unknown constant per pixel and one time covariance per core in place of the V4 background: on twelve fresh cores of CCD 3, with a catalog star mask, it recovers 200, 199 and 198 of 288 moving bodies at 150, 250 and 400 au above the reversed maximum of their core against 141, 109 and 43 for V4 (174, 177 and 175 against 130, 92 and 32 above the larger of the forward and reversed maxima, since the forward ones run higher); two of its five predictions failed, the ratio at 150 au (1.42, above the predicted 1.25) and the median ratio of reversed maxima (1.122, above 1.12); in seven cores the largest forward and reversed peaks coincide, which marks a fixed source, and [their light curves](joint-fit/maxima-vetted.tsv) show a strongly variable pixel in five, among them a listed dwarf nova that brightens for a week.

[The track noise scale](track-scale/RESULT.md) ([prediction](track-scale/PREDICTION.md), [probe](track-scale/track_scale.py)) measures the spread of the V4 score against the length of the trial track: slow tracks add up correlated noise, and one curve in the length brings the four shell thresholds of CCD 3 from a spread of 1.185 to 1.031, which gains 1.084 in the median margin over a single threshold and nothing (1.008, below the line of 1.01) over the shell thresholds in use.

[The half-pixel test](half-pixel/RESULT.md) ([prediction](half-pixel/PREDICTION.md), [probe](half-pixel/half_pixel_forced.py)) compares matched-filter phases at half pixels with whole pixels on 128 injected tracks: the injected score rises by 1.088, the registered ratio is 0.970 with an error of 0.118, below the falsifier at 1.03, so the predicted gain fails on these tracks; the gain of a full search stays undecided.

[Whole-detector spatial phase controls](background-box-size/spatial-phase.md) test residual tails, time covariance and orbit-gap support on three sector 19 detectors.

[The box size of the background median](background-box-size/RESULT.md) ([predictions](background-box-size/PREDICTION.md), [probe](background-box-size/background_box_size.py)) measures the V4 box median at 15, 11, 9, 7 and 5 pixels on CCD 3 with 256 faint injected tracks through the blind search: a smaller box raises the injected scores by 4 to 8 percent and the reversed-pass null by 2 to 5 percent, so boxes of 11, 9 and 7 pixels recover 169, 176 and 188 against 159 at their own thresholds and 161, 168 and 169 at a threshold scaled with the null; 7 pixels raises three new forward peaks that stay open. The engine names the sizes 5 to 13 as variants V4b5 to V4b13 (15 is V4) and keeps its default. [Fixed-track reads](background-box-size/fixed_track_reads.py) of 639 peak tracks under 15 and 7 pixels follow: the ratio of the two fluxes spans 0.708 to 1.179 over the injections and passes 78 percent of the reversed peaks, so it is not adopted as a veto; a box median with a central hole restores the flux and loses 0.4 and 3.3 percent of snr through a wider null; bins with a masked pixel within reach of the filter carry at most 13 percent of the score of the three new peaks (from 32 percent of the bins) and 66 percent of that of the reversed maximum (from 64 percent of its bins); the distances from 77.8 au hold 4 percent of the trial tracks and 64 percent of the largest reversed peaks, and the null spread of their tracks reads 12 to 18 percent over the search's own null; a cut on the weight ratio, chosen after the data, awaits its run on CCD 4.

[Forced reads at the sector 19 candidates of Rice and Laughlin 2020](rice-laughlin-2020/RESULT.md) ([predictions](rice-laughlin-2020/PREDICTION.md), [probe](rice-laughlin-2020/rice_laughlin_forced.py)) score the eleven published places on their own 84 px cutouts against translated and reversed controls and injected sources of the published flux, on bound tracks at the published distance and on straight tracks about the published shift: the places rank like their controls (two-sided p 0.82 and 0.70), neither read confirms one, and each calls five contradicted and six undecided on the tracks it reads.

[Search limits inventory](search-limits-inventory.md) lists 23 built-in limits of the sector 19 search stack with value, code line, physical meaning, excluded body classes, kind and cheapest lift, and counts the catalogued bodies of the retained sb_ident answers against the trial grid ([census script](search-limits/known_bodies_by_limit.py), [bodies](search-limits/known-bodies-by-limit.tsv), [counts](search-limits/known-bodies-by-limit-counts.tsv)): 27 of the 11,791 on-science bodies of CCD 3 and CCD 4 lie inside the grid and 4 are recovered, 9,545 lack a straight zero-radial-velocity track at their own distance and 2,219 fit one below the 30 au floor; [grid-cost.tsv](search-limits/grid-cost.tsv) prices other floors, ceilings and escape disks, and the record closes with a proposed goal of seven phases ordered by cost.

[The floor-edge audit](PREDICTIONS-floor-edge-audit.md) ([probe](floor_edge_audit.py), [counts](floor-edge-audit/counts.tsv), [results](floor-edge-audit-results.md)) tests, on the retained peak tables alone, whether moving bodies just inside the 30 au distance floor raise the forward snr peaks of the 30 and 33 au shell over the time-reversed passes, against shells 2 to 4 as the control; it finds no such excess on CCD 3 (four variants) or CCD 4.

[In-grid forced scores](PREDICTIONS-in-grid-forced-scores.md) ([scorer](in_grid_forced_scores.py), [scores](in-grid-forced-scores/forced-scores.tsv), [results](in-grid-forced-scores-results.md)) force-score the 27 catalogued bodies inside the trial grid through the stage 3 statistic against 1,000 exact-pattern null positions each: the retained peak replays of the four recovered bodies match their tables (FS-1 holds), one body differs by 0.643 between its exact track and nearest trial (FS-2 fails at 0.5), all 23 unrecovered bodies score below R (FS-3 holds), and two of three deep bodies hold their depth range at p at or below 0.01 with 757460 inconclusive at p 0.024 (FS-4).

[The known-body gate](known-body-gate/RESULT.md) ([predictions](known-body-gate/PREDICTIONS.md), [verdict](../../../gororoba_quantum/tess/known_body_gate.py), [scores](known_body_scores.py), [bodies](known-body-gate/bodies.tsv)) scores the catalogued bodies of CCDs 3 and 4 on their tracks before and after a change and answers better, worse or undecided, with the lost bodies and backward tracks as controls, and takes a [second verdict](known-body-gate/RESULT.md#second-verdict-from-the-asteroid-set) on fast bodies from two tables of asteroid scores; [the factors of a score](known-body-gate/score-factors.tsv) split the score of an injected body into a white-noise bound, coverage, variance, kept signal, clip and null width in sectors 19, 59 and 73, and [break_even.py](known-body-gate/break_even.py) gives the family size above which further sectors cost depth.

[The two-sector linker](sector-linking/RESULT.md) ([predictions](sector-linking/PREDICTIONS.md), [solver](../../../gororoba_quantum/tess/sector_link.py), [control](sector_link_control.py)) joins two detections by Lambert's problem and judges them by their motions: all pairs of 38 catalogued bodies over three and four years and 97 percent over 27 days at the published scatter, with 16 to 25 chance links in 62,500 pairs of false peaks; a first run read 91 percent through a fault of the solver. Its Lambert step [gives the orbits of ADAM Core](sector-linking/RESULT-lambert.md) on all 38 bodies and the same links on two samples; at the limits of the search the two differ by more than predicted on some orbits, mostly over 27 days, and an integration sides with the linker.

[The blind search of sector 45](sector-45/RESULT.md) ([predictions](PREDICTIONS-second-sector-search.md), [depth check](sector-45/DEPTH.md)) finds 84922 (2003 VS2), 19521 Chaos and 470443 (2007 XV50) again above every reversed peak, 710 days after sector 19, and the linker joins each to itself; two reversed lists link 8 of 125,000 pairs by chance. Nine of ten predictions hold. The tenth fails: the highest false peaks of the 20 highest cores are not shown to lie nearer bright stars than grid places do (p 0.25), though longer lists do. [One forward peak above the threshold and one linked pair](sector-45/leads.txt) have no catalogued body; chance expects 0.16 to 0.36 and a few of them, and neither is a detection. [A ZTF stack along the orbits that join the pair](ztf-linked-pair/RESULT.md) ([predictions](PREDICTIONS-ztf-linked-pair-wide.md)) finds no source and recovers 62 of 64 planted bodies of r 21.8 and 59 of 64 of r 22.2. [The places in sector 19 that one peak of sector 45 allows](one-sector-set/RESULT.md) ([predictions](PREDICTIONS-one-sector-set.md)) hold no unusual partner of the peak above the threshold, which stays a lead, though a star beside its path may give a part of its signal. 2003 UP292 misses its own link since the linker keeps one motion of a peak whose score is flat over 3 arcsec a day, and one planted faint pair in five loses as much score; [the two score surfaces](PREDICTIONS-moving-bodies.md) together give 27.5 au against 27.9 at JPL.

[A linker on score surfaces](surface-link/RESULT.md) ([predictions](PREDICTIONS-surface-link.md), [reader](surface_link_read.py)) adds the two squared scores along one orbit through both places. At 42 chance links of 750,000 pairs it keeps 0.867 of the faint planted pairs where the linker of motions keeps 0.810, links 2003 UP292, and refuses Chaos and 0.15 more of the bright pairs. A joint bar, a chi-square under 3 or a loss of at most 6.88, keeps 0.870 and 0.960 and links 54 of 1,000,000 rolled chance pairs against 57; lists with surfaces are read with it. No new pair of detections follows.

[Why the highest reversed peaks are high](reversed-peak-causes/RESULT.md) ([predictions](PREDICTIONS-reversed-peak-causes.md), [reader](reversed_peak_causes.py)) names two causes on three CCDs, and all five predictions hold. The search measures the noise of far trials by that of all trials, which is 1.12 to 1.15 times smaller at the highest far peaks: with a null for each distance shell 14, 18 and 19 of the 192 highest peaks lie beyond 70 au, where 87, 115 and 123 did. R then falls by 0.33 and 0.78 on two CCDs and rises by 0.29 on the third, with the same catalogued bodies found. Stars on the path add to a few peaks in a hundred and to 6 of the 60 highest, where moved stars give 1.4. No default changes.

[The detection efficiency](background-box-size/RESULT-efficiency.md) ([prediction](background-box-size/PREDICTION-efficiency.md), [fit](background-box-size/efficiency.py)) gives the recovered share of three sector 19 CCDs as a logistic in magnitude: half recovery at 20.7 to 21.3 in the TESS band, both ends at or beyond the edge of the injected range, and widths of 0.12 to 0.17 magnitude.

[The short-arc search](short-arc/README.md) ([predictions](short-arc/PREDICTIONS.md)) recovers catalogued asteroids in 3-day stacks of the star-subtracted cubes, with a rule that merges duplicate tracks; every result so far is exploratory.

[The asteroid calibration set](asteroid-calibration/RESULT.md) ([predictions](asteroid-calibration/PREDICTIONS.md), [scorer](asteroid-calibration/asteroid_scores.py), [bodies](asteroid-calibration/asteroid-scores.tsv), [forced flux](../../../gororoba_quantum/tess/forced_track.py)) scores 4,157 catalogued asteroids of CCD 3 on their JPL Horizons tracks in an exploratory, post hoc run: the flux scale is 0.760 raw and 0.756 star-subtracted, and the paired z ratio of the two image sets has a standard error of 0.70 percent with the bodies of one core left out together.

[Transit ranking experiment](censored-ranking.md) separates survey selection from a phase search.

[Reversible transit scoring](reversible-box.md) counts the logical gates that search a synthetic eight-phase bank and shows why the circuit is no hardware candidate.

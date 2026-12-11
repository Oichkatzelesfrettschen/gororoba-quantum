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

The seed is value 1 of `docs/evidence/anu_qrng/draw-2026-12-10T023335Z.json` (6764): `--seed qrng:docs/evidence/anu_qrng/draw-2026-12-10T023335Z.json#1`. The `reserved` row of `docs/evidence/qrng_seeds/allocations.json` claims the index for `tests/test_tess_tglc_star_model.py`, which asserts the value.

### Thresholds and prediction (recorded before any comparison)

| Array | Threshold |
|---|---|
| fail mask (frames with a non-finite ePSF row) and persistent_bad_pixels | exactly equal |
| Gaia model positions | max abs dx, dy at most 1e-6 pixel |
| tess_flux_ratio | relative difference at most 1e-12 |
| design matrix A, fitted e_psf (fitted frames) | relative L2 difference at most 1e-5 each |
| star-subtracted cube, residual selection (below) | per pixel abs difference / max(abs cube, 1), maximum at most 1e-5 |

Rows added after the first comparison, with their thresholds recorded here before the first run of the extended comparator:

| Array | Threshold |
|---|---|
| fit pixel mask of every frame (pixels excluded from the fit; see below) | exactly equal |
| tess_mag of the model rows | max abs difference at most 1e-12 mag |
| subtracted cube of the reference-failed frames | all NaN in both stacks |
| residual selection | exactly equal in both stacks and nonempty |

The fit pixel mask of each stack is formed from that stack's own `_source_pixel_mask` (persistent mask, saturation with dilation, nonfinite and zero pixels) and its own low-flux expression (`0.8 * np.median(flux[usable])` under NumPy 1 for the reference, `_low_flux_threshold` for the candidate), joined as `fit_psf` joins them; a frame without a usable pixel excludes every pixel. The harness spells the join, so the row checks the helpers' output and leaves `fit_psf`'s own join to the e_psf row. The residual selection is the set of pixels that are finite, below 80000 e-/s and not persistently bad in a fitted frame, evaluated from each stack's own persistent mask on the shared cube; it admits pixels that the saturation dilation and the low-flux cut exclude from the fit, so the subtracted-cube row covers a wider pixel set than the fit used.

Prediction: every row passes, including the added rows (tess_mag differences at or below 1e-15 mag, since tess_flux_ratio agrees at 3e-16 relative). The vendored arithmetic copies tglc 0.8.1 operation for operation, so differences stay at floating-point and LAPACK-build scale (about 1e-12 or below for A, 1e-9 or below for e_psf). The prediction fails if the inputs digest differs between environments (the generator stream changed with NumPy), if the fail masks differ, or if any threshold is exceeded; each is then a finding with the first diverging operation. No threshold changes after the first comparison.

## Synthetic comparison result

Environments (`uv pip freeze`, sorted as printed):

- Reference, CPython 3.11.18, `uv venv --python 3.11` then `uv pip install tglc==0.8.1`: astropy==6.1.7, astropy-iers-data==0.2026.12.7.0.34.41, astroquery==0.4.7, backports-tarfile==1.2.0, beautifulsoup4==4.15.0, certifi==2026.11.20, cffi==2.1.1, charset-normalizer==3.5.3, contourpy==1.3.3, cryptography==51.0.1, cycler==0.12.1, fonttools==4.69.1, html5lib==1.1, idna==3.22, importlib-metadata==10.2.0, importlib-resources==7.1.0, jaraco-classes==3.4.0, jaraco-context==6.1.2, jaraco-functools==4.6.0, jeepney==0.9.0, keyring==25.7.0, kiwisolver==1.5.1, lazy-importer==0.1.0, llvmlite==0.50.0, matplotlib==3.11.2, more-itertools==11.2.1, numba==0.68.1, numpy==1.26.4, oauthlib==4.0.1, packaging==26.4, pandas==3.0.6, pillow==13.0.0, pycparser==3.12, pyerfa==2.0.1.5, pyparsing==3.3.3, python-dateutil==4.0.0, pyvo==1.10.0, pyyaml==6.0.4, requests==2.34.2, scipy==1.17.1, seaborn==0.13.2, secretstorage==3.5.0, six==1.17.0, soupsieve==4.1.4, tglc==0.8.1, threadpoolctl==3.8.0, tqdm==4.70.1, typing-extensions==4.16.0, tzdata==2026.6, urllib3==2.8.0, webencodings==0.6.1, wotan==1.10, zipp==4.1.2.
- Candidate, tests and compare, CPython 3.14.10, `uv venv --python 3.14` then `uv pip install numpy==2.5.4 scipy==1.18.1 "astropy>=8.0,<8.1" pytest==9.2.0` (ruff 0.17.4 and mypy 2.4.1 added for the style checks): ast-serialize==0.13.1, astropy==8.0.3, astropy-iers-data==0.2026.12.7.0.34.41, iniconfig==2.3.1, librt==0.17.0, mypy==2.4.1, mypy-extensions==1.2.0, numpy==2.5.4, packaging==26.4, pathspec==1.1.1, pluggy==1.7.0, pyerfa==2.0.1.5, pygments==2.21.0, pytest==9.2.0, pyyaml==6.0.4, ruff==0.17.4, scipy==1.18.1, typing-extensions==4.16.0.

Commands, run on a compute host from a tree holding the committed files, with `OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4 GOROROBA_WORKERS=4`:

```
SEED=qrng:docs/evidence/anu_qrng/draw-2026-12-10T023335Z.json#1
python3.11-env  scripts/tess_tglc_equivalence.py reference --out ref.npz  --seed $SEED
python3.14-env  scripts/tess_tglc_equivalence.py candidate --out cand.npz --seed $SEED
python3.14-env  scripts/tess_tglc_equivalence.py compare ref.npz cand.npz
```

Run 2 (the committed harness), exit 0, thresholds unchanged:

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

Controls on the verdict tool: `compare ref ref` exits 0; `compare ref bad` exits 1 with 3 failing rows, where `bad` is the candidate with A scaled by 1+1e-4, gaia_x shifted by 1e-5 and one fail flag flipped. The unit tests (8 passed in 4 s; the first run under the host's load took 193 s) run under `-W error`; reversing the sign of the `y` weight of `bilinear` makes `test_interpolation_matches_independent_kernel` fail. `ruff format --check`, `ruff check` and `mypy` (from `gororoba_quantum/`) pass on the touched files.

Scope of the claim: one synthetic cutout of 40 x 40 pixels and 60 frames on one host and one pair of library stacks, with a TAN-SIP WCS and 147 modelled stars. The real sector-39 comparison, a larger Gaia cone and the stock `Source_cut` path with network answers are not run.

## Open decisions

- `requirements.txt` pins `astropy==8.0.3`, so the hosted `tests` check runs `tests/test_tess_tglc_star_model.py` instead of skipping it. The other lock files (`docs/notes/gq-max.lock.txt` and the provider environments) are untouched.
- The QRNG ledger row for index 1 of the draw above is a `reserved` row, since the seed enters through `qrng_seeds.resolve` of a reference string, which the literal scan does not key; the row names the test file because the check parses its path as Python.
- `docs/state/hypercomplex-libraries/libraries.json` is regenerated under the pinned CI venv extended with astropy: astropy and erfa map to the astropy and pyerfa rows, and `tess` and `tglc` stay empty keys because only the reference harness imports the stock packages. The regeneration also refreshed the role text of four rows (httpcore2, httpx2, mcp-types, truststore) from the installed metadata.
- `tess/star_subtract.py::fit_cube` pickles the source (the whole cube) once per worker through `parallel.ordered_map`; a full sector cube needs a memory check before the pilot uses it.

"""TESS ePSF star-model, forced moving-source photometry, blind search, and operator-factorization package.

Architectural layers in `gororoba_quantum/tess`:

1. Shared detector, catalog, ePSF-patch, and temporal-window primitives (`primitives`):
   active science bounds, saturation and bleed-dilation constants, MAD consistency factor,
   Gaia DR3 identifier validation and SHA-256 parity split, oversampled 23x23 ePSF patch
   evaluation, and temporal-window exclusion-tube slicing.
2. Vendored TGLC 0.8.1 ePSF star model (`epsf`, `ffi`, `utills`, `zone_Check`) adapted for
   Python 3.14, NumPy 2, and Astropy 8, plus full-frame / TESScut 3-hour binning (`ffi_field`,
   `field_reader`).
3. Gaia astrometric registration, empirical template injection, forced track photometry, and
   Walsh-Hadamard temporal null diagnostics (`gaia_calibration`, `recovery`, `remote_template`,
   `path_photometry`, `calibration`, `paired`, `dyadic_calibration`, `gls_photometry`).
4. Blind moving-object shift-and-stack search and classical operator factorizations
   (`blind_search`, `operator_factorization`): Huber score images, observer-coupled perspective
   estimates, radial-sheet parallax-gravity demodulation, exact shift-normalized dyadic track-tree
   stacking (`DyadicTrackTree`), and 6-parameter linear inverse-distance plus solar-gravity
   generalized least-squares trajectory fitting (`fit_heliocentric_linear_track`).

Provenance, benchmarks, and quantum hardware bounds:
- `docs/evidence/tess-tglc-star-model/README.md`
- `docs/evidence/tess-tglc-star-model/solar-system-quantum-bounds.md`
"""

# Reconciliation: T3 local review of gororoba-quantum PR 1233 at 1c04033be

Reviewers: codex gpt-6.2-sol high (codex-t3.md, exit 0); agy gemini-4-neon-high (agy-t3.md, exit 5). The exit 5 is a change of the shared repository configuration by another process at 21:29Z, outside the reviewed tree. The reviewed worktree stayed clean at 1c04033be, so the report stands.

Each disposition rests on a source read unless its row names a measurement; the sections "Correction of P3a and R2" and "Parent check at 007e3cdac" record dispositions first settled by a source read and reversed by measurement. Findings that share one source count once.

| # | Finding (source) | Disposition |
|---|---|---|
| F1 | compare() passes a NaN coordinate: max(0, nan) is 0 (codex 1, agy 3) | survives: require equal shapes and finite values per axis before the threshold; x-NaN and y-NaN controls |
| F2 | compare() raises on an empty selection instead of a verdict (codex 1, agy 3) | survives: an empty selection is a FAIL row |
| F3 | tess_mag packed and never compared; failed-frame residuals never checked to stay NaN (agy 3) | survives: compare tess_mag at a recorded threshold and the NaN pattern of failed frames |
| F4 | residual comparison uses a reference-defined selection looser than the fit mask; candidate selection unchecked (codex 5) | survives: compare the fit masks of both stacks exactly and name the residual selection in the README |
| F5 | README memory account omits A, the 4 W queued payload copies and the 4-entry worker cache (codex 2, agy 1) | survives: correct the README account; bound the worker count by memory as a stated pilot step |
| F6 | adapter admits non-square cubes, a size that differs from the cube, and time or quality arrays of another cadence count (codex 3, agy 2) | survives: validate at the adapter boundary, with a test per refusal |
| F7 | WCS inversion: NoConvergence and non-finite pixel coordinates propagate (agy 2) | boundary: the vendored routine keeps stock behavior; the pilot contract records it, with the cheapest test |
| F8 | a typed np.float64 saturation limit or power promotes float32 flux under NEP 50 where NumPy 1 demoted it (codex 4, agy claim 2) | survives: cast the scalar to a floating flux dtype, with a test at 80000 + 1/512 |
| F9 | _low_flux_threshold truncates the threshold for integer flux (codex 4, agy 5) | survives: keep the float32 cast for floating flux only; integer flux compares against the float64 threshold as NumPy 1 did |
| F10 | tests that cannot fail: the threshold test at median 3, the median grid test, proper motion and the cubic TESS magnitude, importorskip under a pinned astropy (codex 6, agy 4) | survives: separating medians (9 and 21), known-coefficient median grid with an outlier, an independent proper-motion and magnitude check, the skip removed |
| F11 | seed: the reserved row keys a literal placed for the scan; the replay rule asks for a named constant imported by name (codex claim 5, agy claim 5) | survives: one named module constant in the harness carries the value as an allocation row, the test imports it, the reserved row and the require line go |
| F12 | quality-flagged frames with finite pixels still fit; subtraction removes the background terms with the star model (codex 7) | boundary: stock behavior kept; the pilot contract records both, with the test that decides each |
| F13 | serial subtraction loop under the repository parallelism rule (codex 7, AGENTS.md line 47) | to check against the rule; fix or record the exemption the rule names |
| F14 | edge numerics: all-False median grid warning, phot_g_mean_mag of -inf, 0/0 flux ratio, 0-frame fit_cube shape, extra_pixel_mask not forwarded (agy 5) | survives: each guarded with a test |
| F15 | README line 37 contradicts the pin; README line 100 misdescribes tess (a local package); docs/PYTHON.md lists astropy under CI tools; README commands set 4 BLAS threads per worker beside the worker guard (agy 6) | survives: documentation fixes |
| F16 | _target_psf_model and the rank-deficient solver path have no coverage (agy 3) | survives: one test each, or a README line naming the gap |
| F17 | an AI provenance reference at docs/README.md line 577 (codex claim 9) | boundary: outside the diff; reported to the owner |

## Second pass at 953bfaff6 (codex-t3-pass2.md exit 0, agy-t3-pass2.md exit 0)

| # | Finding (source) | Disposition |
|---|---|---|
| P1 | an equal-valued uint8 candidate mask passes the Boolean equality and then indexes frames 0 and 1 (codex 1) | survives: require Boolean dtype and the cube's frame and pixel shape for every mask before indexing; the uint8 counterexample as a test |
| P2 | memory formula omits the live serialized argument held during _run_chunk and the transient 4 W (C + M) queue peak (codex 2, agy 2) | survives: README formula with both terms and the 150 x 150, 3600-cadence figure |
| P3a | a typed np.int32 limit of 2**24 + 1 now masks a float32 pixel of 2**24 (codex 3) | refuted as a defect: NumPy 1 value-based casting compared a float32 array against an int32 scalar in float32, so the repair matches stock |
| P3b | a finite limit above the float32 range overflows on the new cast (codex 3, agy 4) | survives: cast to the flux dtype only when the value lies in its finite range, else compare in float64 as NumPy 1 did; test at 1e100 |
| P4 | the F14 flux guard runs after the overflow of 10 ** (-tess_mag / 2.5) it promises to handle; the test suppresses the warning (codex 4) | survives: guard before the power; test without suppression |
| P5 | size=40.5 passes for a 40-pixel side (codex 5) | survives: require an integral size equal to both sides |
| P6 | matching empty fit masks earn a PASS row (codex 6) | survives: bind the fit-mask shape to nonempty frame and pixel dimensions |
| P7 | the e_psf shift is attributed to the reference alone without the candidate 4-thread versus 1-thread comparison; run archives untracked (codex 7, agy 1) | survives: run the candidate at 4 threads against run 3 at 1 thread, or state the attribution as partial; record sha256 of each run archive in the README |
| P8 | README says the threshold is the float32 value for floating flux; it is the flux dtype's value, and Edit 2 still prints the pre-F9 formula (agy 3) | survives: documentation |
| P9 | _rel_l2 divides 0 by 0 on an empty or all-zero reference (agy 4) | survives: explicit FAIL on an empty or zero-norm reference |
| P10 | two fail-before tests separate the trees only under the repository's -W error policy (agy 5) | boundary: that policy is the repository's test configuration; the README names it beside the fail-before counts |

## Third pass at 181bbda9a (codex-t3-pass3.md exit 0; agy-t3-pass3.md exit 5: another process rewrote the shared repository configuration at 22:56Z; the reviewed tree stayed clean at 181bbda9a, so the report stands)

| # | Finding (source) | Disposition |
|---|---|---|
| R1 | float16 A archives: the repaired _rel_l2 divides in Python floats and passes a pair the 953bfaff6 quotient failed (codex 1) | survives: every compared array must carry the reference's dtype (and the harness's own written dtype), checked before any metric; float16 plant as a test |
| R2 | int32 limit of 2**24 + 1 against a float32 pixel (codex 2) | refuted again: the NEP 50 table lists array([1.], float32) + int64(1) as float32 under NumPy 1 and float64 under NumPy 2, so the vendored float32 comparison keeps NumPy 1 |
| R3 | README Edit 6 says a typed integer limit compares in the flux dtype in both NumPy generations (agy 3) | survives: NumPy 1 float32, NumPy 2 float64 under NEP 50; the vendored function keeps NumPy 1 |
| R4 | P4 guard uses a strict > at the rounded float64 cutoff 308.25471555991675, where the power still overflows (codex 3, agy 1) | survives: >= with the cutoff row as a test, no errstate |
| R5 | the README memory bound takes the larger of a steady and a transient figure, and the 4 W queue count does not follow from the executor (codex 4, agy 4) | survives: an additive bound whose copy counts follow from concurrent.futures and multiprocessing source (pending calls share one payload object; one feeder pickles one call at a time; each worker holds a serialized and a deserialized copy, up to three cached cutouts, and the solve buffers), with the measurement named as the authority before a sector run |
| R6 | size=40+0j or True passes the size equality (codex 5, agy 5) | survives: require an integral, non-Boolean size |
| R7 | the P10 sentence names the 1c04033be warning-only tests beside the 953bfaff6 count; 7 of the 20 separate only under -W error (codex 6, agy 2) | survives: name both baselines and the seven tests |
| R8 | a longdouble limit above the float64 range overflows in the new float64 branch (agy 5) | survives: compare in the limit's own dtype when it lies outside the flux dtype range, as NumPy 1 promotion did |
| R9 | the 1-thread rerun archive of 1c04033be carries no digest (agy 5) | survives: add its sha256 |
| R10 | thread count as the whole cause of the e_psf shift: the candidate comparison also changes worker count and Python version (codex 7) | survives: wording bounded by the recorded runs |

## Correction of P3a and R2 (measured 2026-12-11T23:31Z)

The refutations of P3a and R2 were wrong. Measured in the reference environment (NumPy 1.26.4) and the candidate environment (NumPy 2.5.4) on an x86-64 compute host, for a = np.array([2**24], np.float32):

| expression | NumPy 1.26.4 | NumPy 2.5.4 |
|---|---|---|
| (a + np.int32(2**24 + 1)).dtype | float64 | float64 |
| (a >= np.int32(2**24 + 1))[0] | False | False |
| (a + np.int64(1)).dtype | float32 | float64 |
| (a + np.int16(1)).dtype | float32 | float32 |

NumPy 1 value-based casting reads the scalar's magnitude through np.min_scalar_type, so a typed integer limit beyond float32's exact range compares in float64 and keeps the pixel, while the vendored cast to the flux dtype rounds the limit to 2**24 and masks it. The NEP 50 table row cited for the refutation (int64(1)) holds only for a small value. The finding survives; one rule, np.promote_types(flux.dtype, np.min_scalar_type(limit)), replicates NumPy 1 for every scalar limit (floating and integer, in and beyond the flux range) and replaces the separate range branches.

## Fourth pass at 73dd98e7f (codex-t3-pass4.md exit 0; agy-t3-pass4.md exit 0)

| # | Finding (source) | Disposition |
|---|---|---|
| S1 | NumPy 1 value-based promotion of typed scalar limits (codex low R3, agy low; measured, see the correction above) | survives: compare in np.promote_types(flux.dtype, np.min_scalar_type(limit)) for a scalar limit, replacing the range branches; tests at int32(2**24 + 1) (pixel kept), int64(1), int16(1), 80000 + 1/512, float64.max + 2**969 as longdouble; Edit 6 states the rule |
| S2 | memory bound omits the receive phase: Queue.get holds the received bytes and the unpickled payload beside the cached callables, (2 + min(q, K)) F per worker (codex 1, agy 1) | survives: README bound with the receive term; process-tree peak sampled together, since per-process VmHWM peaks independently (codex low) |
| S3 | the attribution paragraph opens with an unqualified causal sentence (codex 2, agy 3) | survives: state the bitwise agreement and the varied conditions; leave the cause open |
| S4 | baseline counts: 56 belongs to 181bbda9a, 35 to 953bfaff6; the >= cutoff test separates 181bbda9a only under -W error (codex low, agy 2) | survives: README |
| S5 | the longdouble limit change against 181bbda9a (codex 3) | refuted as a defect: it restores NumPy 1 behavior, which S1's rule keeps |
| S6 | digest equality accepts matching integers; dtype plants omit gaia_y and tess_flux_ratio; R8 comment names only overflow; 8096e5f0b archive label omits the worker count (codex low, agy low) | survives: digest must be a 64-character lowercase hex string; plants for both columns; comment and label fixes |

## Parent check at 007e3cdac (measured 2026-12-11T23:52Z, compute host, NumPy 1.26.4 and 2.5.4)

| flux dtype | limit | stock (NumPy 1.26.4) | rule promote_types(flux, min_scalar_type(limit)) |
|---|---|---|---|
| int16 | 100.000000001 | False | True (float32) |
| uint16 | 100.000000001 | False | True (float32) |
| int16 | 99.999999999 | True | True |
| int32 | 100.000000001 | False | False (float64) |
| float32 | 100.000000001 | True | True |

T1: NumPy 1 applies min_scalar_type only when the scalar's kind category does not exceed the array's; a float limit against integer flux compares in the limit's own dtype. Survives: use the full scalar dtype when its kind category exceeds the flux kind category (bool < integer < float < complex), min_scalar_type otherwise; the five rows above as tests.

## Fifth pass at 007e3cdac (codex-t3-pass5.md exit 0; agy-t3-pass5.md exit 0)

T1 above tested the rule by itself; the code applies it only to floating flux and leaves integer flux on the NumPy 2 comparison, where a Python float limit is weak and compares in float64, so T1's integer rows hold in the code. agy 1 finds the integer case that does diverge (uint64 flux, int64(2**53 + 1) limit).

| # | Finding (source) | Disposition |
|---|---|---|
| U1 | integer flux with a typed integer limit diverges from NumPy 1 (agy 1; parent T1 for the rule alone) | survives: implement NumPy 1's one-array-one-scalar result_type for every flux dtype: the scalar's full dtype when its kind category (bool < integer < float < complex) exceeds the flux's, min_scalar_type otherwise; verify against a table generated under NumPy 1.26.4 that adds the integer-flux rows of T1 and agy 1 |
| U2 | a changed candidate input cube with a stale digest keeps every verdict (codex 1) | survives: compare the archived input cubes (and the other archived inputs) of both stacks exactly; the digest is the check on declared inputs |
| U3 | memory: the solve phase adds two sub-phases that do not overlap; a cube-shaped pixel mask adds 81 MB per copy; line 216 withdraws counts lines 213-214 derive (codex 2, 3; agy 4, low) | survives: per-phase peaks (K + 2) F and (K + 1) F + 3 M, the mask term or the stated two-dimensional assumption, one consistent paragraph |
| U4 | Edit 6 credits NEP 50 with moving the int32(2**24 + 1) mask; both versions give False; only the earlier vendored cast moved it (codex low, agy 2) | survives: README |
| U5 | table row 23 uses a 2**-60 step that vanishes in longdouble at 80000 (codex low, agy 3) | survives: regenerate with the 2**-40 step |
| U6 | README: the rerun sentence attributes agreement to the edits alone; the harness-code claim at line 149; commit cited at line 45; "stock float64 comparison" at line 223; widening thresholds at line 38 (codex low, agy low) | survives: README |

## Fifth repair outcome and the rank cutoff (parent, 2026-12-12T00:33Z)

- U1: agy 1 refuted by measurement: NumPy 2.5.4 compares integer pairs exactly, as NumPy 1 did, so the uint64 row matches stock on 007e3cdac. The helper saturation_compare_dtype stays as a defensive equivalence, verified on 47 mask cases and 2205 dtype pairs; its guard test fails on 007e3cdac only by import, accepted since no defect existed.
- V1 (new, measured on hosted CI): test_linear_fit_returns_nan_unless_the_system_has_full_rank failed on tests (core) at debfc11ea and passed at 0bf8643f5 with no code change. _fit_linear_model decides full rank from scipy gelsy at its default cutoff (cond = eps); for an exactly proportional matrix the trailing R entry is roundoff within a few eps of that cutoff, so the verdict depends on the BLAS kernel. The README already records a duplicated column returning rank 2. Survives: an explicit cutoff with a stated source and a margin, and a test run under each forced OpenBLAS core type.

## Sixth pass at e3c715824 (codex-t3-pass6.md exit 0; agy-t3-pass6.md exit 5, tree state below)


| # | Finding (source) | Disposition |
|---|---|---|
| W1 | the rank margin and the stock divergence boundary are stated with |R_nn|/|R_11|, while gelsy decides with the DLAIC1 incremental condition estimate (codex 2, agy 1) | survives: measure in gelsy's own terms: for each of the 58 cutout matrices and each forced kernel, the rank gelsy returns at sqrt(eps), and the largest cond at which it still returns full rank (bisection), plus sigma_min/sigma_max from the SVD; the code comment describes the DLAIC1 criterion |
| W2 | the cutout matrices are not uniformly 1381 x 532; the row count contradicts the fit-mask exclusions (codex 1, agy 2) | survives: record the per-frame row counts (minimum, maximum, total) from the matrices themselves |
| W3 | stock tglc 0.8.1 returns NaN whenever gelsy reports deficient rank at cond = eps; the README says stock fitted (codex 2) | survives: state the change as the cutoff alone (eps to sqrt(eps)) in gelsy-rank terms, reading the stock source in the vendored header's sdist |
| W4 | the cutoff takes float32 eps for integer input that SciPy solves in float64 (codex 3, agy low) | survives: take eps of SciPy's working dtype (float32 only for float32 or complex64 inputs, float64 otherwise); int16 diag(4096, 1) as a test |
| W5 | the kind categories split float and complex, which NumPy 1 groups as inexact (agy 3) | survives: one inexact category; test against NumPy 1.26 result_type for a complex scalar; no mask changes |
| W6 | lows: np.longdouble(1e4000) evaluates the Python literal to inf; min_scalar_type band wording (input-dtype qualifier, the 1.7e308 band); the stated reason for rejecting 3 eps; Run 3 attribution scoped to the harness file; "next section" pointers (codex low, agy low) | survives: tests use np.longdouble("1e4000") with a skip where longdouble is float64; README wording |

## Seventh pass at 002c3d40f and 0b61e8501 (codex-t3-pass7.md exit 0; agy-t3-pass7.md exit 0)

Neither reader finds a code defect; both confirm W2 to W5 and the unchanged candidate digest.

| # | Finding (source) | Disposition |
|---|---|---|
| Y1 | integer flux against a Python float limit: the README said the limit narrows; it keeps float64 (codex 1) | fixed in 0b61e8501 (parent), with the measured int16 mask 0, 0, 1 |
| Y2 | per-matrix rank values for the 58 cutouts (codex 2, agy 1) | boundary: gelsy's rank is monotone in cond, so the minimum over the 58 decides the margin, and brief-fixes-7 asked for that minimum; the README states that it reports extrema only (0b61e8501) |
| Y3 | rank statement generalized beyond the matrices and kernels measured (codex 3) | fixed in 0b61e8501 and the next commit (sum-column named as test-only) |
| Y4 | stale trailing-diagonal explanation of the kernel dependence (agy 2) | fixed: the incremental estimate decides; the diagonal ratio sizes the roundoff |
| Y5 | lows: longdouble boundary 1.7e308, conditioning wording, "at least", 165 count, docstring wording, complex precision wording, 3.453e-4 rounding, archive heads, sum-column (codex low, agy low) | fixed in 0b61e8501 and the next commit; the 3.4e-4 in the test file is a comment beside the 2.4e-4 case, whose verdict it does not set, and stays |

## Carbon red team at 8d643c7e3 (agy gemini-4-carbon-low, owner request; agy-redteam-carbon.md exit 0) and its measurement

Advisor review of the report before implementation: measure before adopting the recommended cutoff (prediction-rank-cutoff.md, recorded before the runs).

| # | Finding | Disposition |
|---|---|---|
| C1 | center ePSF node has a zero regularization entry; a frame with its data masked is rank deficient | Boundary, measured: zeroing column 264 gives rank 531 at cond = eps, so stock returns NaN too; editing dist would change A against the comparator |
| C2 | unscaled regularization drives real cutouts below sqrt(eps) | Not reproduced on synthetic regimes (M1: smallest gelsy estimate 1.631e-5 over 17 regimes of sides 40 and 150, backgrounds 5 to 5000, powers 0.8 and 1.4, without planted masks or saturation); moot at the new cutoff, which lies 6.5e6 times below every estimate measured |
| C3 | primary sources give max(m, n) eps (NumPy lstsq default rcond), not sqrt(eps) | Survives: NumPy 2.5.4 docstring and LAPACK dgelsy.f opened; implemented in 84123d26f after M2 held (largest dependent estimate, upper bracket, 0.388 of max(m, n) eps over 152 matrices and five kernels) |
| C4 | negative or zero background-subtracted flux corrupts the low-flux threshold and weights | Boundary: stock behavior; whether the pilot input is background-subtracted is unverified here, and a check of the pilot input's minimum and median belongs to the pilot |
| C5 | off-cutout bleed trails and very bright in-halo stars | Boundary: already in the pilot contract (extended bleed trails need a supplied base_mask) |
| C6 | astronomy codes regularize or flag instead of returning NaN | Boundary: stock returns NaN per frame; the vendored module keeps that contract |
| C7 | quality flags unread; fit_cube pickles the whole cube per worker | Boundary: quality is in the pilot contract; the memory model records the payload; the per-frame slice is carried with the memory measurement |

Side finding (measured): NumPy 2.5.4's bundled 64-bit-integer OpenBLAS ends the process with a segmentation fault inside a matrix product under OPENBLAS_CORETYPE=Haswell on a Zen 4 CPU; the measurement script builds its matrices unforced. Recorded in the evidence README.
